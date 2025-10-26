#!/usr/bin/env python3
"""
Custom scraping test script - Test with your specific companies
"""

import sys
import os
sys.path.append('python_backend')

from screener_scraper import ScreenerScraper
import pandas as pd
from datetime import datetime

def test_custom_companies():
    """Test scraping with custom company list"""
    
    print("🔍 Custom Company Scraping Test")
    print("=" * 50)
    
    # Get companies from user input
    print("\nEnter the companies you want to test (comma-separated):")
    print("Examples: RELIANCE, TCS, HDFCBANK, INFY, ICICIBANK")
    print("Or press Enter to use default test companies")
    
    user_input = input("\nCompanies: ").strip()
    
    if user_input:
        # Parse user input
        companies = [ticker.strip().upper() for ticker in user_input.split(',') if ticker.strip()]
    else:
        # Use default test companies
        companies = ['RELIANCE', 'TCS', 'HDFCBANK', 'INFY', 'ICICIBANK']
        print(f"Using default test companies: {', '.join(companies)}")
    
    print(f"\n📊 Testing with {len(companies)} companies: {', '.join(companies)}")
    
    # Initialize scraper
    scraper = ScreenerScraper()
    
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    try:
        # Scrape data
        print("\n🚀 Starting scraping...")
        results = scraper.scrape_multiple_companies(companies)
        
        if results:
            print(f"\n✅ Successfully scraped {len(results)} companies!")
            
            # Save to CSV
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            csv_file = f"data/custom_test_{timestamp}.csv"
            scraper.save_to_csv(results, csv_file)
            print(f"💾 Data saved to: {csv_file}")
            
            # Display detailed results
            print("\n📈 DETAILED RESULTS:")
            print("=" * 80)
            
            for i, data in enumerate(results, 1):
                print(f"\n{i}. {data.ticker} - {data.company_name}")
                print(f"   Sector: {data.sector}")
                print(f"   Quarters Available: {len(data.quarters)}")
                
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
                
                # Generate simple signal
                signal = generate_simple_signal(data)
                print(f"   Signal: {signal}")
            
            # Show data summary
            print(f"\n📊 DATA SUMMARY:")
            print(f"   Total Records: {sum(len(data.quarters) for data in results)}")
            print(f"   Companies: {len(results)}")
            print(f"   CSV File: {csv_file}")
            
            # Ask if user wants to see the CSV data
            show_csv = input("\n📄 Do you want to see the CSV data? (y/n): ").lower().strip()
            if show_csv == 'y':
                df = pd.read_csv(csv_file)
                print(f"\n📋 CSV Data Preview:")
                print(df.head(10))
                print(f"\n... and {len(df) - 10} more rows")
            
            return True
            
        else:
            print("❌ No data scraped. Please check:")
            print("   - Internet connection")
            print("   - Company tickers are correct")
            print("   - Screener.in is accessible")
            return False
            
    except Exception as e:
        print(f"❌ Error during scraping: {e}")
        return False

def generate_simple_signal(data):
    """Generate a simple BUY/SELL/OTHER signal based on latest data"""
    try:
        if len(data.sales) >= 2 and len(data.eps) >= 2:
            # Calculate QoQ growth
            sales_growth = ((data.sales[-1] - data.sales[-2]) / data.sales[-2]) * 100
            eps_growth = ((data.eps[-1] - data.eps[-2]) / data.eps[-2]) * 100
            
            # Simple signal logic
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

def show_available_companies():
    """Show some popular Indian companies for reference"""
    print("\n📋 Popular Indian Companies (for reference):")
    print("=" * 50)
    
    companies = {
        'Banking': ['HDFCBANK', 'ICICIBANK', 'KOTAKBANK', 'SBIN', 'AXISBANK'],
        'IT': ['TCS', 'INFY', 'WIPRO', 'HCLTECH', 'TECHM'],
        'Oil & Gas': ['RELIANCE', 'ONGC', 'IOC', 'BPCL', 'HPCL'],
        'FMCG': ['HINDUNILVR', 'ITC', 'NESTLEIND', 'DABUR', 'MARICO'],
        'Auto': ['MARUTI', 'TATAMOTORS', 'M&M', 'BAJAJ-AUTO', 'HEROMOTOCO'],
        'Pharma': ['SUNPHARMA', 'DRREDDY', 'CIPLA', 'DIVISLAB', 'BIOCON'],
        'Others': ['BHARTIARTL', 'ASIANPAINT', 'TITAN', 'ULTRACEMCO', 'POWERGRID']
    }
    
    for sector, tickers in companies.items():
        print(f"\n{sector}:")
        print(f"  {', '.join(tickers)}")

def main():
    """Main function"""
    print("🎯 Quarterly Data Automation - Custom Scraping Test")
    print("=" * 60)
    
    # Show available companies
    show_available_companies()
    
    # Run the test
    success = test_custom_companies()
    
    if success:
        print("\n🎉 Test completed successfully!")
        print("\nNext steps:")
        print("1. Check the generated CSV file in the 'data' folder")
        print("2. Import this data into your Excel workbook")
        print("3. Set up Power Query connections for automatic updates")
    else:
        print("\n⚠️ Test failed. Please check the error messages above.")

if __name__ == "__main__":
    main()
