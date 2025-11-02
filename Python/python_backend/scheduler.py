#!/usr/bin/env python3
"""
Scheduler for automated Screener.in data scraping
Runs daily at 06:00 IST to update quarterly financial data
"""

import schedule
import time
import logging
import os
import sys
from datetime import datetime
from screener_scraper import ScreenerScraper
from config import DEFAULT_TICKERS, create_directories

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/scheduler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ScrapingScheduler:
    """Handles scheduled scraping tasks"""
    
    def __init__(self):
        self.scraper = ScreenerScraper()
        create_directories()
        
    def daily_scrape(self):
        """Perform daily scraping task"""
        logger.info("Starting daily scraping task...")
        
        try:
            # Load tickers (can be from file or config)
            tickers = self.load_tickers()
            
            # Scrape data
            results = self.scraper.scrape_multiple_companies(tickers)
            
            if results:
                # Save to CSV
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                csv_file = f"data/quarterly_data_{timestamp}.csv"
                self.scraper.save_to_csv(results, csv_file)
                
                # Create backup
                self.create_backup(csv_file)
                
                # Update latest data file
                self.update_latest_data(csv_file)
                
                logger.info(f"Daily scraping completed. {len(results)} companies processed.")
                
                # Send notification (if configured)
                self.send_notification(f"Daily scraping completed. {len(results)} companies processed.")
                
            else:
                logger.error("No data scraped in daily task")
                self.send_notification("Daily scraping failed - no data scraped", is_error=True)
                
        except Exception as e:
            logger.error(f"Error in daily scraping task: {e}")
            self.send_notification(f"Daily scraping failed: {str(e)}", is_error=True)
    
    def load_tickers(self):
        """Load tickers from file or use defaults"""
        ticker_file = "tickers.txt"
        if os.path.exists(ticker_file):
            try:
                with open(ticker_file, 'r') as f:
                    tickers = [line.strip().upper() for line in f if line.strip()]
                logger.info(f"Loaded {len(tickers)} tickers from {ticker_file}")
                return tickers
            except Exception as e:
                logger.warning(f"Error loading tickers from file: {e}")
        
        logger.info(f"Using default tickers: {len(DEFAULT_TICKERS)} companies")
        return DEFAULT_TICKERS
    
    def create_backup(self, csv_file):
        """Create backup of the data file"""
        try:
            import shutil
            backup_dir = "backup"
            os.makedirs(backup_dir, exist_ok=True)
            
            backup_file = os.path.join(backup_dir, os.path.basename(csv_file))
            shutil.copy2(csv_file, backup_file)
            
            logger.info(f"Backup created: {backup_file}")
        except Exception as e:
            logger.warning(f"Error creating backup: {e}")
    
    def update_latest_data(self, csv_file):
        """Update the latest data file for Excel consumption"""
        try:
            latest_file = "data/latest_quarterly_data.csv"
            import shutil
            shutil.copy2(csv_file, latest_file)
            logger.info(f"Latest data updated: {latest_file}")
        except Exception as e:
            logger.warning(f"Error updating latest data: {e}")
    
    def send_notification(self, message, is_error=False):
        """Send notification email (if configured)"""
        try:
            from config import EMAIL_CONFIG
            if not EMAIL_CONFIG['enabled']:
                return
            
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            msg = MIMEMultipart()
            msg['From'] = EMAIL_CONFIG['username']
            msg['To'] = EMAIL_CONFIG['to_address']
            msg['Subject'] = f"{'ERROR: ' if is_error else ''}Screener Scraper Update"
            
            msg.attach(MIMEText(message, 'plain'))
            
            server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
            server.starttls()
            server.login(EMAIL_CONFIG['username'], EMAIL_CONFIG['password'])
            server.send_message(msg)
            server.quit()
            
            logger.info("Notification email sent")
            
        except Exception as e:
            logger.warning(f"Error sending notification: {e}")
    
    def cleanup_old_backups(self, retention_days=30):
        """Clean up old backup files"""
        try:
            import glob
            from datetime import datetime, timedelta
            
            backup_dir = "backup"
            if not os.path.exists(backup_dir):
                return
            
            cutoff_date = datetime.now() - timedelta(days=retention_days)
            
            for file_path in glob.glob(os.path.join(backup_dir, "quarterly_data_*.csv")):
                file_time = datetime.fromtimestamp(os.path.getctime(file_path))
                if file_time < cutoff_date:
                    os.remove(file_path)
                    logger.info(f"Removed old backup: {file_path}")
                    
        except Exception as e:
            logger.warning(f"Error cleaning up old backups: {e}")
    
    def run_scheduler(self):
        """Run the scheduler"""
        logger.info("Starting Screener.in scraper scheduler...")
        
        # Schedule daily scraping at 06:00 IST
        schedule.every().day.at("06:00").do(self.daily_scrape)
        
        # Schedule weekly cleanup on Sundays at 07:00
        schedule.every().sunday.at("07:00").do(self.cleanup_old_backups)
        
        # Run initial scrape if it's the first time
        if not os.path.exists("data/latest_quarterly_data.csv"):
            logger.info("No existing data found. Running initial scrape...")
            self.daily_scrape()
        
        logger.info("Scheduler started. Daily scraping at 06:00 IST")
        logger.info("Press Ctrl+C to stop...")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            logger.info("Scheduler stopped by user")
        except Exception as e:
            logger.error(f"Scheduler error: {e}")

def main():
    """Main function"""
    scheduler = ScrapingScheduler()
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "run":
            # Run once immediately
            scheduler.daily_scrape()
        elif command == "schedule":
            # Run scheduler
            scheduler.run_scheduler()
        elif command == "test":
            # Test with a few tickers
            test_tickers = ['RELIANCE', 'TCS', 'HDFCBANK']
            results = scheduler.scraper.scrape_multiple_companies(test_tickers)
            if results:
                scheduler.scraper.save_to_csv(results, "data/test_data.csv")
                print(f"Test completed. {len(results)} companies scraped.")
        else:
            print("Usage: python scheduler.py [run|schedule|test]")
    else:
        # Default: run scheduler
        scheduler.run_scheduler()

if __name__ == "__main__":
    main()
