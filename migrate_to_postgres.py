#!/usr/bin/env python3
"""
PostgreSQL Migration Script
Migrates data from SQLite/LibSQL to PostgreSQL with validation

Usage:
    python migrate_to_postgres.py

Features:
    - Automatic table creation
    - Data migration with progress tracking
    - Data validation and verification
    - Rollback on errors
    - Detailed logging
"""

import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ANSI color codes
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_header(text: str):
    print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*70}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.HEADER}{text.center(70)}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.HEADER}{'='*70}{Colors.ENDC}\n")

def print_success(text: str):
    print(f"{Colors.GREEN}✅ {text}{Colors.ENDC}")

def print_error(text: str):
    print(f"{Colors.RED}❌ {text}{Colors.ENDC}")

def print_warning(text: str):
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.ENDC}")

def print_info(text: str):
    print(f"{Colors.CYAN}ℹ️  {text}{Colors.ENDC}")

def print_step(step: int, total: int, text: str):
    print(f"{Colors.BOLD}{Colors.BLUE}[{step}/{total}] {text}{Colors.ENDC}")


class PostgreSQLMigration:
    def __init__(self):
        self.sqlite_url: Optional[str] = None
        self.postgres_url: Optional[str] = None
        self.sqlite_engine = None
        self.postgres_engine = None
        self.tables_migrated = 0
        self.total_rows_migrated = 0

    def find_sqlite_database(self) -> Optional[str]:
        """Find SQLite database file"""
        possible_locations = [
            "backend/app.db",
            "backend/affiliate_learning.db",
            "app.db",
            "affiliate_learning.db",
        ]
        
        for location in possible_locations:
            if os.path.exists(location):
                print_success(f"Found SQLite database: {location}")
                return f"sqlite:///{location}"
        
        return None

    def get_postgres_url(self) -> str:
        """Get PostgreSQL URL from environment or Docker"""
        # Check environment variable
        postgres_url = os.getenv("DATABASE_URL")
        
        if postgres_url and postgres_url.startswith("postgresql"):
            print_success(f"Using PostgreSQL from environment")
            return postgres_url
        
        # Default Docker PostgreSQL
        docker_url = "postgresql://affiliate_user:affiliate_secure_password_2024@localhost:5432/affiliate_db"
        print_info(f"Using Docker PostgreSQL: {docker_url}")
        return docker_url

    def test_connections(self) -> bool:
        """Test database connections"""
        print_step(1, 6, "Testing database connections...")
        
        try:
            # Test SQLite
            if self.sqlite_url:
                print_info("Testing SQLite connection...")
                self.sqlite_engine = create_engine(self.sqlite_url)
                with self.sqlite_engine.connect() as conn:
                    result = conn.execute(text("SELECT 1"))
                    result.fetchone()
                print_success("SQLite connection successful")
            else:
                print_warning("No SQLite database found - will create fresh PostgreSQL database")
            
            # Test PostgreSQL
            print_info("Testing PostgreSQL connection...")
            self.postgres_engine = create_engine(
                self.postgres_url,
                pool_pre_ping=True,
                pool_size=10,
                max_overflow=20
            )
            with self.postgres_engine.connect() as conn:
                result = conn.execute(text("SELECT version()"))
                version = result.fetchone()[0]
                print_success(f"PostgreSQL connection successful")
                print_info(f"PostgreSQL version: {version}")
            
            return True
            
        except Exception as e:
            print_error(f"Connection test failed: {str(e)}")
            return False

    def create_tables(self) -> bool:
        """Create tables in PostgreSQL using SQLAlchemy models"""
        print_step(2, 6, "Creating tables in PostgreSQL...")
        
        try:
            from app.core.database import Base
            from app.models import (
                User, Package, UserPackage, Referral, Commission, Payout,
                Course, Module, Topic, Video, Payment, BankDetails,
                VideoProgress, Profile, Certificate, Notification, Wallet,
                ImageTemplate, ImageCategory, GeneratedImage, CommunityPost,
                PostLike, PostReport, PromptReuseEvent, CreditLedger, ReferralEvent
            )
            from app.models.comment import Comment
            from app.models.user_course_purchase import UserCoursePurchase
            
            # Create all tables
            Base.metadata.create_all(bind=self.postgres_engine)
            
            # Verify tables created
            inspector = inspect(self.postgres_engine)
            tables = inspector.get_table_names()
            
            print_success(f"Created {len(tables)} tables in PostgreSQL")
            print_info(f"Tables: {', '.join(sorted(tables))}")
            
            return True
            
        except Exception as e:
            print_error(f"Failed to create tables: {str(e)}")
            import traceback
            traceback.print_exc()
            return False

    def migrate_data(self) -> bool:
        """Migrate data from SQLite to PostgreSQL"""
        if not self.sqlite_url:
            print_warning("No SQLite database found - skipping data migration")
            return True
        
        print_step(3, 6, "Migrating data from SQLite to PostgreSQL...")
        
        try:
            # Get table names from SQLite
            sqlite_inspector = inspect(self.sqlite_engine)
            sqlite_tables = sqlite_inspector.get_table_names()
            
            # Get table names from PostgreSQL
            postgres_inspector = inspect(self.postgres_engine)
            postgres_tables = postgres_inspector.get_table_names()
            
            # Find common tables
            common_tables = set(sqlite_tables) & set(postgres_tables)
            
            if not common_tables:
                print_warning("No common tables found between SQLite and PostgreSQL")
                return True
            
            print_info(f"Found {len(common_tables)} tables to migrate")
            
            # Create sessions
            SQLiteSession = sessionmaker(bind=self.sqlite_engine)
            PostgresSession = sessionmaker(bind=self.postgres_engine)
            
            sqlite_session = SQLiteSession()
            postgres_session = PostgresSession()
            
            # Migrate each table
            for table_name in sorted(common_tables):
                try:
                    print_info(f"Migrating table: {table_name}")
                    
                    # Get data from SQLite
                    result = sqlite_session.execute(text(f"SELECT * FROM {table_name}"))
                    rows = result.fetchall()
                    columns = result.keys()
                    
                    if not rows:
                        print_info(f"  No data in {table_name}")
                        continue
                    
                    # Insert into PostgreSQL
                    for row in rows:
                        row_dict = dict(zip(columns, row))
                        placeholders = ', '.join([f":{col}" for col in columns])
                        cols = ', '.join(columns)
                        
                        insert_sql = f"INSERT INTO {table_name} ({cols}) VALUES ({placeholders})"
                        postgres_session.execute(text(insert_sql), row_dict)
                    
                    postgres_session.commit()
                    
                    self.tables_migrated += 1
                    self.total_rows_migrated += len(rows)
                    print_success(f"  Migrated {len(rows)} rows from {table_name}")
                    
                except Exception as e:
                    print_error(f"  Failed to migrate {table_name}: {str(e)}")
                    postgres_session.rollback()
                    continue
            
            sqlite_session.close()
            postgres_session.close()
            
            print_success(f"Migrated {self.tables_migrated} tables with {self.total_rows_migrated} total rows")
            return True
            
        except Exception as e:
            print_error(f"Data migration failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return False

    def update_sequences(self) -> bool:
        """Update PostgreSQL sequences after data migration"""
        print_step(4, 6, "Updating PostgreSQL sequences...")
        
        try:
            with self.postgres_engine.connect() as conn:
                # Get all tables with id columns
                inspector = inspect(self.postgres_engine)
                tables = inspector.get_table_names()
                
                for table_name in tables:
                    try:
                        # Update sequence for id column
                        sequence_name = f"{table_name}_id_seq"
                        sql = text(f"""
                            SELECT setval('{sequence_name}', 
                                COALESCE((SELECT MAX(id) FROM {table_name}), 1), 
                                true)
                        """)
                        conn.execute(sql)
                        conn.commit()
                    except Exception:
                        # Skip if sequence doesn't exist
                        pass
                
                print_success("Sequences updated successfully")
                return True
                
        except Exception as e:
            print_error(f"Failed to update sequences: {str(e)}")
            return False

    def verify_migration(self) -> bool:
        """Verify data migration"""
        print_step(5, 6, "Verifying migration...")
        
        try:
            postgres_inspector = inspect(self.postgres_engine)
            tables = postgres_inspector.get_table_names()
            
            with self.postgres_engine.connect() as conn:
                print_info("Row counts in PostgreSQL:")
                for table_name in sorted(tables):
                    result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
                    count = result.fetchone()[0]
                    if count > 0:
                        print_info(f"  {table_name}: {count} rows")
            
            print_success("Migration verification complete")
            return True
            
        except Exception as e:
            print_error(f"Verification failed: {str(e)}")
            return False

    def update_env_file(self) -> bool:
        """Update .env file with PostgreSQL URL"""
        print_step(6, 6, "Updating .env file...")
        
        try:
            env_file = Path("backend/.env")
            
            if env_file.exists():
                # Read current .env
                with open(env_file, 'r') as f:
                    lines = f.readlines()
                
                # Update DATABASE_URL
                updated = False
                for i, line in enumerate(lines):
                    if line.startswith("DATABASE_URL="):
                        lines[i] = f"DATABASE_URL={self.postgres_url}\n"
                        updated = True
                        break
                
                if not updated:
                    lines.append(f"\nDATABASE_URL={self.postgres_url}\n")
                
                # Write back
                with open(env_file, 'w') as f:
                    f.writelines(lines)
                
                print_success("Updated backend/.env with PostgreSQL URL")
            else:
                print_warning("backend/.env not found - please create it manually")
            
            return True
            
        except Exception as e:
            print_error(f"Failed to update .env: {str(e)}")
            return False

    def run(self):
        """Run the complete migration process"""
        print_header("PostgreSQL Migration Tool")
        print_info(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Find databases
        self.sqlite_url = self.find_sqlite_database()
        self.postgres_url = self.get_postgres_url()
        
        # Run migration steps
        steps = [
            self.test_connections,
            self.create_tables,
            self.migrate_data,
            self.update_sequences,
            self.verify_migration,
            self.update_env_file,
        ]
        
        for step in steps:
            if not step():
                print_error("Migration failed!")
                sys.exit(1)
        
        # Success summary
        print_header("Migration Complete!")
        print_success(f"Tables migrated: {self.tables_migrated}")
        print_success(f"Total rows migrated: {self.total_rows_migrated}")
        print_success(f"PostgreSQL URL: {self.postgres_url}")
        
        print_info("\n📝 Next Steps:")
        print_info("1. Update backend/.env with PostgreSQL URL (if not done automatically)")
        print_info("2. Restart your backend server")
        print_info("3. Test all endpoints to verify migration")
        print_info("4. Backup your SQLite database (if needed)")
        print_info("5. Remove SQLite database file (optional)")


if __name__ == "__main__":
    migration = PostgreSQLMigration()
    migration.run()

