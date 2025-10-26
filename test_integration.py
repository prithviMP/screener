#!/usr/bin/env python3
"""
Test script to verify the integration between Python scraper and Excel workbook
"""

import os
import sys
import pandas as pd
from datetime import datetime

# Add the python_backend to the path
sys.path.append('python_backend')

from screener_scraper import ScreenerScraper
from config import DEFAULT_TICKERS

def test_scraper():
    """Test the scraper with a few companies"""
    print("Testing Screener.in scraper...")
    
    # Create necessary directories
    os.makedirs('python_backend/logs', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    
    # Initialize scraper
    scraper = ScreenerScraper()
    
    # Test with a few companies
    test_tickers = ['RELIANCE', 'TCS', 'HDFCBANK']
    
    print(f"Testing with tickers: {test_tickers}")
    
    try:
        results = scraper.scrape_multiple_companies(test_tickers)
        
        if results:
            print(f"✅ Successfully scraped {len(results)} companies")
            
            # Save to CSV
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            csv_file = f"data/test_quarterly_data_{timestamp}.csv"
            scraper.save_to_csv(results, csv_file)
            print(f"✅ Data saved to {csv_file}")
            
            # Display sample data
            for data in results:
                print(f"\n📊 {data.ticker} ({data.company_name})")
                print(f"   Sector: {data.sector}")
                print(f"   Quarters: {len(data.quarters)}")
                if data.sales:
                    print(f"   Latest Sales: ₹{data.sales[-1]:,.0f} Cr")
                if data.eps:
                    print(f"   Latest EPS: ₹{data.eps[-1]:.2f}")
                if data.net_profit:
                    print(f"   Latest Net Profit: ₹{data.net_profit[-1]:,.0f} Cr")
            
            return True
        else:
            print("❌ No data scraped")
            return False
            
    except Exception as e:
        print(f"❌ Error during scraping: {e}")
        return False

def test_excel_workbook():
    """Test Excel workbook creation"""
    print("\nTesting Excel workbook creation...")
    
    try:
        # Change to excel_frontend directory
        os.chdir('excel_frontend')
        
        # Import and run the workbook creation
        from create_workbook import create_workbook
        
        output_file = create_workbook()
        
        if os.path.exists(output_file):
            print(f"✅ Excel workbook created: {output_file}")
            
            # Check if it's a valid Excel file
            try:
                import openpyxl
                wb = openpyxl.load_workbook(output_file)
                print(f"✅ Workbook validation successful - {len(wb.sheetnames)} sheets created")
                print(f"   Sheets: {', '.join(wb.sheetnames)}")
                return True
            except Exception as e:
                print(f"❌ Workbook validation failed: {e}")
                return False
        else:
            print("❌ Excel workbook not created")
            return False
            
    except Exception as e:
        print(f"❌ Error creating Excel workbook: {e}")
        return False
    finally:
        # Change back to parent directory
        os.chdir('..')

def test_data_integration():
    """Test data integration between Python and Excel"""
    print("\nTesting data integration...")
    
    try:
        # Check if we have test data
        data_files = [f for f in os.listdir('data') if f.startswith('test_quarterly_data_')]
        
        if not data_files:
            print("❌ No test data found. Run scraper test first.")
            return False
        
        # Load the latest test data
        latest_file = sorted(data_files)[-1]
        df = pd.read_csv(f'data/{latest_file}')
        
        print(f"✅ Loaded test data from {latest_file}")
        print(f"   Records: {len(df)}")
        print(f"   Columns: {list(df.columns)}")
        
        # Check data structure
        required_columns = ['ticker', 'quarter', 'sales', 'eps', 'net_profit']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            print(f"❌ Missing required columns: {missing_columns}")
            return False
        
        print("✅ Data structure validation passed")
        
        # Show sample data
        print("\n📊 Sample data:")
        print(df.head())
        
        return True
        
    except Exception as e:
        print(f"❌ Error in data integration test: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Integration Tests for Quarterly Data Automation")
    print("=" * 60)
    
    tests = [
        ("Python Scraper", test_scraper),
        ("Excel Workbook", test_excel_workbook),
        ("Data Integration", test_data_integration)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n🧪 Running {test_name} test...")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 TEST SUMMARY")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name:20} : {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("\n🎉 All tests passed! The system is ready for development.")
        print("\nNext steps:")
        print("1. Set up Power Query connections in Excel")
        print("2. Implement VBA macros for security")
        print("3. Configure automated scheduling")
        print("4. Test with more companies")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
    
    return passed == len(results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
