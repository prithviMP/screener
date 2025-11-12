#!/usr/bin/env python3
"""
Test Script for Database Storage and Querying
Tests database creation, data insertion, and querying functionality
"""

import sys
from pathlib import Path
import logging
from datetime import datetime

# Add paths for imports
sys.path.insert(0, str(Path(__file__).parent))

from database_handler import ScreenerDatabase
from enhanced_screener_scraper import EnhancedQuarterlyData, EnhancedScreenerScraper

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_database_creation():
    """Test 1: Database creation and initialization"""
    print("\n" + "="*60)
    print("TEST 1: Database Creation and Initialization")
    print("="*60)
    
    db_path = "test_screener_data.db"
    print(f"Creating database: {db_path}")
    
    try:
        db = ScreenerDatabase(db_path)
        print(f"[OK] Database created successfully: {db_path}")
        print(f"[OK] Database connection established")
        
        # Check if tables exist
        cursor = db.conn.cursor()
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='quarterly_data'
        """)
        result = cursor.fetchone()
        
        if result:
            print(f"[OK] Table 'quarterly_data' exists")
        else:
            print(f"[ERROR] Table 'quarterly_data' not found")
            return False
        
        # Check indexes
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='index' AND name LIKE 'idx_%'
        """)
        indexes = [row[0] for row in cursor.fetchall()]
        print(f"[OK] Indexes created: {len(indexes)} ({', '.join(indexes)})")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"[ERROR] Error creating database: {e}")
        import traceback
        print(traceback.format_exc())
        return False


def test_sample_data_insertion():
    """Test 2: Insert sample data into database"""
    print("\n" + "="*60)
    print("TEST 2: Sample Data Insertion")
    print("="*60)
    
    db_path = "test_screener_data.db"
    
    try:
        db = ScreenerDatabase(db_path)
        
        # Create sample data
        sample_data = EnhancedQuarterlyData(
            ticker="TEST",
            company_name="Test Company Ltd",
            sector="IT",
            quarters=["Sep-22", "Dec-22", "Mar-23", "Jun-23"],
            sales=[55309.0, 58329.0, 59162.0, 59281.0],
            sales_yoy=[0.0, 5.45, 6.97, 7.18],
            sales_qoq=[0.0, 5.45, 1.43, 0.20],
            expenses=[40793.0, 42788.0, 43388.0, 43800.0],
            operating_profit=[14516.0, 15541.0, 15774.0, 15481.0],
            opm_percent=[26.25, 26.65, 26.66, 26.11],
            other_income=[965.0, 1025.0, 1175.0, 1080.0],
            interest=[148.0, 165.0, 272.0, 280.0],
            depreciation=[1237.0, 1280.0, 1286.0, 1300.0],
            profit_before_tax=[14096.0, 14121.0, 15391.0, 14981.0],
            tax_percent=[26.0, 26.0, 26.0, 26.0],
            net_profit=[10465.0, 10449.5, 11436.0, 11085.94],
            eps=[28.51, 28.49, 31.13, 30.18],
            eps_yoy=[0.0, 0.0, 9.19, 5.86],
            eps_qoq=[0.0, 0.0, 9.26, -3.05],
            scrape_timestamp=datetime.now().isoformat()
        )
        
        print(f"Inserting sample data for ticker: {sample_data.ticker}")
        print(f"  - Quarters: {len(sample_data.quarters)}")
        print(f"  - Metrics: 15 per quarter")
        print(f"  - Expected rows: {len(sample_data.quarters) * 15}")
        
        rows_inserted = db.insert_quarterly_data([sample_data])
        
        print(f"[OK] Rows inserted: {rows_inserted}")
        
        if rows_inserted > 0:
            print(f"[OK] Sample data inserted successfully")
        else:
            print(f"[ERROR] No rows inserted")
            return False
        
        # Create views
        db.create_views()
        print(f"[OK] Database views created")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"[ERROR] Error inserting data: {e}")
        import traceback
        print(traceback.format_exc())
        return False


