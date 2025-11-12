#!/usr/bin/env python3
"""
Integration Tests for Database-Backed Architecture
Tests end-to-end flow from scraping to database to Excel refresh
"""

import unittest
import sys
from pathlib import Path
import os
import time

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from database_handler import ScreenerDatabase
from enhanced_screener_scraper import EnhancedScreenerScraper
from python_backend.config import DATABASE_CONFIG


class TestDatabaseIntegration(unittest.TestCase):
    """Integration tests for database-backed architecture"""
    
    def setUp(self):
        """Set up test environment"""
        self.test_db_path = "test_integration_screener_data.db"
        # Remove test database if exists
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)
    
    def tearDown(self):
        """Clean up test environment"""
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)
    
    def test_scraping_to_database_flow(self):
        """Test complete flow: scraping → database storage"""
        # Initialize database
        db = ScreenerDatabase(self.test_db_path)
        
        # Initialize scraper
        scraper = EnhancedScreenerScraper()
        
        # Scrape data (use a known ticker)
        # Note: This requires internet connection
        ticker = "TCS"
        scraped_data = scraper.get_company_data(ticker)
        
        if scraped_data:
            # Insert into database
            rows_inserted = db.insert_quarterly_data([scraped_data])
            self.assertGreater(rows_inserted, 0)
            
            # Verify data in database
            data = db.get_company_data(ticker)
            self.assertGreater(len(data), 0)
            
            # Verify views created
            db.create_views()
            
            db.close()
        else:
            self.skipTest(f"Could not scrape data for {ticker} - may require internet")
    
    def test_database_query_performance(self):
        """Test database query performance"""
        from enhanced_screener_scraper import EnhancedQuarterlyData
        
        db = ScreenerDatabase(self.test_db_path)
        
        # Insert multiple companies
        test_data_list = []
        for i in range(10):
            test_data = EnhancedQuarterlyData(
                ticker=f"TEST{i}",
                company_name=f"Test Company {i}",
                sector="IT" if i % 2 == 0 else "Banking",
                quarters=["Sep-22", "Dec-22", "Mar-23"],
                sales=[1000.0 * (i+1), 1100.0 * (i+1), 1200.0 * (i+1)],
                sales_yoy=[0.0, 10.0, 9.1],
                sales_qoq=[0.0, 10.0, 9.1],
                expenses=[800.0 * (i+1), 850.0 * (i+1), 900.0 * (i+1)],
                operating_profit=[200.0 * (i+1), 250.0 * (i+1), 300.0 * (i+1)],
                opm_percent=[20.0, 22.7, 25.0],
                other_income=[10.0 * (i+1), 15.0 * (i+1), 20.0 * (i+1)],
                interest=[5.0 * (i+1), 6.0 * (i+1), 7.0 * (i+1)],
                depreciation=[20.0 * (i+1), 22.0 * (i+1), 24.0 * (i+1)],
                profit_before_tax=[185.0 * (i+1), 237.0 * (i+1), 289.0 * (i+1)],
                tax_percent=[25.0, 25.0, 25.0],
                net_profit=[138.75 * (i+1), 177.75 * (i+1), 216.75 * (i+1)],
                eps=[10.0 * (i+1), 12.0 * (i+1), 14.0 * (i+1)],
                eps_yoy=[0.0, 20.0, 16.7],
                eps_qoq=[0.0, 20.0, 16.7],
                scrape_timestamp="2025-01-29T12:00:00"
            )
            test_data_list.append(test_data)
        
        # Insert data
        start_time = time.time()
        rows_inserted = db.insert_quarterly_data(test_data_list)
        insert_time = time.time() - start_time
        
        self.assertGreater(rows_inserted, 0)
        self.assertLess(insert_time, 5.0)  # Should complete in under 5 seconds
        
        # Test query performance
        start_time = time.time()
        data = db.get_sector_data("IT")
        query_time = time.time() - start_time
        
        self.assertGreater(len(data), 0)
        self.assertLess(query_time, 1.0)  # Query should be fast
        
        db.close()
    
    def test_duplicate_scrape_handling(self):
        """Test handling of duplicate scrapes (same ticker, different timestamp)"""
        from enhanced_screener_scraper import EnhancedQuarterlyData
        
        db = ScreenerDatabase(self.test_db_path)
        
        # Insert same data twice with different timestamps
        test_data1 = EnhancedQuarterlyData(
            ticker="DUP_TEST",
            company_name="Duplicate Test",
            sector="IT",
            quarters=["Sep-22"],
            sales=[1000.0], sales_yoy=[0.0], sales_qoq=[0.0],
            expenses=[800.0], operating_profit=[200.0], opm_percent=[20.0],
            other_income=[10.0], interest=[5.0], depreciation=[20.0],
            profit_before_tax=[185.0], tax_percent=[25.0], net_profit=[138.75],
            eps=[10.0], eps_yoy=[0.0], eps_qoq=[0.0],
            scrape_timestamp="2025-01-29T12:00:00"
        )
        
        test_data2 = EnhancedQuarterlyData(
            ticker="DUP_TEST",
            company_name="Duplicate Test",
            sector="IT",
            quarters=["Sep-22"],
            sales=[1000.0], sales_yoy=[0.0], sales_qoq=[0.0],
            expenses=[800.0], operating_profit=[200.0], opm_percent=[20.0],
            other_income=[10.0], interest=[5.0], depreciation=[20.0],
            profit_before_tax=[185.0], tax_percent=[25.0], net_profit=[138.75],
            eps=[10.0], eps_yoy=[0.0], eps_qoq=[0.0],
            scrape_timestamp="2025-01-29T13:00:00"  # Different timestamp
        )
        
        rows1 = db.insert_quarterly_data([test_data1])
        rows2 = db.insert_quarterly_data([test_data2])
        
        # Second insert with different timestamp should insert new rows
        # (UNIQUE constraint includes scrape_timestamp)
        self.assertGreater(rows2, 0)
        
        db.close()


if __name__ == '__main__':
    unittest.main()

