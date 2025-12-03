# Snowflake Data Export Utility

A comprehensive Python utility for exporting data from all tables in a Snowflake database using private key authentication. This tool automatically discovers all schemas and tables, then exports 1000+ records from each table to CSV or Excel files.

## Features

- **Private Key Authentication** - Secure authentication using RSA private key pairs
- **Automatic Discovery** - Finds all schemas and tables in your database
- **Parallel Processing** - Exports multiple tables simultaneously for faster performance
- **Flexible Export Formats** - Supports both CSV and Excel output
- **Comprehensive Logging** - Detailed logs and export summaries
- **Error Handling** - Robust error handling with detailed reporting
- **Configurable** - Easy configuration through environment variables

## Prerequisites

- Python 3.8 or higher
- Snowflake account with private key authentication set up
- Access to the database you want to export from

## Installation

1. **Clone or download the utility files**
2. **Install required packages:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your private key:**
   - Generate RSA key pair for Snowflake authentication
   - Place your private key file (`.p8` or `.pem`) in a secure location
   - Note the path to your private key file

## Configuration

1. **Copy the environment template:**
   ```bash
   cp .env.template .env
   ```

2. **Edit the `.env` file with your Snowflake details:**
   ```env
   # Snowflake Connection
   SNOWFLAKE_ACCOUNT=your-account.snowflakecomputing.com
   SNOWFLAKE_USER=your-username
   SNOWFLAKE_DATABASE=your-database-name
   SNOWFLAKE_WAREHOUSE=your-warehouse-name
   SNOWFLAKE_ROLE=your-role-name
   
   # Private Key Authentication
   SNOWFLAKE_PRIVATE_KEY_PATH=./keys/snowflake_private_key.p8
   SNOWFLAKE_PRIVATE_KEY_PASSPHRASE=your-passphrase-if-any
   
   # Export Settings
   EXPORT_FORMAT=csv
   RECORDS_PER_TABLE=1000
   OUTPUT_DIRECTORY=./snowflake_exports
   ```

## Usage

### Basic Usage

Run the export utility:
```bash
python snowflake_exporter.py
```

### Advanced Usage

You can also use the utility programmatically:

```python
from snowflake_exporter import SnowflakeExporter
from config import SnowflakeConfig
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize configuration
config = SnowflakeConfig()
config.validate_config()

# Create exporter instance
exporter = SnowflakeExporter(config)

# Connect and export
if exporter.connect():
    results = exporter.export_all_tables()
    summary = exporter.generate_export_summary(results)
    print(summary)
    exporter.disconnect()
```

## Private Key Setup

### Generating RSA Key Pair

1. **Generate private key:**
   ```bash
   openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out snowflake_private_key.p8 -nocrypt
   ```

2. **Generate public key:**
   ```bash
   openssl rsa -in snowflake_private_key.p8 -pubout -out snowflake_public_key.pub
   ```

3. **Add public key to Snowflake user:**
   ```sql
   ALTER USER your_username SET RSA_PUBLIC_KEY='MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA...';
   ```

### Security Best Practices

- Store private keys in a secure location with restricted permissions
- Use passphrases for additional security
- Never commit private keys to version control
- Rotate keys regularly

## Output Structure

The utility creates the following output structure:

```
snowflake_exports/
├── schema1_table1_export_20241203_174500.csv
├── schema1_table2_export_20241203_174501.csv
├── schema2_table1_export_20241203_174502.csv
├── export_summary_20241203_174510.txt
└── export_log_20241203_174500.log
```

## Configuration Options

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SNOWFLAKE_ACCOUNT` | Snowflake account identifier | Required |
| `SNOWFLAKE_USER` | Username for authentication | Required |
| `SNOWFLAKE_DATABASE` | Database to export from | Required |
| `SNOWFLAKE_WAREHOUSE` | Warehouse for query execution | Required |
| `SNOWFLAKE_ROLE` | Role to use for connection | Optional |
| `SNOWFLAKE_PRIVATE_KEY_PATH` | Path to private key file | Required |
| `SNOWFLAKE_PRIVATE_KEY_PASSPHRASE` | Private key passphrase | Optional |
| `EXPORT_FORMAT` | Output format (csv/excel) | csv |
| `RECORDS_PER_TABLE` | Records to export per table | 1000 |
| `OUTPUT_DIRECTORY` | Directory for exported files | ./snowflake_exports |

### Advanced Configuration

Edit `config.py` to customize:

- **Excluded schemas** - Schemas to skip during export
- **Filename templates** - Custom naming patterns
- **Performance settings** - Batch sizes and parallel processing
- **Logging levels** - Control log verbosity

## Troubleshooting

### Common Issues

1. **Authentication Failed**
   - Verify private key path and format
   - Check if public key is properly added to Snowflake user
   - Ensure user has necessary permissions

2. **Connection Timeout**
   - Check network connectivity
   - Verify account identifier format
   - Ensure warehouse is running

3. **Permission Denied**
   - Verify user has SELECT permissions on all tables
   - Check role permissions
   - Ensure database and schema access

4. **Large Table Exports**
   - Increase `RECORDS_PER_TABLE` for larger samples
   - Monitor memory usage for very wide tables
   - Consider using `BATCH_SIZE` for memory optimization

### Debug Mode

Enable debug logging by modifying the logging level in `snowflake_exporter.py`:

```python
logger.setLevel(logging.DEBUG)
```

## Performance Optimization

- **Parallel Processing**: Adjust `MAX_PARALLEL_EXPORTS` in config
- **Batch Size**: Modify `BATCH_SIZE` for large tables
- **Warehouse Size**: Use larger warehouses for faster queries
- **Network**: Ensure stable, high-speed connection

## File Formats

### CSV Export
- UTF-8 encoding
- Comma-separated values
- Headers included
- Handles special characters and nulls

### Excel Export
- XLSX format using openpyxl
- Single worksheet per file
- Preserves data types where possible
- Headers in first row

## Monitoring and Logging

The utility provides comprehensive logging:

- **Console Output**: Real-time progress and status
- **Log Files**: Detailed execution logs with timestamps
- **Summary Reports**: Export statistics and results
- **Progress Bars**: Visual progress indication

## License

This utility is provided as-is for educational and professional use.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review log files for detailed error messages
3. Verify configuration and permissions
4. Test connection with a simple Snowflake query first
