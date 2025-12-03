# Snowflake Data Export Utility - User Guide

## Table of Contents
1. [Quick Start](#quick-start)
2. [Basic Usage](#basic-usage)
3. [Advanced Features](#advanced-features)
4. [Configuration Options](#configuration-options)
5. [Output Management](#output-management)
6. [Performance Tuning](#performance-tuning)
7. [Best Practices](#best-practices)
8. [FAQ](#faq)

## Quick Start

### 5-Minute Setup

1. **Install and configure** (one-time setup):
   ```bash
   pip install -r requirements.txt
   cp .env.template .env
   # Edit .env with your Snowflake details
   ```

2. **Generate keys** (one-time setup):
   ```bash
   mkdir keys
   openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out keys/snowflake_private_key.p8 -nocrypt
   openssl rsa -in keys/snowflake_private_key.p8 -pubout -out keys/snowflake_public_key.pub
   ```

3. **Add public key to Snowflake**:
   ```sql
   ALTER USER your_username SET RSA_PUBLIC_KEY='your_public_key_content';
   ```

4. **Run export**:
   ```bash
   python snowflake_exporter.py
   ```

## Basic Usage

### Command Line Execution

**Standard Export** (all tables, 1000 records each):
```bash
python snowflake_exporter.py
```

**Check Configuration**:
```bash
python example_usage.py
# Choose option 5 for validation
```

**Discover Tables Only**:
```bash
python example_usage.py
# Choose option 4 for table discovery
```

### Expected Output

```
Snowflake Data Export Utility
=============================
✓ Configuration validated
✓ Connected to Snowflake
✓ Found 42 tables to export

Exporting tables: 100%|████████████| 42/42 [02:15<00:00,  3.21it/s]

Export Summary:
- Successful exports: 42
- Failed exports: 0
- Total files created: 42
- Output directory: ./snowflake_exports
```

### File Structure

After running, you'll see:
```
snowflake_exports/
├── SCHEMA1_TABLE1_export_20241203_175500.csv
├── SCHEMA1_TABLE2_export_20241203_175501.csv
├── SCHEMA2_TABLE1_export_20241203_175502.csv
├── ...
├── export_summary_20241203_175510.txt
└── export_log_20241203_175500.log
```

## Advanced Features

### Custom Export Settings

**Export More Records**:
```bash
# Edit .env file
RECORDS_PER_TABLE=5000
```

**Export to Excel**:
```bash
# Edit .env file
EXPORT_FORMAT=excel
```

**Custom Output Directory**:
```bash
# Edit .env file
OUTPUT_DIRECTORY=/path/to/custom/exports
```

### Programmatic Usage

**Basic Script**:
```python
from snowflake_exporter import SnowflakeExporter
from config import SnowflakeConfig
from dotenv import load_dotenv

# Load configuration
load_dotenv()
config = SnowflakeConfig()

# Create exporter
exporter = SnowflakeExporter(config)

# Connect and export
if exporter.connect():
    results = exporter.export_all_tables()
    print(f"Exported {len(results['success'])} tables successfully")
    exporter.disconnect()
```

**Custom Configuration**:
```python
# Override default settings
config = SnowflakeConfig()
config.RECORDS_PER_TABLE = 2000
config.EXPORT_FORMAT = 'excel'
config.MAX_PARALLEL_EXPORTS = 2

exporter = SnowflakeExporter(config)
```

**Single Table Export**:
```python
# Export specific table
success, message = exporter.export_table_data('SCHEMA_NAME', 'TABLE_NAME', 1000)
if success:
    print(f"Success: {message}")
```

### Filtering and Selection

**Export Specific Schemas**:
```python
# Modify config.py
self.EXCLUDE_SCHEMAS = [
    'INFORMATION_SCHEMA',
    'ACCOUNT_USAGE',
    'UNWANTED_SCHEMA1',
    'UNWANTED_SCHEMA2'
]
```

**Custom Table Selection**:
```python
# Get all tables first
tables = exporter.get_all_tables()

# Filter tables (example: only tables with 'FACT' in name)
fact_tables = [t for t in tables if 'FACT' in t['TABLE_NAME']]

# Export filtered tables
for table in fact_tables:
    exporter.export_table_data(
        table['SCHEMA_NAME'], 
        table['TABLE_NAME'], 
        table['ROW_COUNT']
    )
```

## Configuration Options

### Environment Variables

| Variable | Description | Default | Example |
|----------|-------------|---------|---------|
| `SNOWFLAKE_ACCOUNT` | Account identifier | Required | `xy12345.us-east-1.aws` |
| `SNOWFLAKE_USER` | Username | Required | `john.doe` |
| `SNOWFLAKE_DATABASE` | Database name | Required | `ANALYTICS_DB` |
| `SNOWFLAKE_WAREHOUSE` | Warehouse name | Required | `COMPUTE_WH` |
| `SNOWFLAKE_ROLE` | Role name | Optional | `ANALYST_ROLE` |
| `SNOWFLAKE_PRIVATE_KEY_PATH` | Private key file path | Required | `./keys/private_key.p8` |
| `SNOWFLAKE_PRIVATE_KEY_PASSPHRASE` | Key passphrase | Optional | `mypassphrase` |
| `EXPORT_FORMAT` | Output format | `csv` | `csv` or `excel` |
| `RECORDS_PER_TABLE` | Records per table | `1000` | `5000` |
| `OUTPUT_DIRECTORY` | Output directory | `./snowflake_exports` | `/data/exports` |

### Advanced Configuration

**Performance Settings** (edit `config.py`):
```python
# Maximum parallel exports
self.MAX_PARALLEL_EXPORTS = 5

# Batch size for large tables
self.BATCH_SIZE = 10000

# Filename template
self.FILENAME_TEMPLATE = "{schema}_{table}_export"
```

**Schema Exclusions**:
```python
# Schemas to skip
self.EXCLUDE_SCHEMAS = [
    'INFORMATION_SCHEMA',
    'ACCOUNT_USAGE',
    'READER_ACCOUNT_USAGE',
    'SNOWFLAKE',
    'TEMP_SCHEMA'
]
```

## Output Management

### File Formats

**CSV Format**:
- UTF-8 encoding
- Comma-separated values
- Headers included
- Handles nulls and special characters
- Smaller file size
- Faster processing

**Excel Format**:
- XLSX format
- Single worksheet per file
- Preserves data types
- Headers in first row
- Larger file size
- Better for manual review

### File Naming Convention

**Default Pattern**: `{schema}_{table}_export_{timestamp}.{extension}`

**Examples**:
- `SALES_CUSTOMERS_export_20241203_175500.csv`
- `FINANCE_TRANSACTIONS_export_20241203_175501.xlsx`

**Custom Naming**:
```python
# Edit config.py
self.FILENAME_TEMPLATE = "export_{schema}_{table}"
self.TIMESTAMP_FORMAT = "%Y%m%d_%H%M"
```

### Output Organization

**Organize by Schema**:
```python
# Custom export with schema folders
import os
from pathlib import Path

def export_with_schema_folders(exporter, tables):
    for table in tables:
        schema = table['SCHEMA_NAME']
        
        # Create schema directory
        schema_dir = Path(exporter.config.OUTPUT_DIRECTORY) / schema
        schema_dir.mkdir(exist_ok=True)
        
        # Temporarily change output directory
        original_dir = exporter.config.OUTPUT_DIRECTORY
        exporter.config.OUTPUT_DIRECTORY = str(schema_dir)
        
        # Export table
        exporter.export_table_data(
            table['SCHEMA_NAME'],
            table['TABLE_NAME'],
            table['ROW_COUNT']
        )
        
        # Restore original directory
        exporter.config.OUTPUT_DIRECTORY = original_dir
```

### Log Files

**Export Log**: Detailed execution log with timestamps
- Location: `{OUTPUT_DIRECTORY}/export_log_{timestamp}.log`
- Contains: Connection details, query execution, errors

**Summary Report**: High-level export summary
- Location: `{OUTPUT_DIRECTORY}/export_summary_{timestamp}.txt`
- Contains: Success/failure counts, file list, statistics

## Performance Tuning

### Optimizing Export Speed

**Parallel Processing**:
```python
# Increase parallel workers (be careful not to overwhelm Snowflake)
config.MAX_PARALLEL_EXPORTS = 8

# Or limit for stability
config.MAX_PARALLEL_EXPORTS = 2
```

**Warehouse Sizing**:
- Use larger warehouses for faster queries
- Consider auto-suspend settings
- Monitor credit usage

**Network Optimization**:
- Ensure stable, high-speed internet connection
- Run from same region as Snowflake account when possible

### Memory Management

**Large Table Handling**:
```python
# Reduce records per table for memory-constrained environments
config.RECORDS_PER_TABLE = 500

# Use CSV format for lower memory usage
config.EXPORT_FORMAT = 'csv'
```

**Batch Processing**:
```python
# Process tables in smaller batches
def export_in_batches(exporter, tables, batch_size=10):
    for i in range(0, len(tables), batch_size):
        batch = tables[i:i+batch_size]
        for table in batch:
            exporter.export_table_data(
                table['SCHEMA_NAME'],
                table['TABLE_NAME'],
                table['ROW_COUNT']
            )
```

### Monitoring Performance

**Query Performance**:
```sql
-- Monitor query history in Snowflake
SELECT 
    query_text,
    execution_time,
    warehouse_name,
    rows_produced
FROM information_schema.query_history
WHERE user_name = 'YOUR_USERNAME'
ORDER BY start_time DESC
LIMIT 10;
```

**System Resources**:
```bash
# Monitor system resources during export
top -p $(pgrep -f snowflake_exporter.py)

# Check disk space
df -h

# Monitor network usage
iftop
```

## Best Practices

### Security

1. **Private Key Management**:
   - Store private keys in secure locations
   - Use appropriate file permissions (600)
   - Never commit keys to version control
   - Consider using key management systems

2. **Environment Variables**:
   - Use `.env` files for configuration
   - Never hardcode credentials
   - Use different configurations for different environments

3. **Access Control**:
   - Use principle of least privilege
   - Create dedicated service accounts
   - Regularly rotate keys

### Data Management

1. **Export Strategy**:
   - Start with smaller record limits for testing
   - Consider data freshness requirements
   - Plan for storage space needs

2. **File Organization**:
   - Use consistent naming conventions
   - Organize by date or schema
   - Implement cleanup policies

3. **Validation**:
   - Verify export completeness
   - Check data quality
   - Compare record counts

### Operational

1. **Scheduling**:
   - Run during off-peak hours
   - Consider time zone differences
   - Plan for maintenance windows

2. **Monitoring**:
   - Set up log monitoring
   - Track export success rates
   - Monitor resource usage

3. **Error Handling**:
   - Review failed exports
   - Implement retry logic for transient failures
   - Set up alerting for critical failures

## FAQ

### General Questions

**Q: How long does a typical export take?**
A: Depends on data volume and network speed. For 40 tables with 1000 records each, expect 2-5 minutes.

**Q: Can I export more than 1000 records per table?**
A: Yes, modify `RECORDS_PER_TABLE` in your `.env` file. Be aware of memory and time implications.

**Q: What happens if the export fails partway through?**
A: Successfully exported files remain intact. Check logs for failure reasons and re-run.

### Technical Questions

**Q: Can I run multiple exports simultaneously?**
A: Not recommended. The utility uses parallel processing internally for optimal performance.

**Q: How do I export only specific tables?**
A: Use the programmatic interface to filter tables before export, or modify the exclusion logic.

**Q: Can I schedule regular exports?**
A: Yes, use cron (Linux/macOS) or Task Scheduler (Windows) to run the utility regularly.

### Troubleshooting

**Q: Getting "Authentication failed" error?**
A: Verify your public key is correctly added to your Snowflake user and the private key path is correct.

**Q: Export is very slow?**
A: Try reducing parallel exports, using a larger warehouse, or checking network connectivity.

**Q: Running out of disk space?**
A: Reduce `RECORDS_PER_TABLE`, use CSV format, or clean up old exports.

**Q: Some tables are missing from export?**
A: Check if tables are in excluded schemas or if you have proper permissions.

### Data Questions

**Q: Are data types preserved in exports?**
A: CSV exports store everything as text. Excel exports attempt to preserve data types.

**Q: How are NULL values handled?**
A: NULLs are exported as empty cells in both CSV and Excel formats.

**Q: Can I export BLOB or binary data?**
A: Binary data will be exported as text representation, which may not be useful.

**Q: Are timestamps preserved with timezone information?**
A: Timestamps are exported as they appear in Snowflake, including timezone info if present.
