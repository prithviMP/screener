#!/usr/bin/env python3
"""
Test script for bulk sector scraper
Tests parsing and basic functionality without actual scraping
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from bulk_sector_scraper import MarkdownSectorParser, CompanyTickerMapper, BulkSectorScraper
from database_handler import ScreenerDatabase


def test_markdown_parser():
    """Test markdown file parsing"""
    print("=" * 80)
    print("TEST 1: Markdown Parser")
    print("=" * 80)
    
    md_file = r"Excel\Sector-wise_Companies.md"
    parser = MarkdownSectorParser(md_file)
    
    print(f"\nParsing file: {md_file}")
    sectors_data = parser.parse_markdown()
    
    if not sectors_data:
        print("❌ FAILED: No data parsed")
        return False
    
    print(f"✅ SUCCESS: Parsed {len(sectors_data)} sectors")
    
    # Show statistics
    stats = parser.get_sector_statistics()
    print(f"\nStatistics:")
    print(f"  Total Sectors: {stats['total_sectors']}")
    print(f"  Total Companies: {stats['total_companies']}")
    print(f"  Avg Companies/Sector: {stats['avg_companies_per_sector']:.1f}")
    
    if stats['largest_sector']:
        sector_name, companies = stats['largest_sector']
        print(f"  Largest Sector: {sector_name} ({len(companies)} companies)")
    
    # Show sample sectors
    print(f"\nSample Sectors (first 5):")
    for idx, (sector, companies) in enumerate(list(sectors_data.items())[:5], 1):
        print(f"  {idx}. {sector}: {len(companies)} companies")
        print(f"     Sample companies: {', '.join(companies[:3])}")
    
    return True


def test_ticker_mapper():
    """Test company name to ticker mapping"""
    print("\n" + "=" * 80)
    print("TEST 2: Ticker Mapper")
    print("=" * 80)
    
    mapper = CompanyTickerMapper()
    
    test_companies = [
        "Tata Consultancy Services",
        "HDFC Bank",
        "Infosys",
        "Reliance Industries",
        "Unknown Company Ltd"
    ]
    
    print("\nTesting ticker mapping:")
    for company in test_companies:
        ticker = mapper.get_ticker(company)
        print(f"  {company:<40} → {ticker}")
    
    print("\n✅ Ticker mapper working")
    return True


def test_database_connection():
    """Test database connection and structure"""
    print("\n" + "=" * 80)
    print("TEST 3: Database Connection")
    print("=" * 80)
    
    try:
        db = ScreenerDatabase("screener_data.db")
        print("\n✅ Database connection successful")
        
        # Check if tables exist
        cursor = db.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        print(f"\nExisting tables: {', '.join(tables)}")
        
        # Check data count
        cursor.execute("SELECT COUNT(DISTINCT ticker) FROM quarterly_data")
        ticker_count = cursor.fetchone()[0]
        print(f"Companies in database: {ticker_count}")
        
        cursor.execute("SELECT COUNT(DISTINCT custom_sector) FROM quarterly_data")
        sector_count = cursor.fetchone()[0]
        print(f"Sectors in database: {sector_count}")
        
        if ticker_count > 0:
            print(f"\nSample companies:")
            cursor.execute("""
                SELECT DISTINCT ticker, company_name 
                FROM quarterly_data 
                LIMIT 5
            """)
            for row in cursor.fetchall():
                print(f"  {row[0]}: {row[1]}")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def test_dry_run():
    """Test scraper initialization without actual scraping"""
    print("\n" + "=" * 80)
    print("TEST 4: Scraper Initialization (Dry Run)")
    print("=" * 80)
    
    try:
        scraper = BulkSectorScraper(
            md_file_path=r"Excel\Sector-wise_Companies.md",
            db_path="screener_data.db"
        )
        print("\n✅ Scraper initialized successfully")
        print(f"  Parser: {type(scraper.parser).__name__}")
        print(f"  Ticker Mapper: {type(scraper.ticker_mapper).__name__}")
        print(f"  Scraper: {type(scraper.scraper).__name__}")
        print(f"  Database: {type(scraper.db).__name__}")
        
        return True
        
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests"""
    print("\n" + "╔" + "=" * 78 + "╗")
    print("║" + "  BULK SECTOR SCRAPER - SYSTEM TEST".center(78) + "║")
    print("╚" + "=" * 78 + "╝")
    
    tests = [
        ("Markdown Parser", test_markdown_parser),
        ("Ticker Mapper", test_ticker_mapper),
        ("Database Connection", test_database_connection),
        ("Scraper Initialization", test_dry_run)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n❌ Test '{test_name}' crashed: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_name, False))
    
    # Final summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {test_name}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! System is ready to use.")
        print("\nNext steps:")
        print("  1. Test with limited companies:")
        print("     py bulk_sector_scraper.py --max-companies 5")
        print("  2. Scrape specific sector:")
        print("     py bulk_sector_scraper.py --sectors \"IT-Software\"")
        print("  3. Run full scrape:")
        print("     py bulk_sector_scraper.py")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please fix issues before proceeding.")
    
    print("=" * 80)


if __name__ == "__main__":
    main()

