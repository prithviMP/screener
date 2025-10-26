#!/usr/bin/env python3
"""
Excel Change Detection & Auto-Scraping
This module detects changes in Excel and triggers the Python backend
"""

import xlwings as xw
import time
import subprocess
import json
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/xlwings_trigger.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ExcelTrigger:
    """Detects changes in Excel and triggers Python backend"""
    
    def __init__(self, excel_file_path):
        self.excel_file_path = excel_file_path
        self.workbook = None
        self.config_sheet = None
        self.last_tickers = set()
        self.running = False
        
    def connect_to_excel(self):
        """Connect to the Excel workbook"""
        try:
            # Open the workbook
            self.workbook = xw.Book(self.excel_file_path)
            self.config_sheet = self.workbook.sheets['Config_Tickers']
            logger.info(f"Connected to Excel workbook: {self.excel_file_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Excel: {e}")
            return False
    
    def get_current_tickers(self):
        """Get the current list of tickers from Config_Tickers sheet"""
        try:
            # Read all rows from Config_Tickers sheet
            data = self.config_sheet.used_range.value
            
            if data is None or len(data) < 2:
                return set()
            
            # Skip header row, get tickers from column B
            tickers = set()
            for row in data[1:]:  # Skip header
                if row and len(row) > 1 and row[1]:  # Check if ticker exists
                    ticker = str(row[1]).strip()
                    if ticker and ticker.upper() != 'TICKER':
                        tickers.add(ticker.upper())
            
            return tickers
        except Exception as e:
            logger.error(f"Error reading tickers: {e}")
            return set()
    
    def detect_new_tickers(self):
        """Detect if new tickers have been added"""
        current_tickers = self.get_current_tickers()
        
        # Check for new tickers
        new_tickers = current_tickers - self.last_tickers
        
        if new_tickers:
            logger.info(f"New tickers detected: {new_tickers}")
            self.last_tickers = current_tickers
            return new_tickers
        else:
            # Check for removed tickers
            removed_tickers = self.last_tickers - current_tickers
            if removed_tickers:
                logger.info(f"Tickers removed: {removed_tickers}")
                self.last_tickers = current_tickers
            
            return set()
    
    def trigger_scraping(self, tickers):
        """Trigger Python scraping for new tickers"""
        try:
            logger.info(f"Triggering scraping for {len(tickers)} new tickers: {tickers}")
            
            # Call the Python scraper with specific tickers
            scraper_script = Path(__file__).parent.parent / 'enhanced_auto_update.py'
            
            # Run the scraper in a subprocess
            result = subprocess.run(
                ['python3', str(scraper_script)],
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            if result.returncode == 0:
                logger.info("Scraping completed successfully")
                return True
            else:
                logger.error(f"Scraping failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("Scraping timeout after 5 minutes")
            return False
        except Exception as e:
            logger.error(f"Error triggering scraping: {e}")
            return False
    
    def update_excel(self):
        """Update Excel with new data after scraping"""
        try:
            # Refresh the workbook to show new data
            if self.workbook:
                # Notify Excel that data has been updated
                self.config_sheet.range('Z1').value = f'Last Sync: {time.strftime("%Y-%m-%d %H:%M:%S")}'
                logger.info("Excel workbook updated with new data")
                return True
        except Exception as e:
            logger.error(f"Error updating Excel: {e}")
            return False
    
    def monitor_changes(self, check_interval=5):
        """Monitor Excel for changes continuously"""
        self.running = True
        logger.info(f"Starting Excel change monitoring (check every {check_interval} seconds)")
        
        # Initialize ticker list
        self.last_tickers = self.get_current_tickers()
        logger.info(f"Initial tickers: {self.last_tickers}")
        
        try:
            while self.running:
                # Check for new tickers
                new_tickers = self.detect_new_tickers()
                
                if new_tickers:
                    # New tickers detected - trigger scraping
                    logger.info(f"Triggering scraping for new tickers: {new_tickers}")
                    
                    # Trigger the scraping
                    success = self.trigger_scraping(new_tickers)
                    
                    if success:
                        # Update Excel with new data
                        self.update_excel()
                        
                        # Show notification
                        self.show_notification(f"Data updated for {len(new_tickers)} new tickers")
                    else:
                        self.show_notification(f"Failed to update data for {len(new_tickers)} tickers", error=True)
                
                # Wait before next check
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            logger.info("Monitoring stopped by user")
            self.running = False
        except Exception as e:
            logger.error(f"Error in monitoring loop: {e}")
            self.running = False
        finally:
            self.cleanup()
    
    def show_notification(self, message, error=False):
        """Show a notification to the user"""
        try:
            # Try to show a message box
            if error:
                self.config_sheet.range('AA1').value = f'ERROR: {message}'
                self.config_sheet.range('AA1').color = (255, 0, 0)  # Red
            else:
                self.config_sheet.range('AA1').value = f'SUCCESS: {message}'
                self.config_sheet.range('AA1').color = (0, 255, 0)  # Green
            
            logger.info(f"Notification: {message}")
        except Exception as e:
            logger.error(f"Error showing notification: {e}")
    
    def cleanup(self):
        """Clean up resources"""
        try:
            if self.workbook:
                self.workbook.save()
                # Don't close - let user close manually
            logger.info("Cleanup completed")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")


def main():
    """Main function to start the Excel trigger"""
    import sys
    
    # Get Excel file path
    excel_file_path = Path('excel_frontend/QuarterlyDataAutomation.xlsm')
    
    if not excel_file_path.exists():
        print(f"Excel file not found: {excel_file_path}")
        sys.exit(1)
    
    # Create logs directory
    Path('logs').mkdir(exist_ok=True)
    
    # Create trigger instance
    trigger = ExcelTrigger(str(excel_file_path.resolve()))
    
    print("🔍 Excel Change Detection & Auto-Scraping")
    print("=" * 50)
    print(f"Monitoring: {excel_file_path}")
    print("Press Ctrl+C to stop")
    print("=" * 50)
    
    # Connect to Excel
    if not trigger.connect_to_excel():
        print("❌ Failed to connect to Excel")
        sys.exit(1)
    
    try:
        # Start monitoring
        trigger.monitor_changes(check_interval=5)  # Check every 5 seconds
    except KeyboardInterrupt:
        print("\n🛑 Monitoring stopped")
    finally:
        trigger.cleanup()


if __name__ == "__main__":
    main()
