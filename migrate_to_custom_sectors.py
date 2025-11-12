#!/usr/bin/env python3
"""
Database Migration Script: Screener.in Sectors -> Custom Workbook Sectors

This script:
1. Adds new columns to quarterly_data table
2. Migrates existing data to use custom sector names
3. Updates all sector references
4. Verifies migration integrity
"""

import sqlite3
import json
import logging
from pathlib import Path
from datetime import datetime
try:
    from typing import Dict
except ImportError:
    Dict = dict
from settings_manager import SettingsManager

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SectorMigration:
    """Handles migration from Screener.in sectors to custom sectors"""
    
    def __init__(self, db_path="screener_data.db"):
        self.db_path = Path(db_path)
        self.backup_path = Path(str(db_path).replace('.db', f'_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'))
        self.conn = None
        self.settings_manager = SettingsManager()
        
    def connect(self):
        """Connect to database"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row
            logger.info(f"Connected to database: {self.db_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            return False
    
    def backup_database(self):
        """Create backup of database before migration"""
        try:
            import shutil
            shutil.copy2(self.db_path, self.backup_path)
            logger.info(f"Database backed up to: {self.backup_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to backup database: {e}")
            return False
    
    def check_columns_exist(self) -> bool:
        """Check if new columns already exist"""
        cursor = self.conn.cursor()
        cursor.execute("PRAGMA table_info(quarterly_data)")
        columns = [row[1] for row in cursor.fetchall()]
        
        has_screener_sector = 'screener_sector' in columns
        has_custom_sector = 'custom_sector' in columns
        
        logger.info(f"screener_sector column exists: {has_screener_sector}")
        logger.info(f"custom_sector column exists: {has_custom_sector}")
        
        return has_screener_sector and has_custom_sector
    
    def add_new_columns(self):
        """Add screener_sector and custom_sector columns"""
        try:
            cursor = self.conn.cursor()
            
            # Check if columns already exist
            if self.check_columns_exist():
                logger.info("Columns already exist, skipping creation")
                return True
            
            # Add screener_sector column (stores original Screener.in sector)
            try:
                cursor.execute("""
                    ALTER TABLE quarterly_data 
                    ADD COLUMN screener_sector TEXT
                """)
                logger.info("Added screener_sector column")
            except sqlite3.OperationalError as e:
                if "duplicate column" in str(e).lower():
                    logger.info("screener_sector column already exists")
                else:
                    raise
            
            # Add custom_sector column (stores workbook sector name)
            try:
                cursor.execute("""
                    ALTER TABLE quarterly_data 
                    ADD COLUMN custom_sector TEXT
                """)
                logger.info("Added custom_sector column")
            except sqlite3.OperationalError as e:
                if "duplicate column" in str(e).lower():
                    logger.info("custom_sector column already exists")
                else:
                    raise
            
            self.conn.commit()
            return True
            
        except Exception as e:
            logger.error(f"Failed to add columns: {e}")
            self.conn.rollback()
            return False
    
    def get_sector_mappings(self) -> Dict[str, str]:
        """Load sector mappings from settings"""
        mappings = self.settings_manager.load_sector_mappings()
        
        # Add default mappings if none exist
        if not mappings:
            default_mappings = {
                "IT - Services": "IT",
                "IT - Software": "IT",
                "IT - Hardware": "IT",
                "Banks": "Banking",
                "Financial Technology (Fintech)": "Banking",
                "Pharmaceuticals & Biotechnology": "Pharma",
                "Healthcare Services": "Pharma",
                "Healthcare Equipment & Supplies": "Pharma",
                "Oil": "Energy",
                "Gas": "Energy",
                "Petroleum Products": "Energy",
                "Consumable Fuels": "Energy",
                "Power": "Energy",
                "Food Products": "FMCG",
                "Beverages": "FMCG",
                "Household Products": "FMCG",
                "Personal Products": "FMCG",
                "Diversified FMCG": "FMCG",
                "Automobiles": "Auto",
                "Auto Components": "Auto",
                "Agricultural, Commercial & Construction Vehicles": "Auto",
                "Aerospace & Defense": "Defence"
            }
            self.settings_manager.save_sector_mappings(default_mappings)
            mappings = default_mappings
            logger.info(f"Created {len(mappings)} default sector mappings")
        else:
            logger.info(f"Loaded {len(mappings)} existing sector mappings")
        
        return mappings
    
    def migrate_existing_data(self):
        """Migrate existing data to use custom sectors"""
        try:
            cursor = self.conn.cursor()
            
            # Get sector mappings
            mappings = self.get_sector_mappings()
            
            # Step 1: Copy existing 'sector' values to 'screener_sector'
            logger.info("Step 1: Copying sector to screener_sector...")
            cursor.execute("""
                UPDATE quarterly_data 
                SET screener_sector = sector
                WHERE screener_sector IS NULL
            """)
            rows_updated = cursor.rowcount
            logger.info(f"Updated screener_sector for {rows_updated} rows")
            
            # Step 2: Map sectors using sector_mappings
            logger.info("Step 2: Mapping to custom sectors...")
            
            # Get all distinct sectors
            cursor.execute("""
                SELECT DISTINCT sector 
                FROM quarterly_data 
                WHERE sector IS NOT NULL
            """)
            distinct_sectors = [row[0] for row in cursor.fetchall()]
            logger.info(f"Found {len(distinct_sectors)} distinct sectors")
            
            # Map each sector
            mapped_count = 0
            unmapped_sectors = []
            
            for screener_sector in distinct_sectors:
                custom_sector = mappings.get(screener_sector, screener_sector)
                
                if custom_sector != screener_sector:
                    mapped_count += 1
                else:
                    unmapped_sectors.append(screener_sector)
                
                # Update rows with this sector
                cursor.execute("""
                    UPDATE quarterly_data 
                    SET custom_sector = ?
                    WHERE sector = ? AND custom_sector IS NULL
                """, (custom_sector, screener_sector))
                
                logger.info(f"  Mapped '{screener_sector}' -> '{custom_sector}' ({cursor.rowcount} rows)")
            
            # Step 3: Update 'sector' column to be custom_sector
            logger.info("Step 3: Updating sector column to custom_sector...")
            cursor.execute("""
                UPDATE quarterly_data 
                SET sector = custom_sector
                WHERE custom_sector IS NOT NULL
            """)
            logger.info(f"Updated sector column for {cursor.rowcount} rows")
            
            self.conn.commit()
            
            # Report unmapped sectors
            if unmapped_sectors:
                logger.warning(f"Found {len(unmapped_sectors)} unmapped sectors:")
                for sector in unmapped_sectors:
                    logger.warning(f"  - {sector}")
                logger.warning("These sectors are using Screener.in name as custom sector")
            
            logger.info(f"Migration complete: {mapped_count} sectors mapped, {len(unmapped_sectors)} unmapped")
            return True
            
        except Exception as e:
            logger.error(f"Failed to migrate data: {e}")
            self.conn.rollback()
            return False
    
    def verify_migration(self):
        """Verify migration integrity"""
        try:
            cursor = self.conn.cursor()
            
            # Check total rows
            cursor.execute("SELECT COUNT(*) FROM quarterly_data")
            total_rows = cursor.fetchone()[0]
            logger.info(f"Total rows in quarterly_data: {total_rows}")
            
            # Check rows with screener_sector
            cursor.execute("""
                SELECT COUNT(*) FROM quarterly_data 
                WHERE screener_sector IS NOT NULL
            """)
            screener_sector_rows = cursor.fetchone()[0]
            logger.info(f"Rows with screener_sector: {screener_sector_rows}")
            
            # Check rows with custom_sector
            cursor.execute("""
                SELECT COUNT(*) FROM quarterly_data 
                WHERE custom_sector IS NOT NULL
            """)
            custom_sector_rows = cursor.fetchone()[0]
            logger.info(f"Rows with custom_sector: {custom_sector_rows}")
            
            # Check distinct custom sectors
            cursor.execute("""
                SELECT DISTINCT custom_sector 
                FROM quarterly_data 
                WHERE custom_sector IS NOT NULL
                ORDER BY custom_sector
            """)
            custom_sectors = [row[0] for row in cursor.fetchall()]
            logger.info(f"Distinct custom sectors ({len(custom_sectors)}):")
            for sector in custom_sectors:
                cursor.execute("""
                    SELECT COUNT(DISTINCT ticker) 
                    FROM quarterly_data 
                    WHERE custom_sector = ?
                """, (sector,))
                company_count = cursor.fetchone()[0]
                logger.info(f"  - {sector}: {company_count} companies")
            
            # Verify integrity
            if total_rows > 0:
                coverage = (custom_sector_rows / total_rows) * 100
                logger.info(f"Migration coverage: {coverage:.1f}%")
                
                if coverage >= 100:
                    logger.info("✓ Migration verified successfully")
                    return True
                else:
                    logger.warning(f"⚠ Migration incomplete: {coverage:.1f}% coverage")
                    return False
            else:
                logger.warning("⚠ No data in quarterly_data table")
                return True  # Empty table is OK
            
        except Exception as e:
            logger.error(f"Failed to verify migration: {e}")
            return False
    
    def create_indexes(self):
        """Create indexes on new columns for better query performance"""
        try:
            cursor = self.conn.cursor()
            
            # Index on custom_sector
            try:
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_custom_sector 
                    ON quarterly_data(custom_sector)
                """)
                logger.info("Created index on custom_sector")
            except Exception as e:
                logger.warning(f"Failed to create custom_sector index: {e}")
            
            # Index on screener_sector
            try:
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_screener_sector 
                    ON quarterly_data(screener_sector)
                """)
                logger.info("Created index on screener_sector")
            except Exception as e:
                logger.warning(f"Failed to create screener_sector index: {e}")
            
            self.conn.commit()
            return True
            
        except Exception as e:
            logger.error(f"Failed to create indexes: {e}")
            return False
    
    def run_migration(self):
        """Run full migration process"""
        logger.info("="*60)
        logger.info("Starting Custom Sector Migration")
        logger.info("="*60)
        
        # Step 1: Connect to database
        if not self.connect():
            logger.error("Failed to connect to database")
            return False
        
        # Step 2: Backup database
        if not self.backup_database():
            logger.error("Failed to backup database")
            return False
        
        # Step 3: Add new columns
        if not self.add_new_columns():
            logger.error("Failed to add new columns")
            return False
        
        # Step 4: Migrate existing data
        if not self.migrate_existing_data():
            logger.error("Failed to migrate data")
            return False
        
        # Step 5: Create indexes
        if not self.create_indexes():
            logger.warning("Failed to create indexes (non-critical)")
        
        # Step 6: Verify migration
        if not self.verify_migration():
            logger.error("Migration verification failed")
            return False
        
        logger.info("="*60)
        logger.info("Migration completed successfully!")
        logger.info(f"Backup saved to: {self.backup_path}")
        logger.info("="*60)
        
        return True
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")


def main():
    """Main migration entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Migrate to custom sector names")
    parser.add_argument(
        "--db",
        default="screener_data.db",
        help="Path to database file (default: screener_data.db)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run verification only without making changes"
    )
    
    args = parser.parse_args()
    
    migrator = SectorMigration(args.db)
    
    try:
        if args.dry_run:
            logger.info("Running in DRY RUN mode - no changes will be made")
            migrator.connect()
            migrator.verify_migration()
        else:
            success = migrator.run_migration()
            if not success:
                logger.error("Migration failed")
                return 1
        
        return 0
        
    except Exception as e:
        logger.error(f"Migration error: {e}")
        import traceback
        traceback.print_exc()
        return 1
        
    finally:
        migrator.close()


if __name__ == "__main__":
    import sys
    sys.exit(main())

