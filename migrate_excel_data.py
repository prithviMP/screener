#!/usr/bin/env python3
"""
Excel Data Migration Script
Migrates existing company data from Excel sheets to database and updates sheets
"""

import json
import sys
import os
from pathlib import Path
from typing import Dict, List, Optional

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

from database_handler import ScreenerDatabase
from enhanced_screener_scraper import EnhancedScreenerScraper
from trigger_scraping import update_sector_sheet_direct

# Mapping from company names to tickers
COMPANY_TO_TICKER = {
    "Infosys Ltd": "INFY",
    "Tata Consultancy Services Ltd": "TCS",
    "Wipro Ltd": "WIPRO",
    "Tech Mahindra Ltd": "TECHM",
    "LTIMindtree Ltd": "LTIM",
    "Persistent Systems Ltd": "PERSISTENT",
    "Oracle Financial Services Software Ltd": "OFSS",
    "Intellect Design Arena Ltd": "INTELLECT",
    "Reliance Industries Ltd": "RELIANCE"
}

def load_extracted_companies() -> Dict[str, List[Dict]]:
    """Load the extracted companies data"""
    try:
        with open('extracted_companies.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("Error: extracted_companies.json not found. Run analysis first.")
        return {}

def scrape_and_store_company(ticker: str, sector: str, company_name: str) -> bool:
    """Scrape data for a company and store in database"""
    try:
        print("Scraping data for {} ({}) in {} sector...".format(ticker, company_name, sector))

        # Initialize scraper
        scraper = EnhancedScreenerScraper()

        # Scrape the company data with sector override
        scraped_data = scraper.get_company_data(ticker, sector_override=sector)

        if not scraped_data:
            print("Failed to scrape data for {}".format(ticker))
            return False

        # Initialize database
        db = ScreenerDatabase()

        # Store in database
        db.insert_quarterly_data([scraped_data])
        db.create_views()

        print("Successfully stored {} in database".format(ticker))
        return True

    except Exception as e:
        print("Error scraping {}: {}".format(ticker, e))
        return False

def update_sector_sheet(sector: str) -> bool:
    """Update a sector sheet with database data"""
    try:
        print("Updating {} sector sheet...".format(sector))
        success = update_sector_sheet_direct(sector)
        if success:
            print("Successfully updated {} sector sheet".format(sector))
        else:
            print("Failed to update {} sector sheet".format(sector))
        return success
    except Exception as e:
        print("Error updating {} sector sheet: {}".format(sector, e))
        return False

def main():
    """Main migration function"""
    print("=== Excel Data Migration Script ===")
    print("This script will:")
    print("1. Read existing companies from Excel sheets")
    print("2. Scrape data for each company and store in database")
    print("3. Update sector sheets with the scraped data")
    print()

    # Load extracted companies
    companies_data = load_extracted_companies()
    if not companies_data:
        return

    # Flatten all companies into a list with their sectors
    all_companies = []
    for sector, companies in companies_data.items():
        for company in companies:
            company_name = company['company_name']
            ticker = COMPANY_TO_TICKER.get(company_name)

            if ticker:
                all_companies.append({
                    'company_name': company_name,
                    'ticker': ticker,
                    'sector': sector
                })
            else:
                print("Warning: No ticker mapping found for {}".format(company_name))

    print("Found {} companies to migrate:".format(len(all_companies)))
    for company in all_companies:
        print("  - {} ({}) -> {}".format(company['company_name'], company['ticker'], company['sector']))

    print("\nStarting migration...")

    # Track success/failure
    successful_scrapes = []
    failed_scrapes = []

    # Scrape and store each company
    for company in all_companies:
        ticker = company['ticker']
        sector = company['sector']
        company_name = company['company_name']

        success = scrape_and_store_company(ticker, sector, company_name)
        if success:
            successful_scrapes.append(company)
        else:
            failed_scrapes.append(company)

    print("\nScraping completed:")
    print("Successful: {}".format(len(successful_scrapes)))
    print("Failed: {}".format(len(failed_scrapes)))

    if failed_scrapes:
        print("Failed companies:")
        for company in failed_scrapes:
            print("  - {}".format(company['company_name']))

    # Update sector sheets
    print("\nUpdating sector sheets...")
    sectors_to_update = set(company['sector'] for company in successful_scrapes)

    for sector in sectors_to_update:
        update_sector_sheet(sector)

    print("\nMigration completed!")
    print("Successfully migrated {} companies".format(len(successful_scrapes)))

    if failed_scrapes:
        print("Failed to migrate {} companies".format(len(failed_scrapes)))
        print("You may need to manually add these companies or check ticker mappings")

if __name__ == "__main__":
    main()
