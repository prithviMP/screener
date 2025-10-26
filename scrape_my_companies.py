#!/usr/bin/env python3
"""
Scrape your specific companies - Easy to modify
"""

import sys
import os
sys.path.append('python_backend')

from screener_scraper import ScreenerScraper
import pandas as pd
from datetime import datetime

def scrape_my_companies():
    """Scrape your specific companies"""
    
    print("🎯 Scraping Your Companies")
    print("=" * 40)
    
    # ========================================
    # MODIFY THIS LIST WITH YOUR COMPANIES
    # ========================================
    my_companies = [
        'RELIANCE',      # Oil & Gas
        'TCS',           # IT
        'HDFCBANK',      # Banking
        'INFY',          # IT
        'ICICIBANK',     # Banking
        'KOTAKBANK',     # Banking
        'HINDUNILVR',    # FMCG
        'ITC',           # FMCG
        'BHARTIARTL',    # Telecom
        'ASIANPAINT',    # Paints
        'MARUTI',        # Auto
        'SUNPHARMA',     # Pharma
        'TITAN',         # Jewellery
        'ULTRACEMCO',    # Cement
        'POWERGRID'      # Power
    ]
    
    print(f"📊 Scraping {len(my_companies)} companies:")
    for i, company in enumerate(my_companies, 1):
        print(f"   {i:2d}. {company}")
    
    # Initialize scraper
    scraper = ScreenerScraper()
    
    # Create data directory
    os.makedirs('data', exist_ok=True)
    
    try:
        print(f"\n🚀 Starting scraping...")
        results = scraper.scrape_multiple_companies(my_companies)
        
        if results:
            print(f"\n✅ Successfully scraped {len(results)} companies!")
            
            # Save to CSV
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            csv_file = f"data/my_companies_{timestamp}.csv"
            scraper.save_to_csv(results, csv_file)
            print(f"💾 Data saved to: {csv_file}")
            
            # Display results summary
            print(f"\n📊 RESULTS SUMMARY:")
            print("=" * 80)
            
            successful_companies = []
            failed_companies = []
            
            for data in results:
                successful_companies.append(data.ticker)
            
            for company in my_companies:
                if company not in successful_companies:
                    failed_companies.append(company)
            
            print(f"✅ Successful: {len(successful_companies)} companies")
            for company in successful_companies:
                print(f"   - {company}")
            
            if failed_companies:
                print(f"\n❌ Failed: {len(failed_companies)} companies")
                for company in failed_companies:
                    print(f"   - {company}")
            
            # Show detailed results for successful companies
            print(f"\n📈 DETAILED RESULTS:")
            print("=" * 80)
            
            for i, data in enumerate(results, 1):
                print(f"\n{i}. {data.ticker} - {data.company_name}")
                print(f"   Sector: {data.sector}")
                print(f"   Quarters: {len(data.quarters)}")
                
                if data.quarters:
                    print(f"   Latest Quarter: {data.quarters[-1]}")
                
                if data.sales:
                    print(f"   Latest Sales: ₹{data.sales[-1]:,.0f} Cr")
                    if len(data.sales) >= 2:
                        sales_growth = ((data.sales[-1] - data.sales[-2]) / data.sales[-2]) * 100
                        print(f"   QoQ Sales Growth: {sales_growth:+.1f}%")
                
                if data.eps:
                    print(f"   Latest EPS: ₹{data.eps[-1]:.2f}")
                    if len(data.eps) >= 2:
                        eps_growth = ((data.eps[-1] - data.eps[-2]) / data.eps[-2]) * 100
                        print(f"   QoQ EPS Growth: {eps_growth:+.1f}%")
                
                if data.net_profit:
                    print(f"   Latest Net Profit: ₹{data.net_profit[-1]:,.0f} Cr")
                    if len(data.net_profit) >= 2:
                        profit_growth = ((data.net_profit[-1] - data.net_profit[-2]) / data.net_profit[-2]) * 100
                        print(f"   QoQ Profit Growth: {profit_growth:+.1f}%")
                
                # Generate signal
                signal = generate_signal(data)
                print(f"   Signal: {signal}")
            
            # Show CSV data
            print(f"\n📄 CSV Data Preview:")
            df = pd.read_csv(csv_file)
            print(f"   Total Records: {len(df)}")
            print(f"   Columns: {list(df.columns)}")
            print(f"\n   First 5 rows:")
            print(df.head())
            
            print(f"\n📊 FINAL SUMMARY:")
            print(f"   ✅ Companies Scraped: {len(results)}")
            print(f"   📄 Total Records: {len(df)}")
            print(f"   💾 File: {csv_file}")
            print(f"   📅 Timestamp: {timestamp}")
            
            return True
            
        else:
            print("❌ No data scraped")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def generate_signal(data):
    """Generate BUY/SELL/OTHER signal"""
    try:
        if len(data.sales) >= 2 and len(data.eps) >= 2:
            # Calculate QoQ growth
            sales_growth = ((data.sales[-1] - data.sales[-2]) / data.sales[-2]) * 100
            eps_growth = ((data.eps[-1] - data.eps[-2]) / data.eps[-2]) * 100
            
            # Signal logic
            if sales_growth > 10 and eps_growth > 5:
                return "🟢 BUY"
            elif sales_growth < -5 or eps_growth < -5:
                return "🔴 SELL"
            else:
                return "🟡 OTHER"
        else:
            return "⚪ INSUFFICIENT DATA"
    except:
        return "❌ ERROR"

if __name__ == "__main__":
    print("🎯 Quarterly Data Automation - My Companies Scraper")
    print("=" * 60)
    print("📝 To modify companies, edit the 'my_companies' list in this script")
    print("=" * 60)
    
    success = scrape_my_companies()
    
    if success:
        print("\n🎉 Scraping completed successfully!")
        print("\nNext steps:")
        print("1. Check the generated CSV file in the 'data' folder")
        print("2. Open the CSV file in Excel to review the data")
        print("3. Import this data into your QuarterlyDataAutomation.xlsm workbook")
    else:
        print("\n⚠️ Scraping failed. Please check the error messages above.")
