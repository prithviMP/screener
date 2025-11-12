#!/usr/bin/env python3
"""
Database Schema Migration Script
Adds screener_sector and custom_sector columns if they don't exist
"""

import sqlite3
import sys
from pathlib import Path

def migrate_database(db_path: str = "screener_data.db"):
    """Add missing columns to existing database"""
    
    db_file = Path(db_path)
    
    if not db_file.exists():
        print(f"✓ Database doesn't exist yet: {db_path}")
        print("  (Will be created with correct schema on first use)")
        return True
    
    print(f"Migrating database: {db_path}")
    
    try:
        conn = sqlite3.connect(str(db_file))
        cursor = conn.cursor()
        
        # Check if columns exist
        cursor.execute("PRAGMA table_info(quarterly_data)")
        columns = [row[1] for row in cursor.fetchall()]
        
        print(f"Existing columns: {', '.join(columns)}")
        
        changes_made = False
        
        # Add screener_sector if missing
        if 'screener_sector' not in columns:
            print("  Adding column: screener_sector")
            cursor.execute("""
                ALTER TABLE quarterly_data 
                ADD COLUMN screener_sector TEXT
            """)
            changes_made = True
        else:
            print("  ✓ Column exists: screener_sector")
        
        # Add custom_sector if missing
        if 'custom_sector' not in columns:
            print("  Adding column: custom_sector")
            cursor.execute("""
                ALTER TABLE quarterly_data 
                ADD COLUMN custom_sector TEXT
            """)
            changes_made = True
        else:
            print("  ✓ Column exists: custom_sector")
        
        if changes_made:
            # Copy sector to custom_sector for existing data
            print("  Migrating existing data...")
            cursor.execute("""
                UPDATE quarterly_data 
                SET custom_sector = sector,
                    screener_sector = sector
                WHERE custom_sector IS NULL
            """)
            
            conn.commit()
            print("✅ Migration successful!")
        else:
            print("✅ Database schema is already up to date!")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Migrate database schema')
    parser.add_argument('--db-file', type=str, default='screener_data.db',
                       help='Path to database file')
    
    args = parser.parse_args()
    
    success = migrate_database(args.db_file)
    sys.exit(0 if success else 1)

