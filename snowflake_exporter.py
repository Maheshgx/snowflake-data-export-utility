"""
Snowflake Data Export Utility
Exports data from all tables in a Snowflake database using private key authentication
"""

import os
import sys
import logging
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

import snowflake.connector
from snowflake.connector import DictCursor
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.serialization import load_pem_private_key
from dotenv import load_dotenv

from config import SnowflakeConfig


class SnowflakeExporter:
    """Main class for exporting data from Snowflake database"""
    
    def __init__(self, config: SnowflakeConfig):
        self.config = config
        self.connection = None
        self.logger = self._setup_logging()
        
        # Create output directory
        Path(self.config.OUTPUT_DIRECTORY).mkdir(parents=True, exist_ok=True)
        
    def _setup_logging(self) -> logging.Logger:
        """Setup logging configuration"""
        logger = logging.getLogger('SnowflakeExporter')
        logger.setLevel(logging.INFO)
        
        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Create file handler
        log_file = Path(self.config.OUTPUT_DIRECTORY) / f'export_log_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        
        # Create formatter
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        console_handler.setFormatter(formatter)
        file_handler.setFormatter(formatter)
        
        # Add handlers to logger
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
        
        return logger
    
    def _load_private_key(self) -> bytes:
        """Load and parse the private key for authentication"""
        try:
            with open(self.config.PRIVATE_KEY_PATH, 'rb') as key_file:
                private_key_data = key_file.read()
            
            # Parse the private key
            if self.config.PRIVATE_KEY_PASSPHRASE:
                private_key = load_pem_private_key(
                    private_key_data,
                    password=self.config.PRIVATE_KEY_PASSPHRASE.encode(),
                )
            else:
                private_key = load_pem_private_key(private_key_data, password=None)
            
            # Serialize to DER format for Snowflake
            private_key_der = private_key.private_bytes(
                encoding=serialization.Encoding.DER,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
            
            return private_key_der
            
        except Exception as e:
            self.logger.error(f"Failed to load private key: {str(e)}")
            raise
    
    def connect(self) -> bool:
        """Establish connection to Snowflake"""
        try:
            self.logger.info("Connecting to Snowflake...")
            
            # Load private key
            private_key = self._load_private_key()
            
            # Create connection
            self.connection = snowflake.connector.connect(
                account=self.config.ACCOUNT,
                user=self.config.USER,
                database=self.config.DATABASE,
                warehouse=self.config.WAREHOUSE,
                role=self.config.ROLE,
                private_key=private_key
            )
            
            self.logger.info("Successfully connected to Snowflake")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to connect to Snowflake: {str(e)}")
            return False
    
    def disconnect(self):
        """Close Snowflake connection"""
        if self.connection:
            self.connection.close()
            self.logger.info("Disconnected from Snowflake")
    
    def get_all_tables(self) -> List[Dict[str, str]]:
        """Get list of all tables in the database"""
        try:
            query = """
            SELECT 
                table_catalog as database_name,
                table_schema as schema_name,
                table_name,
                table_type,
                COALESCE(row_count, 0) as row_count
            FROM information_schema.tables 
            WHERE table_catalog = CURRENT_DATABASE()
                AND table_type = 'BASE TABLE'
                AND table_schema NOT IN ({})
            ORDER BY table_schema, table_name
            """.format(','.join(f"'{schema}'" for schema in self.config.EXCLUDE_SCHEMAS))
            
            cursor = self.connection.cursor(DictCursor)
            cursor.execute(query)
            tables = cursor.fetchall()
            cursor.close()
            
            self.logger.info(f"Found {len(tables)} tables to export")
            return tables
            
        except Exception as e:
            self.logger.error(f"Failed to get table list: {str(e)}")
            return []
    
    def export_table_data(self, schema: str, table: str, row_count: int) -> Tuple[bool, str]:
        """Export data from a single table"""
        try:
            # Determine how many records to export
            records_to_export = min(self.config.RECORDS_PER_TABLE, row_count) if row_count > 0 else self.config.RECORDS_PER_TABLE
            
            # Build query
            query = f"SELECT * FROM {schema}.{table} LIMIT {records_to_export}"
            
            self.logger.info(f"Exporting {records_to_export} records from {schema}.{table}")
            
            # Execute query and get data
            cursor = self.connection.cursor()
            cursor.execute(query)
            
            # Get column names
            columns = [desc[0] for desc in cursor.description]
            
            # Fetch data
            data = cursor.fetchall()
            cursor.close()
            
            if not data:
                self.logger.warning(f"No data found in {schema}.{table}")
                return True, f"No data in {schema}.{table}"
            
            # Create DataFrame
            df = pd.DataFrame(data, columns=columns)
            
            # Generate filename
            timestamp = datetime.now().strftime(self.config.TIMESTAMP_FORMAT)
            filename = f"{self.config.FILENAME_TEMPLATE.format(schema=schema, table=table)}_{timestamp}"
            
            # Export based on format
            if self.config.EXPORT_FORMAT.lower() == 'excel':
                filepath = Path(self.config.OUTPUT_DIRECTORY) / f"{filename}.xlsx"
                df.to_excel(filepath, index=False, engine='openpyxl')
            else:
                filepath = Path(self.config.OUTPUT_DIRECTORY) / f"{filename}.csv"
                df.to_csv(filepath, index=False)
            
            success_msg = f"Exported {len(data)} records from {schema}.{table} to {filepath.name}"
            self.logger.info(success_msg)
            return True, success_msg
            
        except Exception as e:
            error_msg = f"Failed to export {schema}.{table}: {str(e)}"
            self.logger.error(error_msg)
            return False, error_msg
    
    def export_all_tables(self, max_workers: Optional[int] = None) -> Dict[str, List[str]]:
        """Export data from all tables in the database"""
        if not self.connection:
            raise RuntimeError("Not connected to Snowflake. Call connect() first.")
        
        # Get all tables
        tables = self.get_all_tables()
        if not tables:
            self.logger.warning("No tables found to export")
            return {"success": [], "failed": []}
        
        # Prepare results
        results = {"success": [], "failed": []}
        
        # Use thread pool for parallel exports
        max_workers = max_workers or min(self.config.MAX_PARALLEL_EXPORTS, len(tables))
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all export tasks
            future_to_table = {
                executor.submit(
                    self.export_table_data,
                    table['SCHEMA_NAME'],
                    table['TABLE_NAME'],
                    table['ROW_COUNT']
                ): f"{table['SCHEMA_NAME']}.{table['TABLE_NAME']}"
                for table in tables
            }
            
            # Process completed tasks with progress bar
            with tqdm(total=len(tables), desc="Exporting tables") as pbar:
                for future in as_completed(future_to_table):
                    table_name = future_to_table[future]
                    try:
                        success, message = future.result()
                        if success:
                            results["success"].append(message)
                        else:
                            results["failed"].append(message)
                    except Exception as e:
                        error_msg = f"Exception occurred for {table_name}: {str(e)}"
                        results["failed"].append(error_msg)
                        self.logger.error(error_msg)
                    
                    pbar.update(1)
        
        return results
    
    def generate_export_summary(self, results: Dict[str, List[str]]) -> str:
        """Generate a summary report of the export process"""
        summary = []
        summary.append("=" * 60)
        summary.append("SNOWFLAKE DATA EXPORT SUMMARY")
        summary.append("=" * 60)
        summary.append(f"Export completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        summary.append(f"Output directory: {self.config.OUTPUT_DIRECTORY}")
        summary.append(f"Export format: {self.config.EXPORT_FORMAT.upper()}")
        summary.append(f"Records per table: {self.config.RECORDS_PER_TABLE}")
        summary.append("")
        
        summary.append(f"SUCCESSFUL EXPORTS ({len(results['success'])}):")
        summary.append("-" * 40)
        for success in results['success']:
            summary.append(f"✓ {success}")
        
        if results['failed']:
            summary.append("")
            summary.append(f"FAILED EXPORTS ({len(results['failed'])}):")
            summary.append("-" * 40)
            for failure in results['failed']:
                summary.append(f"✗ {failure}")
        
        summary.append("")
        summary.append("=" * 60)
        
        summary_text = "\n".join(summary)
        
        # Save summary to file
        summary_file = Path(self.config.OUTPUT_DIRECTORY) / f"export_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(summary_file, 'w') as f:
            f.write(summary_text)
        
        return summary_text


def main():
    """Main function to run the export utility"""
    # Load environment variables
    load_dotenv()
    
    try:
        # Initialize configuration
        config = SnowflakeConfig()
        config.validate_config()
        
        # Initialize exporter
        exporter = SnowflakeExporter(config)
        
        # Connect to Snowflake
        if not exporter.connect():
            sys.exit(1)
        
        try:
            # Export all tables
            print("Starting Snowflake data export...")
            results = exporter.export_all_tables()
            
            # Generate and display summary
            summary = exporter.generate_export_summary(results)
            print("\n" + summary)
            
            # Exit with appropriate code
            if results['failed']:
                print(f"\nExport completed with {len(results['failed'])} failures.")
                sys.exit(1)
            else:
                print(f"\nExport completed successfully! {len(results['success'])} tables exported.")
                sys.exit(0)
                
        finally:
            exporter.disconnect()
            
    except Exception as e:
        print(f"Fatal error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
