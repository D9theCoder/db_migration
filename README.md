# Database Migration Tool

A Python script to perform database migration between two different MySQL servers.

## Features

- ✅ Support for two different database connections (source and target)
- ✅ Transaction management with rollback capabilities
- ✅ Comprehensive error handling and logging
- ✅ Pre-migration validation checks
- ✅ SQL script parsing and execution
- ✅ Progress tracking and detailed logs

## Prerequisites

- Python 3.7 or higher
- MySQL/MariaDB servers (source and target)
- Required Python packages (see requirements.txt)

## Installation

1. Install required dependencies:

```bash
pip install -r requirements.txt
```

2. Copy the example configuration:

```bash
cp migration_config.json.example migration_config.json
```

3. Edit `migration_config.json` with your database credentials:

```json
{
    "source_database": {
        "host": "source_server_ip",
        "user": "username",
        "password": "password",
        "database": "database_old_sss",
        "port": "3306"
    },
    "target_database": {
        "host": "target_server_ip",
        "user": "username",
        "password": "password",
        "database": "new_database",
        "port": "3306"
    },
    "sql_script_path": "Database_migration_script.sql"
}
```

## Usage

Run the migration script:

```bash
python database_migrator.py
```

The script will:

1. Load configuration from `migration_config.json`
2. Validate both database connections
3. Run pre-migration checks
4. Execute the SQL migration script
5. Generate detailed logs

## Log Files

Migration logs are saved with timestamp:

- Format: `migration_YYYYMMDD_HHMMSS.log`
- Contains detailed execution information and any errors

## Error Handling

- All operations are wrapped in transactions
- Automatic rollback on any failure
- Detailed error logging for troubleshooting
- Pre-migration validation to catch issues early

## SQL Script Requirements

The SQL script should:

- Reference the source database as `database_old_sss`
- Use proper transaction management (START TRANSACTION, COMMIT)
- Handle data type conversions appropriately
- Include proper error handling for data inconsistencies

## Troubleshooting

1. **Connection Errors**: Check database credentials and network connectivity
2. **Permission Errors**: Ensure database user has sufficient privileges
3. **Data Errors**: Review the log file for specific SQL errors
4. **Transaction Errors**: Check for foreign key constraints or data validation issues

## Safety Features

- Transaction rollback on any error
- Pre-migration validation checks
- Comprehensive logging
- Configuration validation before execution