#!/usr/bin/env python
"""
Migration Script: Move Sector Mappings from JSON to Database

This script migrates existing sector mappings from sector_mapping.json
to the database sector_mappings table.

Run this once to migrate existing data.
"""

import json
import os
import sys
import logging
import shutil

# Add python_backend to path
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(script_dir, 'python_backend'))

from database_handler import ScreenerDatabase

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def migrate_sector_mappings():
    """Migrate sector mappings from JSON file to database"""
    
    config_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config')
    json_file = os.path.join(config_dir, 'sector_mapping.json')
    
    logger.info("=" * 60)
    logger.info("Sector Mappings Migration: JSON to Database")
    logger.info("=" * 60)
    
    # Check if JSON file exists
    if not os.path.exists(json_file):
        logger.warning("JSON file not found: {}".format(json_file))
        logger.info("Nothing to migrate. Database will be used going forward.")
        return 0
    
    # Load JSON mappings
    try:
        with open(json_file, 'r') as f:
            mappings = json.load(f)
        logger.info("Loaded {} mappings from JSON file".format(len(mappings)))
    except Exception as e:
        logger.error("Error loading JSON file: {}".format(e))
        return 0
    
    if not mappings:
        logger.info("No mappings found in JSON file")
        return 0
    
    # Connect to database
    try:
        db = ScreenerDatabase()
        logger.info("Connected to database")
    except Exception as e:
        logger.error("Error connecting to database: {}".format(e))
        return 0
    
    # Check existing mappings in database
    existing_mappings = db.get_all_sector_mappings()
    logger.info("Found {} existing mappings in database".format(len(existing_mappings)))
    
    # Import mappings
    try:
        count = db.import_sector_mappings_from_dict(mappings)
        logger.info("Successfully migrated {} sector mappings to database".format(count))
        
        # Create backup of JSON file
        backup_file = json_file + '.backup'
        shutil.copy2(json_file, backup_file)
        logger.info("Created backup of JSON file: {}".format(backup_file))
        
        logger.info("=" * 60)
        logger.info("Migration Complete!")
        logger.info("=" * 60)
        logger.info("Summary:")
        logger.info("  - Mappings migrated: {}".format(count))
        logger.info("  - JSON backup: {}".format(backup_file))
        logger.info("  - Database table: sector_mappings")
        logger.info("")
        logger.info("All sector mappings are now in the database.")
        logger.info("The JSON file has been backed up and is no longer used.")
        
        return count
        
    except Exception as e:
        logger.error("Error during migration: {}".format(e))
        return 0


if __name__ == "__main__":
    print("\nSector Mappings Migration Script")
    print("=" * 60)
    print("This will migrate sector mappings from JSON to database.")
    print("=" * 60)
    
    # Run migration
    migrated_count = migrate_sector_mappings()
    
    if migrated_count > 0:
        print("\nSuccessfully migrated {} sector mappings!".format(migrated_count))
        print("The system now uses the database for sector mappings.")
    else:
        print("\nNo mappings were migrated.")
        print("This is normal if:")
        print("  - No JSON file exists (fresh install)")
        print("  - Mappings already in database")
        print("  - JSON file is empty")
    
    print("\nMigration complete!\n")

