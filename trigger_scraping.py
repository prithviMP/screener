#!/usr/bin/env python3
"""
Trigger Scraping Script
This script is called by VBA when new tickers are added in Excel
"""

import sys
import os
import argparse
import logging
from pathlib import Path

# Add python_backend to path
sys.path.append(str(Path(__file__).parent / 'python_backend'))

from screener_scraper import ScreenerScraper
from enhanced_excel_integration import EnhancedExcelIntegration

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/trigger_scraping.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def scrape_new_tickers(tickers):
    """Scrape data for new tickers only"""
    
    logger.info(f"Triggered scraping for tickers: {tickers}")
    
    # Initialize components
    scraper = ScreenerScraper()
    excel = EnhancedExcelIntegration()
    
    try:
        # Load Excel workbook
        if not excel.load_workbook():
            logger.error("Failed to load Excel workbook")
            return False
        
        # Scrape data for new tickers only
        scraped_data = scraper.scrape_multiple_companies(tickers)
        
        if scraped_data and len(scraped_data) > 0:
            logger.info(f"Successfully scraped {len(scraped_data)} tickers")
            
            # Update Excel workbook
            excel.write_scraped_data(scraped_data)
            excel.update_sector_sheets(scraped_data)
            excel.update_dashboard(scraped_data)
            excel.save_workbook()
            
            logger.info("Excel workbook updated successfully")
            return True
        else:
            logger.warning("No data scraped for new tickers")
            return False
            
    except Exception as e:
        logger.error(f"Error in scrape_new_tickers: {e}")
        return False

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Scrape new tickers from Screener.in')
    parser.add_argument('tickers', nargs='*', help='List of tickers to scrape')
    
    args = parser.parse_args()
    
    if not args.tickers:
        logger.error("No tickers provided")
        return 1
    
    logger.info(f"Starting scraping for: {', '.join(args.tickers)}")
    
    # Create logs directory
    Path('logs').mkdir(exist_ok=True)
    
    # Scrape the new tickers
    success = scrape_new_tickers(args.tickers)
    
    if success:
        logger.info("Scraping completed successfully")
        return 0
    else:
        logger.error("Scraping failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
