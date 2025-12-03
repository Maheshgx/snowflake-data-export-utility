"""
Configuration file for Snowflake Data Export Utility
"""
import os
from pathlib import Path

class SnowflakeConfig:
    """Configuration class for Snowflake connection and export settings"""
    
    def __init__(self):
        # Snowflake Connection Settings
        self.ACCOUNT = os.getenv('SNOWFLAKE_ACCOUNT', 'your-account.snowflakecomputing.com')
        self.USER = os.getenv('SNOWFLAKE_USER', 'your-username')
        self.DATABASE = os.getenv('SNOWFLAKE_DATABASE', 'your-database')
        self.WAREHOUSE = os.getenv('SNOWFLAKE_WAREHOUSE', 'your-warehouse')
        self.ROLE = os.getenv('SNOWFLAKE_ROLE', 'your-role')
        
        # Private Key Authentication
        self.PRIVATE_KEY_PATH = os.getenv('SNOWFLAKE_PRIVATE_KEY_PATH', 'path/to/your/private_key.p8')
        self.PRIVATE_KEY_PASSPHRASE = os.getenv('SNOWFLAKE_PRIVATE_KEY_PASSPHRASE', '')
        
        # Export Settings
        self.EXPORT_FORMAT = os.getenv('EXPORT_FORMAT', 'csv')  # 'csv' or 'excel'
        self.RECORDS_PER_TABLE = int(os.getenv('RECORDS_PER_TABLE', '1000'))
        self.OUTPUT_DIRECTORY = os.getenv('OUTPUT_DIRECTORY', './snowflake_exports')
        
        # Schema Settings
        self.EXCLUDE_SCHEMAS = [
            'INFORMATION_SCHEMA',
            'ACCOUNT_USAGE',
            'READER_ACCOUNT_USAGE'
        ]
        
        # File naming settings
        self.FILENAME_TEMPLATE = "{schema}_{table}_export"
        self.TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"
        
        # Performance settings
        self.BATCH_SIZE = 10000  # For large tables
        self.MAX_PARALLEL_EXPORTS = 5
        
    def validate_config(self):
        """Validate configuration settings"""
        errors = []
        
        if not self.ACCOUNT:
            errors.append("SNOWFLAKE_ACCOUNT is required")
        if not self.USER:
            errors.append("SNOWFLAKE_USER is required")
        if not self.DATABASE:
            errors.append("SNOWFLAKE_DATABASE is required")
        if not self.WAREHOUSE:
            errors.append("SNOWFLAKE_WAREHOUSE is required")
        if not self.PRIVATE_KEY_PATH or not Path(self.PRIVATE_KEY_PATH).exists():
            errors.append(f"Private key file not found: {self.PRIVATE_KEY_PATH}")
        
        if errors:
            raise ValueError("Configuration errors:\n" + "\n".join(f"- {error}" for error in errors))
        
        return True
    
    def get_connection_params(self):
        """Get connection parameters for Snowflake"""
        return {
            'account': self.ACCOUNT,
            'user': self.USER,
            'database': self.DATABASE,
            'warehouse': self.WAREHOUSE,
            'role': self.ROLE,
            'private_key_path': self.PRIVATE_KEY_PATH,
            'private_key_passphrase': self.PRIVATE_KEY_PASSPHRASE
        }
