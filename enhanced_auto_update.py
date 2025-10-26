#!/usr/bin/env python3
"""
Enhanced Auto Update Excel - Complete automation with proper sector-wise data filling
This script scrapes data and directly updates the Excel workbook with detailed sector sheets
"""

import sys
import os
sys.path.append('python_backend')

from screener_scraper import ScreenerScraper
from enhanced_excel_integration import EnhancedExcelIntegration
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/enhanced_auto_update.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def enhanced_auto_update_excel():
    """Complete automation: scrape data and update Excel workbook with sector-wise data"""
    
    print("🚀 Enhanced Auto Update Excel - Complete Automation with Sector Data")
    print("=" * 70)
    
    # Import company list from configuration
    from my_companies import get_companies
    my_companies = get_companies()
    
    print(f"📊 Companies to scrape: {len(my_companies)}")
    for i, company in enumerate(my_companies, 1):
        print(f"   {i:2d}. {company}")
    
    # Initialize components
    scraper = ScreenerScraper()
    excel = EnhancedExcelIntegration()
    
    try:
        # Step 1: Load Excel workbook
        print(f"\n📁 Loading Excel workbook...")
        if not excel.load_workbook():
            print("❌ Failed to load Excel workbook")
            print("   Make sure QuarterlyDataAutomation.xlsm exists in excel_frontend/")
            return False
        
        print("✅ Excel workbook loaded successfully")
        
        # Step 2: Scrape data
        print(f"\n🔍 Scraping data from Screener.in...")
        scraped_data = scraper.scrape_multiple_companies(my_companies)
        
        if not scraped_data:
            print("❌ No data scraped")
            return False
        
        successful_companies = [data.ticker for data in scraped_data]
        failed_companies = [company for company in my_companies if company not in successful_companies]
        
        print(f"✅ Successfully scraped: {len(scraped_data)} companies")
        print(f"❌ Failed: {len(failed_companies)} companies")
        
        if failed_companies:
            print(f"   Failed companies: {', '.join(failed_companies)}")
        
        # Step 3: Update Excel workbook
        print(f"\n📝 Updating Excel workbook with sector-wise data...")
        
        # Write to Facts_Queries sheet
        print("   - Updating Facts_Queries sheet...")
        if not excel.write_scraped_data(scraped_data):
            print("❌ Failed to update Facts_Queries sheet")
            return False
        
        # Update sector sheets with detailed data
        print("   - Updating sector sheets with detailed quarterly data...")
        if not excel.update_sector_sheets(scraped_data):
            print("❌ Failed to update sector sheets")
            return False
        
        # Update Dashboard
        print("   - Updating Dashboard...")
        if not excel.update_dashboard(scraped_data):
            print("❌ Failed to update Dashboard")
            return False
        
        # Log the update
        print("   - Logging update...")
        excel.log_update(scraped_data, len(scraped_data), len(failed_companies))
        
        # Step 4: Save workbook
        print(f"\n💾 Saving Excel workbook...")
        if not excel.save_workbook():
            print("❌ Failed to save Excel workbook")
            return False
        
        print("✅ Excel workbook saved successfully!")
        
        # Step 5: Show summary
        print(f"\n📊 UPDATE SUMMARY:")
        print("=" * 70)
        print(f"✅ Companies Scraped: {len(scraped_data)}")
        print(f"❌ Companies Failed: {len(failed_companies)}")
        print(f"📄 Total Records: {sum(len(data.quarters) for data in scraped_data)}")
        print(f"📁 Excel File: {excel.workbook_path}")
        print(f"⏰ Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Show sector breakdown
        sector_breakdown = {}
        for data in scraped_data:
            sector = excel.get_company_sector(data.ticker)
            if sector not in sector_breakdown:
                sector_breakdown[sector] = []
            sector_breakdown[sector].append(data.ticker)
        
        print(f"\n📈 SECTOR BREAKDOWN:")
        for sector, companies in sector_breakdown.items():
            print(f"   {sector}: {len(companies)} companies ({', '.join(companies)})")
        
        # Show signals summary
        buy_count = sum(1 for data in scraped_data if excel._generate_signal(data)[0] == 'BUY')
        sell_count = sum(1 for data in scraped_data if excel._generate_signal(data)[0] == 'SELL')
        other_count = len(scraped_data) - buy_count - sell_count
        
        print(f"\n📈 SIGNALS SUMMARY:")
        print(f"🟢 BUY: {buy_count} companies")
        print(f"🔴 SELL: {sell_count} companies")
        print(f"🟡 OTHER: {other_count} companies")
        
        print(f"\n🎉 Enhanced auto update completed successfully!")
        print(f"\nWhat's been updated:")
        print(f"✅ Facts_Queries sheet - Raw quarterly data")
        print(f"✅ Dashboard - Current signals and overview")
        print(f"✅ Sector sheets - Detailed quarterly data with formulas")
        print(f"   - Banking, IT, FMCG, Pharma, Auto, Energy sheets")
        print(f"   - Each sheet has company summaries + detailed quarterly tables")
        print(f"   - YoY and QoQ growth calculations")
        print(f"   - Color-coded signals")
        print(f"✅ Log sheet - Update tracking")
        
        print(f"\nNext steps:")
        print(f"1. Open {excel.workbook_path} in Excel")
        print(f"2. Check the Dashboard for current signals")
        print(f"3. Review individual sector sheets for detailed data")
        print(f"4. Check Facts_Queries sheet for raw data")
        
        return True
        
    except Exception as e:
        logger.error(f"Error in enhanced auto update: {e}")
        print(f"❌ Error: {e}")
        return False

def show_help():
    """Show help information"""
    print("🎯 Enhanced Auto Update Excel - Help")
    print("=" * 50)
    print("This script automatically:")
    print("1. Scrapes quarterly data from Screener.in")
    print("2. Updates the Excel workbook directly")
    print("3. Fills sector sheets with detailed quarterly data")
    print("4. Generates signals and updates Dashboard")
    print("5. Creates detailed quarterly tables for each company")
    print("6. Logs all activities")
    print("\nSector sheets include:")
    print("- Company summaries with latest data")
    print("- YoY and QoQ growth calculations")
    print("- Detailed quarterly data tables")
    print("- Color-coded signals")
    print("\nTo modify companies:")
    print("- Edit the 'my_companies' list in my_companies.py")
    print("- Run this script again")

def main():
    """Main function"""
    print("🎯 Quarterly Data Automation - Enhanced Auto Update Excel")
    print("=" * 70)
    
    # Check if Excel workbook exists
    if not os.path.exists("excel_frontend/QuarterlyDataAutomation.xlsm"):
        print("❌ Excel workbook not found!")
        print("   Please run 'python excel_frontend/create_workbook.py' first")
        return
    
    # Create logs directory
    os.makedirs('logs', exist_ok=True)
    
    # Run enhanced auto update
    success = enhanced_auto_update_excel()
    
    if success:
        print("\n🎉 All done! Your Excel workbook is now updated with fresh data and detailed sector sheets.")
    else:
        print("\n⚠️ Enhanced auto update failed. Please check the error messages above.")

if __name__ == "__main__":
    main()