def test_data_querying():
    """Test 3: Query data from database"""
    print("\n" + "="*60)
    print("TEST 3: Data Querying")
    print("="*60)
    
    db_path = "test_screener_data.db"
    
    try:
        db = ScreenerDatabase(db_path)
        
        # Test 3.1: Get company data
        print("\n3.1: Get all data for ticker 'TEST'")
        company_data = db.get_company_data("TEST")
        print(f"[OK] Found {len(company_data)} rows for TEST")
        
        if company_data:
            print(f"\n   Sample row:")
            sample = company_data[0]
            print(f"   - Ticker: {sample['ticker']}")
            print(f"   - Company: {sample.get('company_name', 'N/A')}")
            print(f"   - Sector: {sample.get('sector', 'N/A')}")
            print(f"   - Quarter: {sample['quarter']}")
            print(f"   - Metric: {sample['metric_name']}")
            print(f"   - Value: {sample['metric_value']}")
        
        # Test 3.2: Get quarters for company
        print("\n3.2: Get distinct quarters for ticker 'TEST'")
        quarters = db.get_company_quarters("TEST")
        print(f"[OK] Quarters found: {quarters}")
        
        # Test 3.3: Get specific quarter value
        print("\n3.3: Get specific value (TEST, Sep-22, Sales)")
        value = db.get_quarter_value("TEST", "Sep-22", "Sales")
        print(f"[OK] Value: {value}")
        
        if value:
            print(f"   Expected: 55309.0, Got: {value}")
            if abs(value - 55309.0) < 0.01:
                print(f"   [OK] Value matches!")
        
        # Test 3.4: Get sector data
        print("\n3.4: Get all data for sector 'IT'")
        sector_data = db.get_sector_data("IT")
        print(f"[OK] Found {len(sector_data)} rows for IT sector")
        
        # Test 3.5: Get all companies in sector
        print("\n3.5: Get all companies in sector 'IT'")
        companies = db.get_sector_all_companies("IT")
        print(f"[OK] Companies found: {companies}")
        
        # Test 3.6: Query views
        print("\n3.6: Query database views")
        cursor = db.conn.cursor()
        
        # Query view_facts_queries
        cursor.execute("SELECT COUNT(*) FROM view_facts_queries")
        view_count = cursor.fetchone()[0]
        print(f"[OK] view_facts_queries: {view_count} rows")
        
        cursor.execute("SELECT COUNT(*) FROM view_sector_data")
        sector_view_count = cursor.fetchone()[0]
        print(f"[OK] view_sector_data: {sector_view_count} rows")
        
        # Test 3.7: Sample query
        print("\n3.7: Sample query - Get Sales for all quarters")
        cursor.execute("""
            SELECT quarter, metric_value 
            FROM quarterly_data 
            WHERE ticker = 'TEST' AND metric_name = 'Sales'
            ORDER BY quarter
        """)
        sales_data = cursor.fetchall()
        print(f"[OK] Sales data:")
        for row in sales_data:
            print(f"   - {row[0]}: {row[1]}")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"[ERROR] Error querying data: {e}")
        import traceback
        print(traceback.format_exc())
        return False


def test_scrape_and_store():
    """Test 4: Scrape real data and store in database"""
    print("\n" + "="*60)
    print("TEST 4: Scrape Real Data and Store")
    print("="*60)
    
    db_path = "test_screener_data.db"
    test_ticker = "TCS"  # Use TCS as it's known to work
    
    try:
        # Initialize scraper
        print(f"Initializing scraper...")
        scraper = EnhancedScreenerScraper()
        
        # Scrape data
        print(f"Scraping data for {test_ticker}...")
        print(f"[INFO] This will make a real HTTP request to Screener.in")
        print(f"[INFO] This may take 10-30 seconds...")
        
        scraped_data = scraper.get_company_data(test_ticker)
        
        if not scraped_data:
            print(f"[ERROR] No data scraped for {test_ticker}")
            print(f"   (This might be due to network issues or website changes)")
            return False
        
        print(f"[OK] Scraped data successfully!")
        print(f"   - Company: {scraped_data.company_name}")
        print(f"   - Sector: {scraped_data.sector}")
        print(f"   - Quarters: {len(scraped_data.quarters)}")
        
        # Store in database
        db = ScreenerDatabase(db_path)
        print(f"\nStoring in database...")
        
        rows_inserted = db.insert_quarterly_data([scraped_data])
        
        print(f"[OK] Rows inserted: {rows_inserted}")
        print(f"   Expected: ~{len(scraped_data.quarters) * 15} rows")
        
        # Create views
        db.create_views()
        
        # Verify data
        print(f"\nVerifying stored data...")
        stored_data = db.get_company_data(test_ticker)
        print(f"[OK] Found {len(stored_data)} rows in database")
        
        # Get quarters
        quarters = db.get_company_quarters(test_ticker)
        print(f"[OK] Quarters stored: {quarters}")
        
        # Get sample values
        if quarters:
            first_quarter = quarters[0]
            sales_value = db.get_quarter_value(test_ticker, first_quarter, "Sales")
            if sales_value:
                print(f"[OK] Sales for {first_quarter}: {sales_value}")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"[ERROR] Error in scrape and store test: {e}")
        import traceback
        print(traceback.format_exc())
        return False


