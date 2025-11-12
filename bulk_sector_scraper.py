#!/usr/bin/env python3
"""
Bulk Sector Scraper - Parse markdown file and scrape all companies
Reads Sector-wise_Companies.md and pulls data from screener.in for all companies
"""

import re
import sys
import time
from pathlib import Path
from typing import Dict, List, Tuple
import logging
from datetime import datetime

# Add paths
sys.path.insert(0, str(Path(__file__).parent))

from database_handler import ScreenerDatabase
from enhanced_screener_scraper import EnhancedScreenerScraper
from settings_manager import SettingsManager

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'logs/bulk_scraper_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class MarkdownSectorParser:
    """Parse sector and company information from markdown file"""
    
    def __init__(self, md_file_path: str):
        self.md_file_path = Path(md_file_path)
        self.sectors_data = {}
    
    def parse_markdown(self) -> Dict[str, List[str]]:
        """
        Parse markdown file to extract sectors and companies
        
        Returns:
            Dict mapping sector names to list of company names
        """
        logger.info(f"Parsing markdown file: {self.md_file_path}")
        
        if not self.md_file_path.exists():
            logger.error(f"Markdown file not found: {self.md_file_path}")
            return {}
        
        with open(self.md_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Split into sectors using ## headers (but not ### or #)
        sector_pattern = r'^## ([^\n]+)\n\n\*\*Total Companies:\*\* (\d+)\n\n((?:^\d+\. [^\n]+\n)*)'
        matches = re.finditer(sector_pattern, content, re.MULTILINE)
        
        for match in matches:
            sector_name = match.group(1).strip()
            total_companies = int(match.group(2))
            companies_text = match.group(3).strip()
            
            # Skip summary section and table of contents
            if sector_name.lower() in ['summary', 'table of contents']:
                continue
            
            # Extract company names from numbered list
            companies = []
            for line in companies_text.split('\n'):
                line = line.strip()
                if line:
                    # Match pattern: "1. Company Name" or "1. Company Name Ltd"
                    company_match = re.match(r'^\d+\.\s+(.+)$', line)
                    if company_match:
                        company_name = company_match.group(1).strip()
                        # Skip "Oswal Pumps Ltd" and other placeholders
                        if company_name and not company_name.lower().startswith('oswal pumps'):
                            companies.append(company_name)
            
            if companies:
                self.sectors_data[sector_name] = companies
                logger.info(f"Parsed sector '{sector_name}': {len(companies)} companies")
        
        logger.info(f"Total sectors parsed: {len(self.sectors_data)}")
        logger.info(f"Total companies found: {sum(len(companies) for companies in self.sectors_data.values())}")
        
        return self.sectors_data
    
    def get_sector_statistics(self) -> Dict:
        """Get statistics about parsed data"""
        total_companies = sum(len(companies) for companies in self.sectors_data.values())
        return {
            'total_sectors': len(self.sectors_data),
            'total_companies': total_companies,
            'avg_companies_per_sector': total_companies / len(self.sectors_data) if self.sectors_data else 0,
            'largest_sector': max(self.sectors_data.items(), key=lambda x: len(x[1])) if self.sectors_data else None,
            'smallest_sector': min(self.sectors_data.items(), key=lambda x: len(x[1])) if self.sectors_data else None
        }


class CompanyTickerMapper:
    """Map company names to ticker symbols"""
    
    def __init__(self, mappings_file: str = "company_ticker_mappings.json"):
        # Load mappings from JSON file
        self.mappings_file = Path(mappings_file)
        self.known_mappings = self._load_known_mappings()
    
    def _load_known_mappings(self) -> Dict[str, str]:
        """Load known company name to ticker mappings from JSON file"""
        import json
        
        # Start with basic mappings
        mappings = {}
        
        # Try to load from JSON file
        if self.mappings_file.exists():
            try:
                with open(self.mappings_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    mappings = data.get('mappings', {})
                logger.info(f"Loaded {len(mappings)} ticker mappings from {self.mappings_file}")
            except Exception as e:
                logger.warning(f"Could not load ticker mappings from {self.mappings_file}: {e}")
        else:
            logger.warning(f"Ticker mappings file not found: {self.mappings_file}")
            # Provide some default mappings
            mappings = {
                'Tata Consultancy Services': 'TCS',
                'Infosys': 'INFY',
                'Wipro': 'WIPRO',
                'HCL Technologies': 'HCLTECH',
                'HDFC Bank': 'HDFCBANK',
                'ICICI Bank Ltd': 'ICICIBANK',
                'State Bank of India (SBI)': 'SBIN',
                'Reliance Industries': 'RELIANCE',
            }
        
        return mappings
    
    def get_ticker(self, company_name: str) -> str:
        """
        Convert company name to ticker symbol
        
        Args:
            company_name: Full company name
            
        Returns:
            Ticker symbol or cleaned company name as fallback
        """
        # Check direct mapping
        if company_name in self.known_mappings:
            return self.known_mappings[company_name]
        
        # Try variations (remove common suffixes)
        clean_name = company_name
        for suffix in [' Ltd', ' Limited', ' Corporation', ' Corp', ' India', ' Pvt']:
            clean_name = clean_name.replace(suffix, '').strip()
        
        if clean_name in self.known_mappings:
            return self.known_mappings[clean_name]
        
        # Fallback: create ticker from company name
        # Remove special characters and spaces, uppercase
        ticker = re.sub(r'[^A-Za-z0-9]', '', company_name).upper()
        
        # If too long, use abbreviation
        if len(ticker) > 12:
            # Use first letter of each word
            words = company_name.split()
            ticker = ''.join(word[0] for word in words if word).upper()
        
        return ticker


class BulkSectorScraper:
    """Main class for bulk scraping all companies from markdown file"""
    
    def __init__(self, md_file_path: str, db_path: str = "screener_data.db"):
        self.parser = MarkdownSectorParser(md_file_path)
        self.ticker_mapper = CompanyTickerMapper()
        self.scraper = EnhancedScreenerScraper(delay_range=(3, 6))
        self.db = ScreenerDatabase(db_path)
        self.settings = SettingsManager()
        
        self.stats = {
            'total_sectors': 0,
            'total_companies': 0,
            'successfully_scraped': 0,
            'failed_scrapes': 0,
            'skipped': 0,
            'start_time': None,
            'end_time': None
        }
        
        self.failed_companies = []
    
    def run(self, specific_sectors: List[str] = None, 
            skip_existing: bool = True,
            max_companies: int = None):
        """
        Run the bulk scraping operation
        
        Args:
            specific_sectors: List of specific sectors to scrape (None = all)
            skip_existing: Skip companies already in database
            max_companies: Maximum number of companies to scrape (for testing)
        """
        self.stats['start_time'] = datetime.now()
        
        logger.info("=" * 80)
        logger.info("BULK SECTOR SCRAPER - Starting")
        logger.info("=" * 80)
        
        # Parse markdown file
        sectors_data = self.parser.parse_markdown()
        
        if not sectors_data:
            logger.error("No data parsed from markdown file")
            return
        
        # Display statistics
        stats = self.parser.get_sector_statistics()
        logger.info(f"\nParsed Statistics:")
        logger.info(f"  Total Sectors: {stats['total_sectors']}")
        logger.info(f"  Total Companies: {stats['total_companies']}")
        logger.info(f"  Avg Companies/Sector: {stats['avg_companies_per_sector']:.1f}")
        if stats['largest_sector']:
            logger.info(f"  Largest Sector: {stats['largest_sector'][0]} ({len(stats['largest_sector'][1])} companies)")
        
        self.stats['total_sectors'] = stats['total_sectors']
        self.stats['total_companies'] = stats['total_companies']
        
        # Filter sectors if specified
        if specific_sectors:
            sectors_data = {k: v for k, v in sectors_data.items() if k in specific_sectors}
            logger.info(f"\nFiltered to {len(sectors_data)} specific sectors")
        
        # Process each sector
        company_count = 0
        for sector_name, companies in sectors_data.items():
            logger.info(f"\n{'=' * 80}")
            logger.info(f"Processing Sector: {sector_name}")
            logger.info(f"Companies in sector: {len(companies)}")
            logger.info(f"{'=' * 80}")
            
            for idx, company_name in enumerate(companies, 1):
                # Check max companies limit
                if max_companies and company_count >= max_companies:
                    logger.info(f"\nReached maximum company limit ({max_companies})")
                    break
                
                logger.info(f"\n[{company_count + 1}/{self.stats['total_companies']}] "
                          f"Processing: {company_name} ({idx}/{len(companies)} in {sector_name})")
                
                # Get ticker symbol
                ticker = self.ticker_mapper.get_ticker(company_name)
                logger.info(f"  Ticker: {ticker}")
                
                # Check if already exists in database
                if skip_existing and self._company_exists_in_db(ticker):
                    logger.info(f"  ⏭️  Skipping - already in database")
                    self.stats['skipped'] += 1
                    company_count += 1
                    continue
                
                # Scrape company data
                success = self._scrape_and_store_company(
                    ticker=ticker,
                    company_name=company_name,
                    sector=sector_name
                )
                
                if success:
                    self.stats['successfully_scraped'] += 1
                    logger.info(f"  ✅ Successfully scraped and stored")
                else:
                    self.stats['failed_scrapes'] += 1
                    self.failed_companies.append({
                        'company_name': company_name,
                        'ticker': ticker,
                        'sector': sector_name
                    })
                    logger.error(f"  ❌ Failed to scrape")
                
                company_count += 1
                
                # Progress update every 10 companies
                if company_count % 10 == 0:
                    self._print_progress()
            
            # Check max companies limit
            if max_companies and company_count >= max_companies:
                break
        
        self.stats['end_time'] = datetime.now()
        self._print_final_summary()
    
    def _company_exists_in_db(self, ticker: str) -> bool:
        """Check if company already has data in database"""
        try:
            data = self.db.get_company_data(ticker)
            return len(data) > 0
        except Exception as e:
            logger.debug(f"Error checking company existence: {e}")
            return False
    
    def _scrape_and_store_company(self, ticker: str, company_name: str, sector: str) -> bool:
        """
        Scrape data for a single company and store in database
        
        Args:
            ticker: Stock ticker symbol
            company_name: Full company name
            sector: Sector name
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Scrape the company data
            scraped_data = self.scraper.get_company_data(ticker, sector_override=sector)
            
            if not scraped_data:
                logger.warning(f"  No data returned from scraper for {ticker}")
                return False
            
            # Update company name if scraped
            if scraped_data.company_name:
                logger.info(f"  Company Name: {scraped_data.company_name}")
            
            # Store in database
            rows_inserted = self.db.insert_quarterly_data([scraped_data])
            
            if rows_inserted > 0:
                logger.info(f"  Inserted {rows_inserted} rows into database")
                
                # Save sector mapping
                self.settings.add_sector_mapping(sector, sector)
                
                return True
            else:
                logger.warning(f"  No rows inserted for {ticker}")
                return False
        
        except Exception as e:
            logger.error(f"  Error scraping {ticker}: {e}", exc_info=True)
            return False
    
    def _print_progress(self):
        """Print current progress statistics"""
        total = self.stats['successfully_scraped'] + self.stats['failed_scrapes'] + self.stats['skipped']
        logger.info(f"\n{'=' * 60}")
        logger.info(f"Progress Update:")
        logger.info(f"  Processed: {total} / {self.stats['total_companies']}")
        logger.info(f"  ✅ Successful: {self.stats['successfully_scraped']}")
        logger.info(f"  ❌ Failed: {self.stats['failed_scrapes']}")
        logger.info(f"  ⏭️  Skipped: {self.stats['skipped']}")
        logger.info(f"{'=' * 60}\n")
    
    def _print_final_summary(self):
        """Print final summary of scraping operation"""
        duration = self.stats['end_time'] - self.stats['start_time']
        
        logger.info(f"\n{'=' * 80}")
        logger.info("BULK SECTOR SCRAPER - FINAL SUMMARY")
        logger.info(f"{'=' * 80}")
        logger.info(f"Duration: {duration}")
        logger.info(f"Total Sectors: {self.stats['total_sectors']}")
        logger.info(f"Total Companies: {self.stats['total_companies']}")
        logger.info(f"✅ Successfully Scraped: {self.stats['successfully_scraped']}")
        logger.info(f"❌ Failed Scrapes: {self.stats['failed_scrapes']}")
        logger.info(f"⏭️  Skipped (Already in DB): {self.stats['skipped']}")
        
        if self.failed_companies:
            logger.info(f"\n❌ Failed Companies ({len(self.failed_companies)}):")
            for item in self.failed_companies[:20]:  # Show first 20
                logger.info(f"  - {item['company_name']} ({item['ticker']}) in {item['sector']}")
            if len(self.failed_companies) > 20:
                logger.info(f"  ... and {len(self.failed_companies) - 20} more")
        
        # Success rate
        total_attempted = self.stats['successfully_scraped'] + self.stats['failed_scrapes']
        if total_attempted > 0:
            success_rate = (self.stats['successfully_scraped'] / total_attempted) * 100
            logger.info(f"\nSuccess Rate: {success_rate:.1f}%")
        
        logger.info(f"{'=' * 80}\n")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Bulk scrape companies from markdown file')
    parser.add_argument('--md-file', type=str, 
                       default=r'Excel\Sector-wise_Companies.md',
                       help='Path to markdown file with sector/company data')
    parser.add_argument('--db-file', type=str,
                       default='screener_data.db',
                       help='Path to database file')
    parser.add_argument('--sectors', nargs='+',
                       help='Specific sectors to scrape (default: all)')
    parser.add_argument('--max-companies', type=int,
                       help='Maximum number of companies to scrape (for testing)')
    parser.add_argument('--no-skip-existing', action='store_true',
                       help='Don\'t skip companies already in database')
    
    args = parser.parse_args()
    
    # Create scraper instance
    scraper = BulkSectorScraper(
        md_file_path=args.md_file,
        db_path=args.db_file
    )
    
    # Run the scraping
    scraper.run(
        specific_sectors=args.sectors,
        skip_existing=not args.no_skip_existing,
        max_companies=args.max_companies
    )


if __name__ == "__main__":
    main()

