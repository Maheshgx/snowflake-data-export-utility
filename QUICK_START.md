# Snowflake Data Export Utility - Quick Start Guide

## 🚀 5-Minute Setup

Get up and running with the Snowflake Data Export Utility in just 5 minutes!

### Prerequisites
- Python 3.8+ installed
- Snowflake account access
- OpenSSL available (usually pre-installed)

### Step 1: Automated Setup

Run the automated setup script:

```bash
python setup_script.py
```

This will:
- ✅ Check Python version
- ✅ Install dependencies
- ✅ Generate RSA key pair
- ✅ Create configuration template
- ✅ Display public key for Snowflake

### Step 2: Configure Snowflake Connection

Edit the `.env` file created by the setup:

```env
SNOWFLAKE_ACCOUNT=your-account.snowflakecomputing.com
SNOWFLAKE_USER=your-username
SNOWFLAKE_DATABASE=your-database-name
SNOWFLAKE_WAREHOUSE=your-warehouse-name
```

### Step 3: Add Public Key to Snowflake

Copy the public key displayed by the setup script and run in Snowflake:

```sql
ALTER USER your_username SET RSA_PUBLIC_KEY='MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA...';
```

### Step 4: Test and Run

Test your configuration:
```bash
python example_usage.py
# Choose option 5 for validation
```

Run your first export:
```bash
python snowflake_exporter.py
```

## 🎯 Expected Results

After running the export, you'll have:
- **35-48 CSV files** (for 5-6 schemas with 7-8 tables each)
- **1000+ records per file**
- **Organized output** in `./snowflake_exports/`
- **Summary report** with export statistics

## 📁 File Structure

```
your-project/
├── snowflake_exporter.py      # Main export utility
├── config.py                  # Configuration management
├── example_usage.py           # Usage examples
├── setup_script.py           # Automated setup
├── requirements.txt          # Python dependencies
├── .env                      # Your configuration
├── keys/
│   ├── snowflake_private_key.p8
│   └── snowflake_public_key.pub
└── snowflake_exports/        # Export output directory
    ├── schema1_table1_export_20241203_175500.csv
    ├── schema1_table2_export_20241203_175501.csv
    └── ...
```

## ⚡ Common Commands

```bash
# Full export (all tables, 1000 records each)
python snowflake_exporter.py

# Test connection only
python example_usage.py  # Choose option 5

# Discover tables without exporting
python example_usage.py  # Choose option 4

# Export single table for testing
python example_usage.py  # Choose option 3

# Custom configuration example
python example_usage.py  # Choose option 2
```

## 🔧 Quick Customization

### Export More Records
```env
# In .env file
RECORDS_PER_TABLE=5000
```

### Export to Excel
```env
# In .env file
EXPORT_FORMAT=excel
```

### Custom Output Directory
```env
# In .env file
OUTPUT_DIRECTORY=/path/to/your/exports
```

## 🆘 Quick Troubleshooting

### "Authentication failed"
- Verify public key is added to Snowflake user
- Check private key file path in `.env`

### "Connection timeout"
- Verify account identifier format
- Check network connectivity

### "Permission denied"
- Ensure user has SELECT permissions on all tables
- Verify warehouse access

### "Module not found"
- Run: `pip install -r requirements.txt`

## 📚 Need More Help?

- **DEPLOYMENT_GUIDE.md** - Complete setup instructions
- **USER_GUIDE.md** - Detailed usage guide
- **CONFIGURATION_GUIDE.md** - Advanced configuration
- **README.md** - Full documentation

## 🎉 Success Indicators

You'll know everything is working when you see:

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
```

**Congratulations! You're now ready to export data from your Snowflake database! 🎊**