def show_database_stats(db_path):
    """Show statistics about the database"""
    print("\n" + "="*60)
    print("DATABASE STATISTICS")
    print("="*60)
    
    try:
        db = ScreenerDatabase(db_path)
        cursor = db.conn.cursor()
        
        # Total rows
        cursor.execute("SELECT COUNT(*) FROM quarterly_data")
        total_rows = cursor.fetchone()[0]
        print(f"Total rows: {total_rows}")
        
        # Unique tickers
        cursor.execute("SELECT COUNT(DISTINCT ticker) FROM quarterly_data")
        unique_tickers = cursor.fetchone()[0]
        print(f"Unique tickers: {unique_tickers}")
        
        # Unique sectors
        cursor.execute("SELECT COUNT(DISTINCT sector) FROM quarterly_data")
        unique_sectors = cursor.fetchone()[0]
        print(f"Unique sectors: {unique_sectors}")
        
        # Unique quarters
        cursor.execute("SELECT COUNT(DISTINCT quarter) FROM quarterly_data")
        unique_quarters = cursor.fetchone()[0]
        print(f"Unique quarters: {unique_quarters}")
        
        # Tickers list
        cursor.execute("SELECT DISTINCT ticker FROM quarterly_data ORDER BY ticker")
        tickers = [row[0] for row in cursor.fetchall()]
        print(f"\nTickers in database: {', '.join(tickers)}")
        
        # Sectors list
        cursor.execute("SELECT DISTINCT sector FROM quarterly_data ORDER BY sector")
        sectors = [row[0] for row in cursor.fetchall()]
        print(f"Sectors in database: {', '.join(sectors)}")
        
        # Quarters list
        cursor.execute("SELECT DISTINCT quarter FROM quarterly_data ORDER BY quarter")
        quarters = [row[0] for row in cursor.fetchall()]
        print(f"Quarters: {', '.join(quarters)}")
        
        db.close()
        
    except Exception as e:
        print(f"[ERROR] Error getting statistics: {e}")


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("DATABASE STORAGE AND QUERY TEST SUITE")
    print("="*60)
    print("\nThis script tests:")
    print("  1. Database creation and initialization")
    print("  2. Sample data insertion")
    print("  3. Data querying (various methods)")
    print("  4. Real scraping and storage (optional)")
    print("\nDatabase file: test_screener_data.db")
    
    results = []
    
    # Test 1: Database creation
    results.append(("Database Creation", test_database_creation()))
    
    # Test 2: Sample data insertion
    if results[0][1]:
        results.append(("Sample Data Insertion", test_sample_data_insertion()))
    else:
        print("\n[WARNING] Skipping Test 2 (database creation failed)")
        results.append(("Sample Data Insertion", False))
    
    # Test 3: Data querying
    if results[1][1]:
        results.append(("Data Querying", test_data_querying()))
    else:
        print("\n[WARNING] Skipping Test 3 (no data to query)")
        results.append(("Data Querying", False))
    
    # Show statistics
    if any(r[1] for r in results):
        show_database_stats("test_screener_data.db")
    
    # Test 4: Real scraping (optional - requires internet)
    print("\n" + "="*60)
    print("Test 4: Real scraping test (optional)")
    print("[INFO] To test real scraping, run: python test_database_storage.py --scrape")
    
    # Check for command line argument
    scrape_real = '--scrape' in sys.argv or '--real' in sys.argv
    
    if scrape_real:
        results.append(("Real Scraping & Storage", test_scrape_and_store()))
        if results[-1][1]:
            show_database_stats("test_screener_data.db")
    else:
        print("[SKIP] Skipping real scraping test (use --scrape flag to enable)")
        results.append(("Real Scraping & Storage", None))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for test_name, result in results:
        if result is True:
            status = "[PASSED]"
        elif result is False:
            status = "[FAILED]"
        else:
            status = "[SKIPPED]"
        print(f"{status}: {test_name}")
    
    passed = sum(1 for _, r in results if r is True)
    total = sum(1 for _, r in results if r is not None)
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n[SUCCESS] All tests passed! Database functionality is working correctly.")
    else:
        print("\n[WARNING] Some tests failed. Check the error messages above.")
    
    print(f"\nDatabase file location: {Path('test_screener_data.db').resolve()}")
    print("\nNext steps:")
    print("  1. Review the database with SQLite Browser")
    print("  2. Test with your actual workbook")
    print("  3. Set up Excel Power Query connections")


if __name__ == "__main__":
    main()

