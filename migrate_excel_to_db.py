#!/usr/bin/env python3
"""
Migration Script: Excel Facts_Queries to Database
Migrates existing data from Excel Facts_Queries sheet to SQLite database
"""

import sys
from pathlib import Path
import logging
import xlwings as xw
from database_handler import ScreenerDatabase

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/migration.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def migrate_facts_queries_to_database(workbook_path: str, db_path: str = "screener_data.db"):
    """
    Migrate data from Excel Facts_Queries sheet to database
    
    Args:
        workbook_path: Path to Excel workbook
        db_path: Path to SQLite database file
    """
    try:
        logger.info(f"Starting migration from {workbook_path} to {db_path}")
        
        # Open Excel workbook
        try:
            app = xw.apps.active
            if app is None:
                app = xw.App(visible=False, add_book=False)
        except Exception:
            app = xw.App(visible=False, add_book=False)
        
        workbook_path_obj = Path(workbook_path)
        wb = None
        
        # Try to find open workbook
        try:
            for book in app.books:
                if Path(book.fullname).resolve() == workbook_path_obj.resolve():
                    wb = book
                    break
        except Exception:
            pass
        
        # Open workbook if not found
        if not wb:
            wb = app.books.open(str(workbook_path_obj.resolve()), update_links=False, read_only=True)
        
        logger.info(f"Opened workbook: {wb.name}")
        
        # Get Facts_Queries sheet
        try:
            ws = wb.sheets['Facts_Queries']
        except Exception as e:
            logger.error(f"Facts_Queries sheet not found: {e}")
            return False
        
        # Read data from sheet
        # Assuming columns: A=Ticker, B=Company, C=Sector, D=Quarter, E=Metric, F=Value, G=Timestamp
        last_row = ws.range('A' + str(ws.cells.last_cell.row)).end('up').row
        
        logger.info(f"Found {last_row - 1} rows of data (excluding header)")
        
        if last_row <= 1:
            logger.warning("No data found in Facts_Queries sheet")
            return False
        
        # Initialize database
        db = ScreenerDatabase(db_path)
        
        # Read data row by row
        migrated_count = 0
        skipped_count = 0
        
        for row in range(2, last_row + 1):  # Start from row 2 (skip header)
            try:
                ticker = ws.range(f'A{row}').value
                company_name = ws.range(f'B{row}').value
                sector = ws.range(f'C{row}').value
                quarter_full = ws.range(f'D{row}').value  # May be "Sep-22 Sales" or "Sep-22"
                metric_name = ws.range(f'E{row}').value
                metric_value = ws.range(f'F{row}').value
                scrape_timestamp = ws.range(f'G{row}').value
                
                # Skip empty rows
                if not ticker or not quarter_full:
                    skipped_count += 1
                    continue
                
                # Extract quarter from combined format if needed
                # quarter_full might be "Sep-22 Sales" or just "Sep-22"
                quarter = str(quarter_full).strip()
                if ' ' in quarter:
                    # Split "Sep-22 Sales" -> quarter = "Sep-22"
                    parts = quarter.split(' ', 1)
                    quarter = parts[0]
                    # If metric_name is empty, extract from quarter_full
                    if not metric_name and len(parts) > 1:
                        metric_name = parts[1]
                
                # Handle missing metric_name
                if not metric_name:
                    # Try to extract from quarter_full if format is "Quarter Metric"
                    if ' ' in str(quarter_full):
                        parts = str(quarter_full).split(' ', 1)
                        quarter = parts[0]
                        metric_name = parts[1] if len(parts) > 1 else "Sales"
                    else:
                        metric_name = "Sales"  # Default
                
                # Normalize metric_value
                if metric_value is None:
                    metric_value = 0.0
                else:
                    try:
                        metric_value = float(metric_value)
                    except (ValueError, TypeError):
                        metric_value = 0.0
                
                # Insert into database
                cursor = db.conn.cursor()
                try:
                    cursor.execute("""
                        INSERT OR IGNORE INTO quarterly_data 
                        (ticker, company_name, sector, quarter, metric_name, metric_value, scrape_timestamp)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        str(ticker).upper(),
                        str(company_name) if company_name else None,
                        str(sector) if sector else None,
                        str(quarter),
                        str(metric_name),
                        metric_value,
                        str(scrape_timestamp) if scrape_timestamp else None
                    ))
                    
                    if cursor.rowcount > 0:
                        migrated_count += 1
                    else:
                        skipped_count += 1  # Duplicate entry
                except Exception as e:
                    logger.warning(f"Error inserting row {row}: {e}")
                    skipped_count += 1
                
            except Exception as e:
                logger.warning(f"Error processing row {row}: {e}")
                skipped_count += 1
                continue
        
        db.conn.commit()
        db.create_views()
        db.close()
        
        logger.info(f"Migration completed:")
        logger.info(f"  - Migrated: {migrated_count} rows")
        logger.info(f"  - Skipped: {skipped_count} rows (duplicates or errors)")
        logger.info(f"  - Total processed: {migrated_count + skipped_count} rows")
        
        # Close workbook
        try:
            wb.close()
        except Exception:
            pass
        
        return True
        
    except Exception as e:
        logger.error(f"Migration failed: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        workbook_path = "excel_frontend/MYBINIYOGEXCEL.xlsm"
        print(f"Usage: python migrate_excel_to_db.py [workbook_path] [db_path]")
        print(f"Using default workbook: {workbook_path}")
    else:
        workbook_path = sys.argv[1]
    
    db_path = sys.argv[2] if len(sys.argv) > 2 else "screener_data.db"
    
    success = migrate_facts_queries_to_database(workbook_path, db_path)
    
    if success:
        print("\n✅ Migration completed successfully!")
        print(f"Database: {db_path}")
        print("You can now connect Excel sheets to this database using Power Query.")
    else:
        print("\n❌ Migration failed. Check logs/migration.log for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()

