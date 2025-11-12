#!/usr/bin/env python3
"""
Unit Tests for Database Handler
Tests database operations including initialization, insertion, and queries
"""

import unittest
import sys
from pathlib import Path
import os

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from database_handler import ScreenerDatabase


class TestDatabaseHandler(unittest.TestCase):
    """Test cases for ScreenerDatabase class"""
    
    def setUp(self):
        """Set up test database"""
        self.test_db_path = "test_screener_data.db"
        # Remove test database if exists
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)
        self.db = ScreenerDatabase(self.test_db_path)
    
    def tearDown(self):
        """Clean up test database"""
        if self.db:
            self.db.close()
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)
    
    def test_database_initialization(self):
        """Test database is created with correct schema"""
        self.assertIsNotNone(self.db.conn)
        self.assertTrue(os.path.exists(self.test_db_path))
        
        # Check table exists
        cursor = self.db.conn.cursor()
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='quarterly_data'
        """)
        result = cursor.fetchone()
        self.assertIsNotNone(result)
    
    def test_insert_single_record(self):
        """Test inserting a single record"""
        from enhanced_screener_scraper import EnhancedQuarterlyData
        
        # Create test data
        test_data = EnhancedQuarterlyData(
            ticker="TEST",
            company_name="Test Company",
            sector="IT",
            quarters=["Sep-22", "Dec-22"],
            sales=[1000.0, 1100.0],
            sales_yoy=[0.0, 10.0],
            sales_qoq=[0.0, 10.0],
            expenses=[800.0, 850.0],
            operating_profit=[200.0, 250.0],
            opm_percent=[20.0, 22.7],
            other_income=[10.0, 15.0],
            interest=[5.0, 6.0],
            depreciation=[20.0, 22.0],
            profit_before_tax=[185.0, 237.0],
            tax_percent=[25.0, 25.0],
            net_profit=[138.75, 177.75],
            eps=[10.0, 12.0],
            eps_yoy=[0.0, 20.0],
            eps_qoq=[0.0, 20.0],
            scrape_timestamp="2025-01-29T12:00:00"
        )
        
        rows_inserted = self.db.insert_quarterly_data([test_data])
        self.assertGreater(rows_inserted, 0)
        
        # Verify data was inserted
        data = self.db.get_company_data("TEST")
        self.assertGreater(len(data), 0)
        self.assertEqual(data[0]['ticker'], 'TEST')
    
    def test_duplicate_handling(self):
        """Test that duplicates are handled correctly"""
        from enhanced_screener_scraper import EnhancedQuarterlyData
        
        test_data = EnhancedQuarterlyData(
            ticker="DUP",
            company_name="Duplicate Test",
            sector="IT",
            quarters=["Sep-22"],
            sales=[1000.0],
            sales_yoy=[0.0],
            sales_qoq=[0.0],
            expenses=[800.0],
            operating_profit=[200.0],
            opm_percent=[20.0],
            other_income=[10.0],
            interest=[5.0],
            depreciation=[20.0],
            profit_before_tax=[185.0],
            tax_percent=[25.0],
            net_profit=[138.75],
            eps=[10.0],
            eps_yoy=[0.0],
            eps_qoq=[0.0],
            scrape_timestamp="2025-01-29T12:00:00"
        )
        
        # Insert twice
        rows1 = self.db.insert_quarterly_data([test_data])
        rows2 = self.db.insert_quarterly_data([test_data])
        
        # Second insert should return 0 (duplicates ignored)
        self.assertEqual(rows2, 0)
        
        # Verify only one set of data exists
        data = self.db.get_company_data("DUP")
        # Should have data for one quarter with multiple metrics
        self.assertGreater(len(data), 0)
    
    def test_get_company_data(self):
        """Test retrieving company data"""
        from enhanced_screener_scraper import EnhancedQuarterlyData
        
        test_data = EnhancedQuarterlyData(
            ticker="RETRIEVE",
            company_name="Retrieve Test",
            sector="Banking",
            quarters=["Sep-22", "Dec-22"],
            sales=[2000.0, 2100.0],
            sales_yoy=[0.0, 5.0],
            sales_qoq=[0.0, 5.0],
            expenses=[1500.0, 1550.0],
            operating_profit=[500.0, 550.0],
            opm_percent=[25.0, 26.2],
            other_income=[20.0, 25.0],
            interest=[10.0, 12.0],
            depreciation=[40.0, 42.0],
            profit_before_tax=[470.0, 521.0],
            tax_percent=[30.0, 30.0],
            net_profit=[329.0, 364.7],
            eps=[15.0, 16.5],
            eps_yoy=[0.0, 10.0],
            eps_qoq=[0.0, 10.0],
            scrape_timestamp="2025-01-29T12:00:00"
        )
        
        self.db.insert_quarterly_data([test_data])
        
        # Retrieve data
        data = self.db.get_company_data("RETRIEVE")
        self.assertGreater(len(data), 0)
        
        # Verify all records are for RETRIEVE
        for record in data:
            self.assertEqual(record['ticker'], 'RETRIEVE')
    
    def test_get_sector_data(self):
        """Test retrieving sector data"""
        from enhanced_screener_scraper import EnhancedQuarterlyData
        
        # Insert data for multiple sectors
        it_data = EnhancedQuarterlyData(
            ticker="IT1",
            company_name="IT Company 1",
            sector="IT",
            quarters=["Sep-22"],
            sales=[1000.0], sales_yoy=[0.0], sales_qoq=[0.0],
            expenses=[800.0], operating_profit=[200.0], opm_percent=[20.0],
            other_income=[10.0], interest=[5.0], depreciation=[20.0],
            profit_before_tax=[185.0], tax_percent=[25.0], net_profit=[138.75],
            eps=[10.0], eps_yoy=[0.0], eps_qoq=[0.0],
            scrape_timestamp="2025-01-29T12:00:00"
        )
        
        banking_data = EnhancedQuarterlyData(
            ticker="BANK1",
            company_name="Bank Company 1",
            sector="Banking",
            quarters=["Sep-22"],
            sales=[2000.0], sales_yoy=[0.0], sales_qoq=[0.0],
            expenses=[1500.0], operating_profit=[500.0], opm_percent=[25.0],
            other_income=[20.0], interest=[10.0], depreciation=[40.0],
            profit_before_tax=[470.0], tax_percent=[30.0], net_profit=[329.0],
            eps=[15.0], eps_yoy=[0.0], eps_qoq=[0.0],
            scrape_timestamp="2025-01-29T12:00:00"
        )
        
        self.db.insert_quarterly_data([it_data, banking_data])
        
        # Get IT sector data
        it_data_retrieved = self.db.get_sector_data("IT")
        self.assertGreater(len(it_data_retrieved), 0)
        for record in it_data_retrieved:
            self.assertEqual(record['sector'], 'IT')
        
        # Get Banking sector data
        banking_data_retrieved = self.db.get_sector_data("Banking")
        self.assertGreater(len(banking_data_retrieved), 0)
        for record in banking_data_retrieved:
            self.assertEqual(record['sector'], 'Banking')
    
    def test_get_quarter_value(self):
        """Test retrieving specific quarter and metric value"""
        from enhanced_screener_scraper import EnhancedQuarterlyData
        
        test_data = EnhancedQuarterlyData(
            ticker="VALUE",
            company_name="Value Test",
            sector="IT",
            quarters=["Sep-22"],
            sales=[5000.0],
            sales_yoy=[0.0],
            sales_qoq=[0.0],
            expenses=[4000.0],
            operating_profit=[1000.0],
            opm_percent=[20.0],
            other_income=[50.0],
            interest=[25.0],
            depreciation=[100.0],
            profit_before_tax=[925.0],
            tax_percent=[25.0],
            net_profit=[693.75],
            eps=[50.0],
            eps_yoy=[0.0],
            eps_qoq=[0.0],
            scrape_timestamp="2025-01-29T12:00:00"
        )
        
        self.db.insert_quarterly_data([test_data])
        
        # Get specific value
        value = self.db.get_quarter_value("VALUE", "Sep-22", "Sales")
        self.assertEqual(value, 5000.0)
        
        # Get non-existent value
        value = self.db.get_quarter_value("VALUE", "Dec-22", "Sales")
        self.assertIsNone(value)
    
    def test_create_views(self):
        """Test database view creation"""
        self.db.create_views()
        
        # Check views exist
        cursor = self.db.conn.cursor()
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='view'
        """)
        views = [row[0] for row in cursor.fetchall()]
        
        self.assertIn('view_facts_queries', views)
        self.assertIn('view_sector_data', views)
        self.assertIn('view_company_metrics', views)
    
    def test_get_sector_all_companies(self):
        """Test getting all companies in a sector"""
        from enhanced_screener_scraper import EnhancedQuarterlyData
        
        # Insert multiple companies in IT sector
        companies = ["IT1", "IT2", "IT3"]
        test_data_list = []
        
        for ticker in companies:
            test_data = EnhancedQuarterlyData(
                ticker=ticker,
                company_name=f"{ticker} Company",
                sector="IT",
                quarters=["Sep-22"],
                sales=[1000.0], sales_yoy=[0.0], sales_qoq=[0.0],
                expenses=[800.0], operating_profit=[200.0], opm_percent=[20.0],
                other_income=[10.0], interest=[5.0], depreciation=[20.0],
                profit_before_tax=[185.0], tax_percent=[25.0], net_profit=[138.75],
                eps=[10.0], eps_yoy=[0.0], eps_qoq=[0.0],
                scrape_timestamp="2025-01-29T12:00:00"
            )
            test_data_list.append(test_data)
        
        self.db.insert_quarterly_data(test_data_list)
        
        # Get all IT companies
        it_companies = self.db.get_sector_all_companies("IT")
        self.assertEqual(len(it_companies), 3)
        self.assertIn('IT1', it_companies)
        self.assertIn('IT2', it_companies)
        self.assertIn('IT3', it_companies)


if __name__ == '__main__':
    unittest.main()

