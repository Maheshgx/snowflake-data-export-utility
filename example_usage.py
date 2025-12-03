"""
Example usage of the Snowflake Data Export Utility
This script demonstrates different ways to use the exporter
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from snowflake_exporter import SnowflakeExporter
from config import SnowflakeConfig


def basic_export_example():
    """Basic example - export all tables with default settings"""
    print("=== Basic Export Example ===")
    
    # Load environment variables
    load_dotenv()
    
    # Initialize configuration
    config = SnowflakeConfig()
    
    try:
        config.validate_config()
        print("✓ Configuration validated")
    except ValueError as e:
        print(f"✗ Configuration error: {e}")
        return
    
    # Create exporter
    exporter = SnowflakeExporter(config)
    
    # Connect and export
    if exporter.connect():
        print("✓ Connected to Snowflake")
        
        # Get table count first
        tables = exporter.get_all_tables()
        print(f"✓ Found {len(tables)} tables to export")
        
        # Export all tables
        results = exporter.export_all_tables()
        
        # Show summary
        summary = exporter.generate_export_summary(results)
        print(summary)
        
        exporter.disconnect()
    else:
        print("✗ Failed to connect to Snowflake")


def custom_config_example():
    """Example with custom configuration"""
    print("\n=== Custom Configuration Example ===")
    
    # Load environment variables
    load_dotenv()
    
    # Create custom configuration
    config = SnowflakeConfig()
    
    # Override some settings
    config.RECORDS_PER_TABLE = 2000  # Export more records
    config.EXPORT_FORMAT = 'excel'   # Use Excel format
    config.OUTPUT_DIRECTORY = './custom_exports'  # Custom output directory
    config.MAX_PARALLEL_EXPORTS = 3  # Limit parallel exports
    
    print(f"Custom settings:")
    print(f"- Records per table: {config.RECORDS_PER_TABLE}")
    print(f"- Export format: {config.EXPORT_FORMAT}")
    print(f"- Output directory: {config.OUTPUT_DIRECTORY}")
    print(f"- Max parallel exports: {config.MAX_PARALLEL_EXPORTS}")
    
    # Create exporter with custom config
    exporter = SnowflakeExporter(config)
    
    if exporter.connect():
        print("✓ Connected with custom configuration")
        
        # Export with custom settings
        results = exporter.export_all_tables(max_workers=2)
        
        # Show results
        print(f"Export completed:")
        print(f"- Successful: {len(results['success'])}")
        print(f"- Failed: {len(results['failed'])}")
        
        exporter.disconnect()


def single_table_export_example():
    """Example of exporting a single table"""
    print("\n=== Single Table Export Example ===")
    
    load_dotenv()
    config = SnowflakeConfig()
    exporter = SnowflakeExporter(config)
    
    if exporter.connect():
        print("✓ Connected to Snowflake")
        
        # Get all tables first
        tables = exporter.get_all_tables()
        
        if tables:
            # Export just the first table as an example
            first_table = tables[0]
            schema = first_table['SCHEMA_NAME']
            table = first_table['TABLE_NAME']
            row_count = first_table['ROW_COUNT']
            
            print(f"Exporting single table: {schema}.{table}")
            
            success, message = exporter.export_table_data(schema, table, row_count)
            
            if success:
                print(f"✓ {message}")
            else:
                print(f"✗ {message}")
        
        exporter.disconnect()


def table_discovery_example():
    """Example of just discovering tables without exporting"""
    print("\n=== Table Discovery Example ===")
    
    load_dotenv()
    config = SnowflakeConfig()
    exporter = SnowflakeExporter(config)
    
    if exporter.connect():
        print("✓ Connected to Snowflake")
        
        # Get all tables
        tables = exporter.get_all_tables()
        
        print(f"\nFound {len(tables)} tables:")
        print("-" * 60)
        print(f"{'Schema':<20} {'Table':<25} {'Rows':<10}")
        print("-" * 60)
        
        schema_counts = {}
        total_rows = 0
        
        for table in tables:
            schema = table['SCHEMA_NAME']
            table_name = table['TABLE_NAME']
            row_count = table['ROW_COUNT'] or 0
            
            print(f"{schema:<20} {table_name:<25} {row_count:<10,}")
            
            # Count tables per schema
            schema_counts[schema] = schema_counts.get(schema, 0) + 1
            total_rows += row_count
        
        print("-" * 60)
        print(f"Total rows across all tables: {total_rows:,}")
        print(f"\nTables per schema:")
        for schema, count in schema_counts.items():
            print(f"- {schema}: {count} tables")
        
        exporter.disconnect()


def validate_environment_example():
    """Example of validating environment setup"""
    print("\n=== Environment Validation Example ===")
    
    # Check if .env file exists
    env_file = Path('.env')
    if not env_file.exists():
        print("✗ .env file not found. Copy .env.template to .env and configure it.")
        return
    
    print("✓ .env file found")
    
    # Load environment variables
    load_dotenv()
    
    # Check required environment variables
    required_vars = [
        'SNOWFLAKE_ACCOUNT',
        'SNOWFLAKE_USER',
        'SNOWFLAKE_DATABASE',
        'SNOWFLAKE_WAREHOUSE',
        'SNOWFLAKE_PRIVATE_KEY_PATH'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
        else:
            print(f"✓ {var} is set")
    
    if missing_vars:
        print(f"✗ Missing required environment variables: {', '.join(missing_vars)}")
        return
    
    # Check private key file
    private_key_path = os.getenv('SNOWFLAKE_PRIVATE_KEY_PATH')
    if not Path(private_key_path).exists():
        print(f"✗ Private key file not found: {private_key_path}")
        return
    
    print(f"✓ Private key file found: {private_key_path}")
    
    # Try to validate configuration
    try:
        config = SnowflakeConfig()
        config.validate_config()
        print("✓ Configuration is valid")
        
        # Test connection
        exporter = SnowflakeExporter(config)
        if exporter.connect():
            print("✓ Successfully connected to Snowflake")
            exporter.disconnect()
        else:
            print("✗ Failed to connect to Snowflake")
            
    except Exception as e:
        print(f"✗ Configuration error: {e}")


if __name__ == "__main__":
    print("Snowflake Data Export Utility - Examples")
    print("=" * 50)
    
    # Run validation first
    validate_environment_example()
    
    # Ask user which example to run
    print("\nAvailable examples:")
    print("1. Basic export (all tables)")
    print("2. Custom configuration")
    print("3. Single table export")
    print("4. Table discovery only")
    print("5. Environment validation")
    
    try:
        choice = input("\nEnter example number (1-5) or 'all' to run all: ").strip().lower()
        
        if choice == '1' or choice == 'all':
            basic_export_example()
        
        if choice == '2' or choice == 'all':
            custom_config_example()
        
        if choice == '3' or choice == 'all':
            single_table_export_example()
        
        if choice == '4' or choice == 'all':
            table_discovery_example()
        
        if choice == '5' or choice == 'all':
            validate_environment_example()
        
        if choice not in ['1', '2', '3', '4', '5', 'all']:
            print("Invalid choice. Please run the script again.")
            
    except KeyboardInterrupt:
        print("\nExiting...")
    except Exception as e:
        print(f"Error running example: {e}")
