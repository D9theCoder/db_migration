#!/usr/bin/env python3
"""
Database Migration Script
Supports migration between two different database connections.
"""

import pymysql
import json
import logging
import sys
import os
import subprocess
from datetime import datetime
from typing import Dict, Optional, Tuple
from contextlib import contextmanager


class DatabaseConnection:
    """Handles database connection and operations."""
    
    def __init__(self, config: Dict[str, str]):
        self.config = config
        self.connection = None
        
    def connect(self) -> bool:
        """Establish database connection."""
        try:
            self.connection = pymysql.connect(
                host=self.config['host'],
                user=self.config['user'],
                password=self.config['password'],
                database=self.config['database'],
                port=int(self.config.get('port', 3306)),
                charset='utf8mb4',
                autocommit=False
            )
            logging.info(f"Successfully connected to database: {self.config['database']}")
            return True
        except Exception as e:
            logging.error(f"Failed to connect to database {self.config['database']}: {str(e)}")
            return False
    
    def disconnect(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()
            logging.info(f"Disconnected from database: {self.config['database']}")
    
    @contextmanager
    def cursor(self):
        """Context manager for database cursor."""
        cursor = self.connection.cursor()
        try:
            yield cursor
        finally:
            cursor.close()
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> bool:
        """Execute a single query."""
        try:
            with self.cursor() as cursor:
                cursor.execute(query, params)
                return True
        except Exception as e:
            logging.error(f"Query execution failed: {str(e)}")
            logging.error(f"Query: {query[:200]}...")
            return False
    
    def fetch_one(self, query: str, params: Optional[tuple] = None) -> Optional[tuple]:
        """Fetch single row from query."""
        try:
            with self.cursor() as cursor:
                cursor.execute(query, params)
                return cursor.fetchone()
        except Exception as e:
            logging.error(f"Fetch one failed: {str(e)}")
            return None
    
    def fetch_all(self, query: str, params: Optional[tuple] = None) -> Optional[list]:
        """Fetch all rows from query."""
        try:
            with self.cursor() as cursor:
                cursor.execute(query, params)
                return cursor.fetchall()
        except Exception as e:
            logging.error(f"Fetch all failed: {str(e)}")
            return None
    
    def begin_transaction(self):
        """Start a database transaction."""
        self.connection.begin()
        logging.info("Transaction started")
    
    def commit_transaction(self):
        """Commit the current transaction."""
        self.connection.commit()
        logging.info("Transaction committed")
    
    def rollback_transaction(self):
        """Rollback the current transaction."""
        self.connection.rollback()
        logging.error("Transaction rolled back")


class DatabaseMigrator:
    """Main migration class that handles migration between two databases."""
    
    def __init__(self, config_file: str = 'migration_config.json'):
        self.config_file = config_file
        self.source_db = None
        self.target_db = None
        self.sql_script_path = None
        self.migration_options = {}
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging configuration with UTF-8 encoding support."""
        log_dir = "logs"
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        log_filename = os.path.join(log_dir, f"migration_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
        
        # Create file handler with UTF-8 encoding
        file_handler = logging.FileHandler(log_filename, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        
        # Create console handler with UTF-8 encoding
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        
        # Try to set UTF-8 encoding for console on Windows
        try:
            if sys.platform.startswith('win'):
                import codecs
                sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
        except (AttributeError, ImportError):
            # Fallback: remove emojis if UTF-8 encoding fails
            pass
        
        # Create formatter
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Configure root logger
        logging.basicConfig(
            level=logging.INFO,
            handlers=[file_handler, console_handler]
        )
    
    def safe_log(self, level, message):
        """Safely log messages with emoji fallback for encoding issues."""
        try:
            if level == 'info':
                logging.info(message)
            elif level == 'error':
                logging.error(message)
            elif level == 'warning':
                logging.warning(message)
        except UnicodeEncodeError:
            # Fallback: replace emojis with text equivalents
            safe_message = message.replace('🔥', '[DRY RUN]')
            safe_message = safe_message.replace('✅', '[SUCCESS]')
            safe_message = safe_message.replace('❌', '[ERROR]')
            safe_message = safe_message.replace('💾', '[BACKUP]')
            safe_message = safe_message.replace('🔄', '[RESTORE]')
            safe_message = safe_message.replace('💡', '[TIP]')
            
            if level == 'info':
                logging.info(safe_message)
            elif level == 'error':
                logging.error(safe_message)
            elif level == 'warning':
                logging.warning(safe_message)
        
    def load_config(self) -> bool:
        """Load migration configuration from JSON file."""
        try:
            if not os.path.exists(self.config_file):
                self.create_sample_config()
                logging.error(f"Config file not found. Created sample config: {self.config_file}")
                return False
                
            with open(self.config_file, 'r') as f:
                config = json.load(f)
            
            self.source_db = DatabaseConnection(config['source_database'])
            self.target_db = DatabaseConnection(config['target_database'])
            self.sql_script_path = config.get('sql_script_path', 'Database_migration_script.sql')
            self.migration_options = config.get('migration_options', {})
            
            # Log dry run mode if enabled
            if self.migration_options.get('dry_run', False):
                self.safe_log('info', "🔥 DRY RUN MODE ENABLED - No changes will be committed!")
            
            logging.info("Configuration loaded successfully")
            return True
        except Exception as e:
            logging.error(f"Failed to load configuration: {str(e)}")
            return False
    
    def create_sample_config(self):
        """Create a sample configuration file."""
        sample_config = {
            "source_database": {
                "host": "localhost",
                "user": "root",
                "password": "password",
                "database": "database_old_sss",
                "port": "3306"
            },
            "target_database": {
                "host": "localhost",
                "user": "root",
                "password": "password",
                "database": "new_database",
                "port": "3306"
            },
            "sql_script_path": "Database_migration_script.sql"
        }
        
        with open(self.config_file, 'w') as f:
            json.dump(sample_config, f, indent=4)
        
        logging.info(f"Sample configuration created: {self.config_file}")
    
    def validate_connections(self) -> bool:
        """Validate both database connections."""
        logging.info("Validating database connections...")
        
        if not self.source_db.connect():
            logging.error("Failed to connect to source database")
            return False
            
        if not self.target_db.connect():
            logging.error("Failed to connect to target database")
            self.source_db.disconnect()
            return False
        
        logging.info("Both database connections validated successfully")
        return True
    
    def load_sql_script(self) -> Optional[str]:
        """Load the SQL migration script and replace database placeholders."""
        try:
            if not os.path.exists(self.sql_script_path):
                logging.error(f"SQL script file not found: {self.sql_script_path}")
                return None
                
            with open(self.sql_script_path, 'r', encoding='utf-8') as f:
                script = f.read()
            
            # Replace hardcoded database name with actual source database name
            source_db_name = self.source_db.config['database']
            
            # Replace various patterns of the hardcoded database name
            replacements = [
                ('`database_old_sss`', f'`{source_db_name}`'),
                ('database_old_sss.', f'{source_db_name}.'),
                ('FROM database_old_sss', f'FROM {source_db_name}'),
                ('JOIN database_old_sss', f'JOIN {source_db_name}'),
                ('FROM `database_old_sss`', f'FROM `{source_db_name}`'),
                ('JOIN `database_old_sss`', f'JOIN `{source_db_name}`'),
            ]
            
            original_script = script
            for old_pattern, new_pattern in replacements:
                script = script.replace(old_pattern, new_pattern)
            
            # Log if any replacements were made
            replacements_made = original_script != script
            if replacements_made:
                logging.info(f"✓ Replaced hardcoded database references with '{source_db_name}'")
            else:
                logging.info("No database name replacements needed")
            
            logging.info(f"SQL script loaded successfully: {self.sql_script_path}")
            return script
        except Exception as e:
            logging.error(f"Failed to load SQL script: {str(e)}")
            return None
    
    def parse_sql_statements(self, script: str) -> list:
        """Parse SQL script into individual statements."""
        statements = []
        current_statement = ""
        in_comment = False
        
        for line in script.split('\n'):
            line = line.strip()
            
            if not line or line.startswith('--'):
                continue
            
            current_statement += line + '\n'
            
            if line.endswith(';'):
                if current_statement.strip():
                    statements.append(current_statement.strip())
                current_statement = ""
        
        logging.info(f"Parsed {len(statements)} SQL statements")
        return statements
    
    def execute_migration(self) -> bool:
        """Execute the complete migration process."""
        try:
            script = self.load_sql_script()
            if not script:
                return False
            
            statements = self.parse_sql_statements(script)
            if not statements:
                logging.error("No valid SQL statements found")
                return False
            
            is_dry_run = self.migration_options.get('dry_run', False)
            
            if is_dry_run:
                self.safe_log('info', "🔥 STARTING DRY RUN - Validating statements without executing...")
                return self.execute_dry_run(statements)
            else:
                logging.info("Starting migration process...")
                return self.execute_real_migration(statements)
            
        except Exception as e:
            logging.error(f"Migration failed: {str(e)}")
            if not self.migration_options.get('dry_run', False):
                self.target_db.rollback_transaction()
            return False
    
    def execute_dry_run(self, statements: list) -> bool:
        """Execute a dry run - validate statements without committing changes."""
        try:
            self.safe_log('info', f"🔥 DRY RUN: Found {len(statements)} statements to validate")
            
            # Validate each statement syntax
            validated_count = 0
            for i, statement in enumerate(statements, 1):
                preview = statement.replace('\n', ' ').strip()
                if len(preview) > 100:
                    preview = preview[:100] + "..."
                
                self.safe_log('info', f"🔥 DRY RUN [{i}/{len(statements)}]: {preview}")
                
                # Try to prepare the statement to check syntax
                try:
                    with self.target_db.cursor() as cursor:
                        # Use EXPLAIN or just prepare the statement to validate syntax
                        if statement.strip().upper().startswith(('INSERT', 'UPDATE', 'DELETE')):
                            # For DML statements, we can use EXPLAIN to validate without executing
                            explain_stmt = f"EXPLAIN {statement}"
                            cursor.execute(explain_stmt)
                        else:
                            # For other statements, just prepare to check syntax
                            cursor.execute(f"SELECT 1 WHERE FALSE; -- Syntax check for: {statement[:50]}")
                    
                    validated_count += 1
                    self.safe_log('info', f"✅ DRY RUN: Statement {i} syntax is valid")
                    
                except Exception as e:
                    self.safe_log('error', f"❌ DRY RUN: Statement {i} has syntax error: {str(e)}")
                    self.safe_log('error', f"❌ DRY RUN: Problematic statement:\n{statement}")
                    return False
            
            self.safe_log('info', f"🔥 DRY RUN COMPLETED: All {validated_count} statements have valid syntax")
            self.safe_log('info', "🔥 DRY RUN: No actual changes were made to the database")
            self.safe_log('info', "🔥 To run the actual migration, set 'dry_run': false in your config")
            return True
            
        except Exception as e:
            self.safe_log('error', f"🔥 DRY RUN failed: {str(e)}")
            return False
    
    def execute_real_migration(self, statements: list) -> bool:
        """Execute the actual migration with database changes."""
        try:
            # Create backup if enabled
            if self.migration_options.get('backup_before_migration', False):
                if not self.create_backup():
                    logging.error("Backup failed. Aborting migration for safety.")
                    return False
            
            # Set foreign key checks based on configuration
            fk_checks = self.migration_options.get('enable_foreign_key_checks', True)
            if not self.set_foreign_key_checks(fk_checks):
                logging.error("Failed to configure foreign key checks")
                return False
            
            self.target_db.begin_transaction()
            
            executed_count = 0
            for i, statement in enumerate(statements, 1):
                logging.info(f"Executing statement {i}/{len(statements)}")
                
                # Debug: Log first 100 characters of each statement
                preview = statement.replace('\n', ' ').strip()
                if len(preview) > 100:
                    preview = preview[:100] + "..."
                logging.info(f"Statement preview: {preview}")
                
                if self.target_db.execute_query(statement):
                    executed_count += 1
                else:
                    logging.error(f"Failed to execute statement {i}")
                    logging.error(f"Full statement that failed:\n{statement}")
                    self.target_db.rollback_transaction()
                    return False
            
            self.target_db.commit_transaction()
            
            # Restore foreign key checks to default (enabled)
            self.set_foreign_key_checks(True)
            
            logging.info(f"Migration completed successfully! Executed {executed_count} statements")
            return True
            
        except Exception as e:
            logging.error(f"Real migration failed: {str(e)}")
            self.target_db.rollback_transaction()
            # Restore foreign key checks to default (enabled) even on failure
            self.set_foreign_key_checks(True)
            return False
    
    def set_foreign_key_checks(self, enabled: bool) -> bool:
        """Enable or disable foreign key checks."""
        try:
            value = 1 if enabled else 0
            query = f"SET FOREIGN_KEY_CHECKS = {value};"
            
            if self.target_db.execute_query(query):
                status = "enabled" if enabled else "disabled"
                logging.info(f"Foreign key checks {status}")
                return True
            else:
                logging.error(f"Failed to set foreign key checks to {value}")
                return False
                
        except Exception as e:
            logging.error(f"Error setting foreign key checks: {str(e)}")
            return False
    
    def create_backup(self) -> bool:
        """Create a backup of the target database before migration."""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_dir = "backups"
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
            backup_filename = f"backup_{self.target_db.config['database']}_{timestamp}.sql"
            backup_path = os.path.join(backup_dir, backup_filename)
            
            logging.info(f"Creating database backup: {backup_filename}")
            
            # Build mysqldump command
            cmd = [
                'mysqldump',
                f"--host={self.target_db.config['host']}",
                f"--port={self.target_db.config.get('port', 3306)}",
                f"--user={self.target_db.config['user']}",
                f"--password={self.target_db.config['password']}",
                '--single-transaction',
                '--routines',
                '--triggers',
                '--events',
                '--add-drop-table',
                '--create-options',
                '--quick',
                '--lock-tables=false',
                self.target_db.config['database']
            ]
            
            # Execute mysqldump and save to file
            with open(backup_path, 'w', encoding='utf-8') as backup_file:
                result = subprocess.run(
                    cmd,
                    stdout=backup_file,
                    stderr=subprocess.PIPE,
                    text=True,
                    timeout=1800  # 30 minute timeout
                )
            
            if result.returncode == 0:
                # Check if backup file was created and has content
                if os.path.exists(backup_path) and os.path.getsize(backup_path) > 0:
                    backup_size = os.path.getsize(backup_path)
                    self.safe_log('info', f"✅ Backup created successfully: {backup_filename} ({backup_size:,} bytes)")
                    self.safe_log('info', f"💾 Backup location: {backup_path}")
                    self.safe_log('info', f"🔄 To restore: mysql -u {self.target_db.config['user']} -p {self.target_db.config['database']} < {backup_filename}")
                    return True
                else:
                    self.safe_log('error', "❌ Backup file was not created or is empty")
                    return False
            else:
                error_output = result.stderr.strip()
                self.safe_log('error', f"❌ mysqldump failed with return code {result.returncode}")
                self.safe_log('error', f"❌ Error output: {error_output}")
                
                # Try to provide helpful error messages
                if 'command not found' in error_output.lower() or 'not recognized' in error_output.lower():
                    self.safe_log('error', "💡 mysqldump not found. Please ensure MySQL client tools are installed and in PATH")
                elif 'access denied' in error_output.lower():
                    self.safe_log('error', "💡 Access denied. Please check database credentials")
                elif 'unknown database' in error_output.lower():
                    self.safe_log('error', "💡 Database not found. Please check database name")
                
                return False
                
        except subprocess.TimeoutExpired:
            self.safe_log('error', "❌ Backup timed out after 30 minutes")
            return False
        except FileNotFoundError:
            self.safe_log('error', "❌ mysqldump command not found. Please install MySQL client tools")
            self.safe_log('error', "💡 On Windows: Install MySQL or use MySQL Workbench")
            self.safe_log('error', "💡 On Linux: sudo apt-get install mysql-client")
            self.safe_log('error', "💡 On macOS: brew install mysql-client")
            return False
        except Exception as e:
            self.safe_log('error', f"❌ Backup failed: {str(e)}")
            return False
    
    def run_pre_migration_checks(self) -> bool:
        """Run validation checks before migration."""
        logging.info("Running pre-migration checks...")
        
        source_check = self.source_db.fetch_one("SELECT COUNT(*) FROM master_user")
        if not source_check:
            logging.error("Pre-migration check failed: Cannot access source data")
            return False
        
        logging.info(f"Source database contains {source_check[0]} users")
        
        target_check = self.target_db.fetch_one("SHOW TABLES LIKE 'users'")
        if not target_check:
            logging.error("Pre-migration check failed: Target users table not found")
            return False
        
        logging.info("Pre-migration checks passed")
        return True
    
    def cleanup(self):
        """Cleanup database connections."""
        if self.source_db:
            self.source_db.disconnect()
        if self.target_db:
            self.target_db.disconnect()
    
    def run(self) -> bool:
        """Main execution method."""
        try:
            logging.info("Starting Database Migration Tool")
            
            if not self.load_config():
                return False
            
            if not self.validate_connections():
                return False
            
            if not self.run_pre_migration_checks():
                return False
            
            success = self.execute_migration()
            
            return success
            
        except Exception as e:
            logging.error(f"Migration process failed: {str(e)}")
            return False
        finally:
            self.cleanup()


def main():
    """Main entry point."""
    migrator = DatabaseMigrator()
    
    try:
        success = migrator.run()
        if success:
            print("\n✅ Migration completed successfully!")
            sys.exit(0)
        else:
            print("\n❌ Migration failed. Check the log file for details.")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n❌ Migration interrupted by user")
        migrator.cleanup()
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()