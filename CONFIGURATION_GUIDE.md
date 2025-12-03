# Snowflake Data Export Utility - Configuration Guide

## Table of Contents
1. [Configuration Overview](#configuration-overview)
2. [Environment Variables](#environment-variables)
3. [Private Key Authentication](#private-key-authentication)
4. [Advanced Configuration](#advanced-configuration)
5. [Multi-Environment Setup](#multi-environment-setup)
6. [Security Configuration](#security-configuration)
7. [Performance Configuration](#performance-configuration)
8. [Troubleshooting Configuration](#troubleshooting-configuration)

## Configuration Overview

The Snowflake Data Export Utility uses a layered configuration approach:

1. **Environment Variables** (`.env` file) - Primary configuration
2. **Configuration Class** (`config.py`) - Advanced settings
3. **Runtime Parameters** - Programmatic overrides

### Configuration Priority

1. Runtime parameters (highest priority)
2. Environment variables
3. Default values in `config.py` (lowest priority)

## Environment Variables

### Required Variables

Create a `.env` file in your project directory:

```env
# Snowflake Connection (REQUIRED)
SNOWFLAKE_ACCOUNT=your-account.snowflakecomputing.com
SNOWFLAKE_USER=your-username
SNOWFLAKE_DATABASE=your-database-name
SNOWFLAKE_WAREHOUSE=your-warehouse-name

# Private Key Authentication (REQUIRED)
SNOWFLAKE_PRIVATE_KEY_PATH=./keys/snowflake_private_key.p8
```

### Optional Variables

```env
# Optional Connection Settings
SNOWFLAKE_ROLE=your-role-name
SNOWFLAKE_PRIVATE_KEY_PASSPHRASE=your-key-passphrase

# Export Settings
EXPORT_FORMAT=csv
RECORDS_PER_TABLE=1000
OUTPUT_DIRECTORY=./snowflake_exports
```

### Variable Details

#### SNOWFLAKE_ACCOUNT
**Format Options**:
- Legacy: `account.region.cloud` (e.g., `xy12345.us-east-1.aws`)
- New: `orgname-account` (e.g., `myorg-myaccount`)
- Full URL: `account.snowflakecomputing.com`

**Examples**:
```env
# AWS US East 1
SNOWFLAKE_ACCOUNT=xy12345.us-east-1.aws

# Azure West Europe
SNOWFLAKE_ACCOUNT=xy12345.west-europe.azure

# GCP US Central 1
SNOWFLAKE_ACCOUNT=xy12345.us-central1.gcp

# Organization format
SNOWFLAKE_ACCOUNT=myorg-myaccount

# Legacy format
SNOWFLAKE_ACCOUNT=xy12345.snowflakecomputing.com
```

#### SNOWFLAKE_USER
Your Snowflake username (case-sensitive):
```env
SNOWFLAKE_USER=john.doe
SNOWFLAKE_USER=JOHN_DOE
SNOWFLAKE_USER=service_account_user
```

#### SNOWFLAKE_DATABASE
Target database name (case-sensitive):
```env
SNOWFLAKE_DATABASE=ANALYTICS_DB
SNOWFLAKE_DATABASE=PROD_DATA
SNOWFLAKE_DATABASE=sales_database
```

#### SNOWFLAKE_WAREHOUSE
Compute warehouse for query execution:
```env
SNOWFLAKE_WAREHOUSE=COMPUTE_WH
SNOWFLAKE_WAREHOUSE=LARGE_WH
SNOWFLAKE_WAREHOUSE=ETL_WAREHOUSE
```

#### SNOWFLAKE_ROLE (Optional)
Role to assume after connection:
```env
SNOWFLAKE_ROLE=ANALYST_ROLE
SNOWFLAKE_ROLE=DATA_READER
SNOWFLAKE_ROLE=SERVICE_ROLE
```

#### EXPORT_FORMAT
Output file format:
```env
EXPORT_FORMAT=csv      # CSV files (default)
EXPORT_FORMAT=excel    # Excel XLSX files
```

#### RECORDS_PER_TABLE
Number of records to export per table:
```env
RECORDS_PER_TABLE=1000    # Default
RECORDS_PER_TABLE=5000    # More records
RECORDS_PER_TABLE=100     # Fewer records for testing
```

#### OUTPUT_DIRECTORY
Directory for exported files:
```env
OUTPUT_DIRECTORY=./snowflake_exports           # Relative path
OUTPUT_DIRECTORY=/data/exports                 # Absolute path
OUTPUT_DIRECTORY=C:\Data\Exports              # Windows path
```

## Private Key Authentication

### Key Generation

**Generate Private Key**:
```bash
# PKCS#8 format (recommended)
openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out snowflake_private_key.p8 -nocrypt

# With passphrase protection
openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out snowflake_private_key.p8 -aes256
```

**Generate Public Key**:
```bash
openssl rsa -in snowflake_private_key.p8 -pubout -out snowflake_public_key.pub
```

### Key Configuration

**Without Passphrase**:
```env
SNOWFLAKE_PRIVATE_KEY_PATH=./keys/snowflake_private_key.p8
SNOWFLAKE_PRIVATE_KEY_PASSPHRASE=
```

**With Passphrase**:
```env
SNOWFLAKE_PRIVATE_KEY_PATH=./keys/snowflake_private_key.p8
SNOWFLAKE_PRIVATE_KEY_PASSPHRASE=mySecurePassphrase123
```

### Snowflake User Configuration

**Add Public Key to User**:
```sql
-- Extract public key content (without headers)
-- Copy content between -----BEGIN PUBLIC KEY----- and -----END PUBLIC KEY-----

ALTER USER your_username SET RSA_PUBLIC_KEY='MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA...';

-- Verify key was set
DESC USER your_username;
```

**Remove Public Key** (if needed):
```sql
ALTER USER your_username UNSET RSA_PUBLIC_KEY;
```

## Advanced Configuration

### Modifying config.py

For advanced customization, edit the `SnowflakeConfig` class:

```python
class SnowflakeConfig:
    def __init__(self):
        # Connection settings
        self.ACCOUNT = os.getenv('SNOWFLAKE_ACCOUNT', 'default-account')
        
        # Custom exclusions
        self.EXCLUDE_SCHEMAS = [
            'INFORMATION_SCHEMA',
            'ACCOUNT_USAGE',
            'READER_ACCOUNT_USAGE',
            'CUSTOM_SYSTEM_SCHEMA'  # Add your exclusions
        ]
        
        # Performance settings
        self.BATCH_SIZE = 10000
        self.MAX_PARALLEL_EXPORTS = 5
        
        # File naming
        self.FILENAME_TEMPLATE = "{schema}_{table}_export"
        self.TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"
```

### Custom Schema Exclusions

**Default Exclusions**:
```python
self.EXCLUDE_SCHEMAS = [
    'INFORMATION_SCHEMA',
    'ACCOUNT_USAGE',
    'READER_ACCOUNT_USAGE'
]
```

**Custom Exclusions**:
```python
self.EXCLUDE_SCHEMAS = [
    'INFORMATION_SCHEMA',
    'ACCOUNT_USAGE',
    'READER_ACCOUNT_USAGE',
    'TEMP_SCHEMA',
    'STAGING_SCHEMA',
    'SYSTEM_LOGS'
]
```

### File Naming Customization

**Default Template**:
```python
self.FILENAME_TEMPLATE = "{schema}_{table}_export"
```

**Custom Templates**:
```python
# Include database name
self.FILENAME_TEMPLATE = "{database}_{schema}_{table}"

# Add custom prefix
self.FILENAME_TEMPLATE = "export_{schema}_{table}"

# Include timestamp in name
self.FILENAME_TEMPLATE = "{schema}_{table}_{timestamp}"
```

**Timestamp Formats**:
```python
self.TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"    # 20241203_175500
self.TIMESTAMP_FORMAT = "%Y-%m-%d"         # 2024-12-03
self.TIMESTAMP_FORMAT = "%Y%m%d"           # 20241203
```

## Multi-Environment Setup

### Environment-Specific Configuration

**Development Environment** (`.env.dev`):
```env
SNOWFLAKE_ACCOUNT=dev-account.snowflakecomputing.com
SNOWFLAKE_DATABASE=DEV_DATABASE
SNOWFLAKE_WAREHOUSE=DEV_WH
RECORDS_PER_TABLE=100
OUTPUT_DIRECTORY=./dev_exports
```

**Production Environment** (`.env.prod`):
```env
SNOWFLAKE_ACCOUNT=prod-account.snowflakecomputing.com
SNOWFLAKE_DATABASE=PROD_DATABASE
SNOWFLAKE_WAREHOUSE=PROD_WH
RECORDS_PER_TABLE=5000
OUTPUT_DIRECTORY=/data/prod_exports
```

**Loading Environment-Specific Config**:
```python
from dotenv import load_dotenv
import os

# Load environment-specific configuration
env = os.getenv('ENVIRONMENT', 'dev')
load_dotenv(f'.env.{env}')

# Or load specific file
load_dotenv('.env.prod')
```

### Configuration Validation

**Custom Validation**:
```python
class SnowflakeConfig:
    def validate_config(self):
        errors = []
        
        # Required fields
        if not self.ACCOUNT:
            errors.append("SNOWFLAKE_ACCOUNT is required")
        
        # Custom validations
        if self.RECORDS_PER_TABLE < 1:
            errors.append("RECORDS_PER_TABLE must be at least 1")
        
        if self.EXPORT_FORMAT not in ['csv', 'excel']:
            errors.append("EXPORT_FORMAT must be 'csv' or 'excel'")
        
        # Validate paths
        if not Path(self.PRIVATE_KEY_PATH).exists():
            errors.append(f"Private key file not found: {self.PRIVATE_KEY_PATH}")
        
        if errors:
            raise ValueError("Configuration errors:\n" + "\n".join(f"- {error}" for error in errors))
        
        return True
```

## Security Configuration

### Secure Key Storage

**File Permissions** (Linux/macOS):
```bash
# Set restrictive permissions on private key
chmod 600 keys/snowflake_private_key.p8

# Ensure directory is secure
chmod 700 keys/
```

**Windows Security**:
```cmd
# Remove inheritance and grant access only to current user
icacls keys\snowflake_private_key.p8 /inheritance:r /grant:r "%USERNAME%":F
```

### Environment Variable Security

**Avoid Hardcoding**:
```python
# DON'T DO THIS
SNOWFLAKE_PASSWORD = "hardcoded_password"

# DO THIS
SNOWFLAKE_PRIVATE_KEY_PASSPHRASE = os.getenv('SNOWFLAKE_PRIVATE_KEY_PASSPHRASE')
```

**Use Secret Management**:
```python
# Example with AWS Secrets Manager
import boto3

def get_secret(secret_name):
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId=secret_name)
    return response['SecretString']

# Use in configuration
self.PRIVATE_KEY_PASSPHRASE = get_secret('snowflake-key-passphrase')
```

### Network Security

**Connection Security**:
```python
# Force SSL (default in Snowflake connector)
connection_params = {
    'account': self.ACCOUNT,
    'user': self.USER,
    # SSL is enabled by default
    'insecure_mode': False  # Ensure SSL is used
}
```

## Performance Configuration

### Parallel Processing

**Optimal Settings**:
```python
# For small databases (< 50 tables)
self.MAX_PARALLEL_EXPORTS = 3

# For medium databases (50-200 tables)
self.MAX_PARALLEL_EXPORTS = 5

# For large databases (> 200 tables)
self.MAX_PARALLEL_EXPORTS = 8
```

**Memory Considerations**:
```python
# High memory system (16GB+)
self.MAX_PARALLEL_EXPORTS = 8
self.BATCH_SIZE = 50000

# Low memory system (< 8GB)
self.MAX_PARALLEL_EXPORTS = 2
self.BATCH_SIZE = 5000
```

### Warehouse Configuration

**Warehouse Sizing**:
```env
# Small workloads
SNOWFLAKE_WAREHOUSE=X-SMALL_WH

# Medium workloads
SNOWFLAKE_WAREHOUSE=MEDIUM_WH

# Large workloads
SNOWFLAKE_WAREHOUSE=LARGE_WH
```

**Auto-Suspend Settings**:
```sql
-- Configure warehouse auto-suspend
ALTER WAREHOUSE your_warehouse SET AUTO_SUSPEND = 60;  -- 1 minute
ALTER WAREHOUSE your_warehouse SET AUTO_RESUME = TRUE;
```

### Query Optimization

**Custom Query Settings**:
```python
class SnowflakeConfig:
    def __init__(self):
        # Query timeout (seconds)
        self.QUERY_TIMEOUT = 300
        
        # Result caching
        self.USE_CACHED_RESULT = True
        
        # Query tag for monitoring
        self.QUERY_TAG = "data_export_utility"
```

## Troubleshooting Configuration

### Common Configuration Issues

#### 1. Account Identifier Problems

**Issue**: Connection fails with account identifier error

**Solutions**:
```env
# Try different formats
SNOWFLAKE_ACCOUNT=xy12345.us-east-1.aws
SNOWFLAKE_ACCOUNT=xy12345.snowflakecomputing.com
SNOWFLAKE_ACCOUNT=orgname-accountname
```

**Verification**:
```sql
-- Check your account identifier in Snowflake
SELECT CURRENT_ACCOUNT();
SELECT CURRENT_REGION();
```

#### 2. Private Key Issues

**Issue**: Authentication fails with private key

**Debug Steps**:
```bash
# Verify key format
openssl rsa -in keys/snowflake_private_key.p8 -text -noout

# Check key permissions
ls -la keys/snowflake_private_key.p8

# Verify public key matches
openssl rsa -in keys/snowflake_private_key.p8 -pubout | openssl md5
openssl rsa -pubin -in keys/snowflake_public_key.pub | openssl md5
```

#### 3. Permission Issues

**Issue**: Access denied errors

**Check Permissions**:
```sql
-- Check current role and permissions
SELECT CURRENT_ROLE();
SHOW GRANTS TO USER your_username;
SHOW GRANTS TO ROLE your_role;

-- Test database access
USE DATABASE your_database;
SHOW SCHEMAS;
```

### Configuration Testing

**Test Script**:
```python
#!/usr/bin/env python3
"""Configuration test script"""

import os
from pathlib import Path
from dotenv import load_dotenv
from config import SnowflakeConfig

def test_configuration():
    print("Testing Snowflake Export Utility Configuration")
    print("=" * 50)
    
    # Load environment
    load_dotenv()
    
    # Test environment variables
    required_vars = [
        'SNOWFLAKE_ACCOUNT',
        'SNOWFLAKE_USER',
        'SNOWFLAKE_DATABASE',
        'SNOWFLAKE_WAREHOUSE',
        'SNOWFLAKE_PRIVATE_KEY_PATH'
    ]
    
    print("Environment Variables:")
    for var in required_vars:
        value = os.getenv(var)
        if value:
            print(f"✓ {var}: {value}")
        else:
            print(f"✗ {var}: NOT SET")
    
    # Test configuration class
    try:
        config = SnowflakeConfig()
        config.validate_config()
        print("\n✓ Configuration validation passed")
    except Exception as e:
        print(f"\n✗ Configuration validation failed: {e}")
    
    # Test private key file
    private_key_path = os.getenv('SNOWFLAKE_PRIVATE_KEY_PATH')
    if private_key_path and Path(private_key_path).exists():
        print(f"✓ Private key file found: {private_key_path}")
        
        # Check permissions (Unix-like systems)
        if os.name != 'nt':
            stat = Path(private_key_path).stat()
            permissions = oct(stat.st_mode)[-3:]
            if permissions == '600':
                print("✓ Private key permissions are secure (600)")
            else:
                print(f"⚠ Private key permissions: {permissions} (recommend 600)")
    else:
        print(f"✗ Private key file not found: {private_key_path}")

if __name__ == "__main__":
    test_configuration()
```

### Environment Debugging

**Debug Environment Loading**:
```python
import os
from dotenv import load_dotenv

# Load with verbose output
load_dotenv(verbose=True)

# Check what was loaded
print("Loaded environment variables:")
for key, value in os.environ.items():
    if key.startswith('SNOWFLAKE_'):
        print(f"{key}: {value}")
```

**Configuration Dump**:
```python
def dump_config(config):
    """Print all configuration values (excluding sensitive data)"""
    print("Current Configuration:")
    print(f"Account: {config.ACCOUNT}")
    print(f"User: {config.USER}")
    print(f"Database: {config.DATABASE}")
    print(f"Warehouse: {config.WAREHOUSE}")
    print(f"Role: {config.ROLE}")
    print(f"Export Format: {config.EXPORT_FORMAT}")
    print(f"Records Per Table: {config.RECORDS_PER_TABLE}")
    print(f"Output Directory: {config.OUTPUT_DIRECTORY}")
    print(f"Max Parallel Exports: {config.MAX_PARALLEL_EXPORTS}")
    print(f"Private Key Path: {config.PRIVATE_KEY_PATH}")
    print(f"Exclude Schemas: {config.EXCLUDE_SCHEMAS}")
```
