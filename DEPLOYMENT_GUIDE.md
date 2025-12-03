# Snowflake Data Export Utility - Deployment Guide

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [System Requirements](#system-requirements)
3. [Installation Steps](#installation-steps)
4. [Snowflake Setup](#snowflake-setup)
5. [Configuration](#configuration)
6. [Testing](#testing)
7. [Deployment Options](#deployment-options)
8. [Troubleshooting](#troubleshooting)

## Prerequisites

### Required Access
- **Snowflake Account**: Active Snowflake account with appropriate permissions
- **Database Access**: READ permissions on target database and all schemas
- **User Management**: Ability to modify user settings (for public key setup)
- **Warehouse Access**: Access to a compute warehouse for query execution

### Required Knowledge
- Basic command line operations
- Understanding of environment variables
- Basic Python knowledge (helpful but not required)

## System Requirements

### Operating System
- **Windows**: Windows 10 or later
- **macOS**: macOS 10.14 or later  
- **Linux**: Ubuntu 18.04+, CentOS 7+, or equivalent

### Software Requirements
- **Python**: Version 3.8 or higher
- **pip**: Python package installer
- **OpenSSL**: For key generation (usually pre-installed)

### Hardware Requirements
- **RAM**: Minimum 4GB (8GB recommended for large exports)
- **Storage**: 1GB free space + space for exported data
- **Network**: Stable internet connection

## Installation Steps

### Step 1: Verify Python Installation

```bash
# Check Python version
python --version
# or
python3 --version

# Should show Python 3.8 or higher
```

If Python is not installed:
- **Windows**: Download from [python.org](https://python.org)
- **macOS**: Use Homebrew: `brew install python3`
- **Linux**: Use package manager: `sudo apt install python3 python3-pip`

### Step 2: Download the Utility

```bash
# Create project directory
mkdir snowflake-export-utility
cd snowflake-export-utility

# Download or copy all utility files:
# - snowflake_exporter.py
# - config.py
# - requirements.txt
# - .env.template
# - README.md
# - example_usage.py
```

### Step 3: Set Up Python Environment (Recommended)

```bash
# Create virtual environment
python -m venv snowflake-env

# Activate virtual environment
# On Windows:
snowflake-env\Scripts\activate
# On macOS/Linux:
source snowflake-env/bin/activate

# Verify activation (should show virtual environment path)
which python
```

### Step 4: Install Dependencies

```bash
# Install required packages
pip install -r requirements.txt

# Verify installation
pip list
```

Expected packages:
- snowflake-connector-python
- pandas
- openpyxl
- cryptography
- python-dotenv
- tqdm

## Snowflake Setup

### Step 1: Generate RSA Key Pair

```bash
# Create keys directory
mkdir keys
cd keys

# Generate private key (2048-bit RSA)
openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out snowflake_private_key.p8 -nocrypt

# Generate public key
openssl rsa -in snowflake_private_key.p8 -pubout -out snowflake_public_key.pub

# Set secure permissions (Linux/macOS)
chmod 600 snowflake_private_key.p8
chmod 644 snowflake_public_key.pub
```

### Step 2: Extract Public Key Content

```bash
# Display public key content (copy this)
cat snowflake_public_key.pub
```

Copy the content between `-----BEGIN PUBLIC KEY-----` and `-----END PUBLIC KEY-----` (excluding the header/footer lines).

### Step 3: Configure Snowflake User

Connect to Snowflake and run:

```sql
-- Replace 'YOUR_USERNAME' with your actual username
-- Replace 'YOUR_PUBLIC_KEY_CONTENT' with the key content from Step 2
ALTER USER YOUR_USERNAME SET RSA_PUBLIC_KEY='YOUR_PUBLIC_KEY_CONTENT';

-- Verify the key was set
DESC USER YOUR_USERNAME;
```

### Step 4: Verify Permissions

Ensure your user has the necessary permissions:

```sql
-- Check current role and permissions
SELECT CURRENT_ROLE();
SELECT CURRENT_DATABASE();
SELECT CURRENT_WAREHOUSE();

-- Test database access
SHOW SCHEMAS IN DATABASE YOUR_DATABASE_NAME;

-- Test table access (replace with actual schema name)
SHOW TABLES IN SCHEMA YOUR_DATABASE_NAME.YOUR_SCHEMA_NAME;

-- Test data access (replace with actual table)
SELECT COUNT(*) FROM YOUR_DATABASE_NAME.YOUR_SCHEMA_NAME.YOUR_TABLE_NAME;
```

## Configuration

### Step 1: Create Environment File

```bash
# Copy template to create your configuration
cp .env.template .env
```

### Step 2: Edit Configuration

Open `.env` file and configure:

```env
# Snowflake Connection Settings
SNOWFLAKE_ACCOUNT=your-account.snowflakecomputing.com
SNOWFLAKE_USER=your-username
SNOWFLAKE_DATABASE=your-database-name
SNOWFLAKE_WAREHOUSE=your-warehouse-name
SNOWFLAKE_ROLE=your-role-name

# Private Key Settings
SNOWFLAKE_PRIVATE_KEY_PATH=./keys/snowflake_private_key.p8
SNOWFLAKE_PRIVATE_KEY_PASSPHRASE=

# Export Settings
EXPORT_FORMAT=csv
RECORDS_PER_TABLE=1000
OUTPUT_DIRECTORY=./snowflake_exports
```

### Step 3: Account Identifier Format

Your Snowflake account identifier can be in different formats:

**Legacy Format:**
```
account_name.region_id.cloud_platform
```

**New Format:**
```
orgname-account_name
```

**Examples:**
- `xy12345.us-east-1.aws`
- `myorg-myaccount`
- `xy12345.snowflakecomputing.com`

### Step 4: Validate Configuration

```bash
# Run validation example
python example_usage.py
# Choose option 5 for environment validation
```

## Testing

### Step 1: Test Connection

```bash
# Run connection test
python -c "
from snowflake_exporter import SnowflakeExporter
from config import SnowflakeConfig
from dotenv import load_dotenv

load_dotenv()
config = SnowflakeConfig()
exporter = SnowflakeExporter(config)

if exporter.connect():
    print('✓ Connection successful')
    exporter.disconnect()
else:
    print('✗ Connection failed')
"
```

### Step 2: Test Table Discovery

```bash
# Run table discovery test
python example_usage.py
# Choose option 4 for table discovery
```

### Step 3: Test Single Table Export

```bash
# Run single table export test
python example_usage.py
# Choose option 3 for single table export
```

### Step 4: Full Export Test

```bash
# Run full export (start with a small test)
python snowflake_exporter.py
```

## Deployment Options

### Option 1: Local Development Setup

**Use Case**: Development, testing, one-time exports

**Setup**:
```bash
# Clone/download to local machine
# Follow installation steps above
# Run manually when needed
python snowflake_exporter.py
```

### Option 2: Scheduled Execution

**Use Case**: Regular automated exports

**Linux/macOS (Cron)**:
```bash
# Edit crontab
crontab -e

# Add entry for daily export at 2 AM
0 2 * * * cd /path/to/snowflake-export-utility && source snowflake-env/bin/activate && python snowflake_exporter.py
```

**Windows (Task Scheduler)**:
1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (daily, weekly, etc.)
4. Set action to run: `python.exe`
5. Add arguments: `C:\path\to\snowflake_exporter.py`
6. Set start in: `C:\path\to\snowflake-export-utility`

### Option 3: Server Deployment

**Use Case**: Production environment, multiple users

**Setup**:
```bash
# Deploy to server
scp -r snowflake-export-utility user@server:/opt/

# Set up service user
sudo useradd -r -s /bin/false snowflake-export

# Set permissions
sudo chown -R snowflake-export:snowflake-export /opt/snowflake-export-utility
sudo chmod 600 /opt/snowflake-export-utility/keys/snowflake_private_key.p8

# Create systemd service (Linux)
sudo nano /etc/systemd/system/snowflake-export.service
```

**Service File Example**:
```ini
[Unit]
Description=Snowflake Data Export Service
After=network.target

[Service]
Type=oneshot
User=snowflake-export
WorkingDirectory=/opt/snowflake-export-utility
Environment=PATH=/opt/snowflake-export-utility/snowflake-env/bin
ExecStart=/opt/snowflake-export-utility/snowflake-env/bin/python snowflake_exporter.py

[Install]
WantedBy=multi-user.target
```

### Option 4: Docker Deployment

**Use Case**: Containerized environments

**Dockerfile**:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "snowflake_exporter.py"]
```

**Build and Run**:
```bash
# Build image
docker build -t snowflake-exporter .

# Run container
docker run -v $(pwd)/keys:/app/keys -v $(pwd)/exports:/app/snowflake_exports snowflake-exporter
```

## Troubleshooting

### Common Issues and Solutions

#### 1. Authentication Errors

**Error**: `Authentication failed`

**Solutions**:
- Verify public key is correctly added to Snowflake user
- Check private key file path and permissions
- Ensure private key format is correct (PKCS#8)
- Verify account identifier format

**Debug Steps**:
```bash
# Check private key format
openssl rsa -in keys/snowflake_private_key.p8 -text -noout

# Test key pair match
openssl rsa -in keys/snowflake_private_key.p8 -pubout | openssl md5
openssl rsa -pubin -in keys/snowflake_public_key.pub | openssl md5
```

#### 2. Connection Timeouts

**Error**: `Connection timeout`

**Solutions**:
- Check network connectivity
- Verify account URL is correct
- Ensure warehouse is running
- Check firewall settings

#### 3. Permission Denied

**Error**: `Permission denied` or `Access denied`

**Solutions**:
- Verify user has SELECT permissions on all tables
- Check role permissions
- Ensure database and schema access
- Verify warehouse usage permissions

**SQL to Check Permissions**:
```sql
-- Check current grants
SHOW GRANTS TO USER YOUR_USERNAME;
SHOW GRANTS TO ROLE YOUR_ROLE;

-- Check database access
SHOW GRANTS ON DATABASE YOUR_DATABASE;
```

#### 4. Memory Issues

**Error**: `Out of memory` or slow performance

**Solutions**:
- Reduce `RECORDS_PER_TABLE` setting
- Decrease `MAX_PARALLEL_EXPORTS`
- Use CSV format instead of Excel
- Process tables in smaller batches

#### 5. File Permission Errors

**Error**: `Permission denied` when writing files

**Solutions**:
```bash
# Check output directory permissions
ls -la snowflake_exports/

# Fix permissions
chmod 755 snowflake_exports/

# Check disk space
df -h
```

### Debug Mode

Enable detailed logging:

```python
# Edit snowflake_exporter.py
# Change logging level to DEBUG
logger.setLevel(logging.DEBUG)
```

### Getting Help

1. **Check log files** in the output directory
2. **Review error messages** carefully
3. **Test components individually** using example_usage.py
4. **Verify Snowflake connectivity** with a simple SQL client first
5. **Check system resources** (memory, disk space)

### Support Checklist

When seeking help, provide:
- [ ] Operating system and version
- [ ] Python version
- [ ] Error messages (full stack trace)
- [ ] Configuration (without sensitive data)
- [ ] Log files
- [ ] Steps to reproduce the issue
