#!/usr/bin/env python3
"""
Quick test script for specific companies
"""

import sys
import os
sys.path.append('python_backend')

from screener_scraper import ScreenerScraper
import pandas as pd
from datetime import datetime

def quick_test():
    """Quick test with specific companies"""
    
    print("🚀 Quick Scraping Test")
    print("=" * 40)
    
    # Test companies - you can modify this list
    test_companies = [
        'RELIANCE',    # Oil & Gas
        'TCS',         # IT
        'HDFCBANK',    # Banking
        'INFY',        # IT
        'ICICIBANK'    # Banking
    ]
    
    print(f"Testing with: {', '.join(test_companies)}")
    
    # Initialize scraper
    scraper = ScreenerScraper()
    
    # Create data directory
    os.makedirs('data', exist_ok=True)
    
    try:
        print("\n🔍 Starting scraping...")
        results = scraper.scrape_multiple_companies(test_companies)
        
        if results:
            print(f"\n✅ Successfully scraped {len(results)} companies!")
            
            # Save to CSV
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            csv_file = f"data/quick_test_{timestamp}.csv"
            scraper.save_to_csv(results, csv_file)
            print(f"💾 Data saved to: {csv_file}")
            
            # Display results
            print("\n📊 RESULTS:")
            print("=" * 60)
            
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
            
            # Show CSV preview
            print(f"\n📄 CSV Data Preview:")
            df = pd.read_csv(csv_file)
            print(df.head())
            
            print(f"\n📊 Summary:")
            print(f"   Total Records: {len(df)}")
            print(f"   Companies: {df['ticker'].nunique()}")
            print(f"   File: {csv_file}")
            
            return True
            
        else:
            print("❌ No data scraped")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    quick_test()
