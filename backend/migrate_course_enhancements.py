#!/usr/bin/env python3
"""
Migration script to add course enhancement fields
Adds Category model and new fields to Course, Module, and Topic models
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import text, inspect
from app.core.database import engine, SessionLocal
from app.models import Category, Course, Module, Topic

print("=" * 80)
print("COURSE ENHANCEMENT MIGRATION")
print("=" * 80)
print()

db = SessionLocal()

try:
    with engine.connect() as conn:
        inspector = inspect(engine)
        
        # Step 1: Create categories table
        print("[1] Creating categories table...")
        if 'categories' not in inspector.get_table_names():
            conn.execute(text("""
                CREATE TABLE categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name VARCHAR(100) NOT NULL UNIQUE,
                    slug VARCHAR(100) NOT NULL UNIQUE,
                    description TEXT,
                    icon VARCHAR(50),
                    display_order INTEGER DEFAULT 0,
                    is_active BOOLEAN DEFAULT 1,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """))
            conn.commit()
            print("  ✅ Categories table created")
        else:
            print("  ⚠️  Categories table already exists")
        
        # Step 2: Add new columns to courses table
        print("\n[2] Adding new columns to courses table...")
        courses_columns = [col['name'] for col in inspector.get_columns('courses')]
        
        new_course_columns = {
            'category_id': 'INTEGER',
            'difficulty_level': 'VARCHAR(50)',
            'duration': 'VARCHAR(100)',
            'instructor_name': 'VARCHAR(200)',
            'instructor_bio': 'TEXT',
            'learning_outcomes': 'TEXT',  # JSON stored as TEXT in SQLite
            'prerequisites': 'TEXT',  # JSON stored as TEXT in SQLite
            'tags': 'TEXT'  # JSON stored as TEXT in SQLite
        }
        
        for col_name, col_type in new_course_columns.items():
            if col_name not in courses_columns:
                try:
                    conn.execute(text(f"ALTER TABLE courses ADD COLUMN {col_name} {col_type}"))
                    conn.commit()
                    print(f"  ✅ Added {col_name} to courses")
                except Exception as e:
                    print(f"  ⚠️  Could not add {col_name}: {e}")
            else:
                print(f"  ⚠️  Column {col_name} already exists in courses")
        
        # Add foreign key index for category_id
        try:
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_courses_category_id ON courses(category_id)"))
            conn.commit()
            print("  ✅ Created index on courses.category_id")
        except Exception as e:
            print(f"  ⚠️  Could not create index: {e}")
        
        # Step 3: Add new columns to modules table
        print("\n[3] Adding new columns to modules table...")
        modules_columns = [col['name'] for col in inspector.get_columns('modules')]
        
        if 'duration' not in modules_columns:
            try:
                conn.execute(text("ALTER TABLE modules ADD COLUMN duration VARCHAR(100)"))
                conn.commit()
                print("  ✅ Added duration to modules")
            except Exception as e:
                print(f"  ⚠️  Could not add duration: {e}")
        else:
            print("  ⚠️  Column duration already exists in modules")
        
        # Step 4: Add new columns to topics table
        print("\n[4] Adding new columns to topics table...")
        topics_columns = [col['name'] for col in inspector.get_columns('topics')]
        
        new_topic_columns = {
            'content': 'TEXT',
            'learning_objectives': 'TEXT',  # JSON stored as TEXT in SQLite
            'resources': 'TEXT',  # JSON stored as TEXT in SQLite
            'is_free_preview': 'BOOLEAN DEFAULT 0'
        }
        
        for col_name, col_type in new_topic_columns.items():
            if col_name not in topics_columns:
                try:
                    conn.execute(text(f"ALTER TABLE topics ADD COLUMN {col_name} {col_type}"))
                    conn.commit()
                    print(f"  ✅ Added {col_name} to topics")
                except Exception as e:
                    print(f"  ⚠️  Could not add {col_name}: {e}")
            else:
                print(f"  ⚠️  Column {col_name} already exists in topics")
        
        print("\n" + "=" * 80)
        print("✅ MIGRATION COMPLETE!")
        print("=" * 80)
        print()
        print("📊 Summary:")
        print("  - Created categories table")
        print("  - Added 8 new columns to courses table")
        print("  - Added 1 new column to modules table")
        print("  - Added 4 new columns to topics table")
        print()
        print("🚀 Next Steps:")
        print("  1. Run the production seeding script: python seed_production_courses.py")
        print("  2. Restart the backend server")
        print()

except Exception as e:
    print(f"\n❌ Migration failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
finally:
    db.close()

