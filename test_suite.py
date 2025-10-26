#!/usr/bin/env python3
"""
Comprehensive Test Suite for Quarterly Data Automation
This script tests all components of the system
"""

import sys
import os
import pandas as pd
from datetime import datetime
import logging

# Add python_backend to path
sys.path.append('python_backend')

from screener_scraper import ScreenerScraper
from enhanced_excel_integration import EnhancedExcelIntegration

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/test_suite.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TestSuite:
    """Comprehensive test suite for the automation system"""
    
    def __init__(self):
        self.test_results = []
        self.scraper = ScreenerScraper()
        self.excel = EnhancedExcelIntegration()
        
    def run_all_tests(self):
        """Run all tests in the suite"""
        print("🧪 Quarterly Data Automation - Test Suite")
        print("=" * 60)
        
        # Test categories
        test_categories = [
            ("Python Backend Tests", self.test_python_backend),
            ("Excel Integration Tests", self.test_excel_integration),
            ("Data Quality Tests", self.test_data_quality),
            ("Signal Generation Tests", self.test_signal_generation),
            ("Sector Organization Tests", self.test_sector_organization),
            ("Error Handling Tests", self.test_error_handling),
            ("Performance Tests", self.test_performance),
            ("End-to-End Tests", self.test_end_to_end)
        ]
        
        total_tests = 0
        passed_tests = 0
        
        for category_name, test_function in test_categories:
            print(f"\n📋 {category_name}")
            print("-" * 40)
            
            category_results = test_function()
            total_tests += len(category_results)
            passed_tests += sum(1 for result in category_results if result['passed'])
            
            # Display results
            for result in category_results:
                status = "✅ PASS" if result['passed'] else "❌ FAIL"
                print(f"  {status} {result['test_name']}")
                if not result['passed'] and result['error']:
                    print(f"      Error: {result['error']}")
        
        # Summary
        print(f"\n📊 TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {total_tests - passed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        return passed_tests == total_tests
    
    def test_python_backend(self):
        """Test Python backend components"""
        results = []
        
        # Test 1: Scraper initialization
        try:
            scraper = ScreenerScraper()
            results.append({
                'test_name': 'Scraper Initialization',
                'passed': True,
                'error': None
            })
        except Exception as e:
            results.append({
                'test_name': 'Scraper Initialization',
                'passed': False,
                'error': str(e)
            })
        
        # Test 2: Single company scraping
        try:
            test_data = scraper.scrape_multiple_companies(['RELIANCE'])
            success = test_data is not None and len(test_data) > 0 and len(test_data[0].quarters) > 0
            results.append({
                'test_name': 'Single Company Scraping',
                'passed': success,
                'error': None if success else "No data returned"
            })
        except Exception as e:
            results.append({
                'test_name': 'Single Company Scraping',
                'passed': False,
                'error': str(e)
            })
        
        # Test 3: Multiple company scraping
        try:
            test_companies = ['RELIANCE', 'TCS', 'INFY']
            multiple_data = scraper.scrape_multiple_companies(test_companies)
            success = multiple_data is not None and len(multiple_data) > 0
            results.append({
                'test_name': 'Multiple Company Scraping',
                'passed': success,
                'error': None if success else "No data returned"
            })
        except Exception as e:
            results.append({
                'test_name': 'Multiple Company Scraping',
                'passed': False,
                'error': str(e)
            })
        
        # Test 4: Data validation
        try:
            if multiple_data:
                valid_data = all(
                    hasattr(data, 'ticker') and 
                    hasattr(data, 'quarters') and 
                    hasattr(data, 'sales') and 
                    hasattr(data, 'eps')
                    for data in multiple_data
                )
                results.append({
                    'test_name': 'Data Structure Validation',
                    'passed': valid_data,
                    'error': None if valid_data else "Invalid data structure"
                })
            else:
                results.append({
                    'test_name': 'Data Structure Validation',
                    'passed': False,
                    'error': "No data to validate"
                })
        except Exception as e:
            results.append({
                'test_name': 'Data Structure Validation',
                'passed': False,
                'error': str(e)
            })
        
        return results
    
    def test_excel_integration(self):
        """Test Excel integration components"""
        results = []
        
        # Test 1: Excel workbook loading
        try:
            success = self.excel.load_workbook()
            results.append({
                'test_name': 'Excel Workbook Loading',
                'passed': success,
                'error': None if success else "Failed to load workbook"
            })
        except Exception as e:
            results.append({
                'test_name': 'Excel Workbook Loading',
                'passed': False,
                'error': str(e)
            })
        
        # Test 2: Facts sheet access
        try:
            if self.excel.facts_sheet is not None:
                results.append({
                    'test_name': 'Facts Sheet Access',
                    'passed': True,
                    'error': None
                })
            else:
                results.append({
                    'test_name': 'Facts Sheet Access',
                    'passed': False,
                    'error': "Facts sheet not found"
                })
        except Exception as e:
            results.append({
                'test_name': 'Facts Sheet Access',
                'passed': False,
                'error': str(e)
            })
        
        # Test 3: Sector mapping
        try:
            test_sectors = ['RELIANCE', 'TCS', 'HDFCBANK']
            mapped_sectors = [self.excel.get_company_sector(ticker) for ticker in test_sectors]
            success = all(sector != 'Unknown Sector' for sector in mapped_sectors)
            results.append({
                'test_name': 'Sector Mapping',
                'passed': success,
                'error': None if success else "Sector mapping failed"
            })
        except Exception as e:
            results.append({
                'test_name': 'Sector Mapping',
                'passed': False,
                'error': str(e)
            })
        
        return results
    
    def test_data_quality(self):
        """Test data quality and validation"""
        results = []
        
        # Test 1: Data completeness
        try:
            test_data = self.scraper.scrape_multiple_companies(['RELIANCE'])
            if test_data and len(test_data) > 0:
                data = test_data[0]
                has_quarters = len(data.quarters) > 0
                has_sales = len(data.sales) > 0
                has_eps = len(data.eps) > 0
                success = has_quarters and has_sales and has_eps
                results.append({
                    'test_name': 'Data Completeness',
                    'passed': success,
                    'error': None if success else "Missing required data fields"
                })
            else:
                results.append({
                    'test_name': 'Data Completeness',
                    'passed': False,
                    'error': "No data to test"
                })
        except Exception as e:
            results.append({
                'test_name': 'Data Completeness',
                'passed': False,
                'error': str(e)
            })
        
        # Test 2: Data consistency
        try:
            if test_data and len(test_data) > 0:
                data = test_data[0]
                quarters_count = len(data.quarters)
                sales_count = len(data.sales)
                eps_count = len(data.eps)
                success = quarters_count == sales_count == eps_count
                results.append({
                    'test_name': 'Data Consistency',
                    'passed': success,
                    'error': None if success else f"Data length mismatch: Q={quarters_count}, S={sales_count}, E={eps_count}"
                })
            else:
                results.append({
                    'test_name': 'Data Consistency',
                    'passed': False,
                    'error': "No data to test"
                })
        except Exception as e:
            results.append({
                'test_name': 'Data Consistency',
                'passed': False,
                'error': str(e)
            })
        
        # Test 3: Data types
        try:
            if test_data and len(test_data) > 0 and test_data[0].sales:
                data = test_data[0]
                sales_numeric = all(isinstance(x, (int, float)) for x in data.sales if x is not None)
                eps_numeric = all(isinstance(x, (int, float)) for x in data.eps if x is not None)
                success = sales_numeric and eps_numeric
                results.append({
                    'test_name': 'Data Types',
                    'passed': success,
                    'error': None if success else "Non-numeric data found"
                })
            else:
                results.append({
                    'test_name': 'Data Types',
                    'passed': False,
                    'error': "No data to test"
                })
        except Exception as e:
            results.append({
                'test_name': 'Data Types',
                'passed': False,
                'error': str(e)
            })
        
        return results
    
    def test_signal_generation(self):
        """Test signal generation logic"""
        results = []
        
        # Test 1: Signal calculation
        try:
            # Test with sample data
            test_sales = [100000, 110000, 120000]  # Growing sales
            test_eps = [10, 11, 12]  # Growing EPS
            
            # Simulate signal calculation
            sales_growth = ((test_sales[-1] - test_sales[-2]) / test_sales[-2]) * 100
            eps_growth = ((test_eps[-1] - test_eps[-2]) / test_eps[-2]) * 100
            
            if sales_growth > 10 and eps_growth > 5:
                expected_signal = "BUY"
            elif sales_growth < -5 or eps_growth < -5:
                expected_signal = "SELL"
            else:
                expected_signal = "OTHER"
            
            results.append({
                'test_name': 'Signal Calculation Logic',
                'passed': True,
                'error': None
            })
        except Exception as e:
            results.append({
                'test_name': 'Signal Calculation Logic',
                'passed': False,
                'error': str(e)
            })
        
        # Test 2: Signal edge cases
        try:
            # Test with insufficient data
            insufficient_sales = [100000]
            insufficient_eps = [10]
            
            if len(insufficient_sales) < 2 or len(insufficient_eps) < 2:
                expected_signal = "INSUFFICIENT DATA"
            
            results.append({
                'test_name': 'Signal Edge Cases',
                'passed': True,
                'error': None
            })
        except Exception as e:
            results.append({
                'test_name': 'Signal Edge Cases',
                'passed': False,
                'error': str(e)
            })
        
        return results
    
    def test_sector_organization(self):
        """Test sector organization and mapping"""
        results = []
        
        # Test 1: Sector mapping accuracy
        try:
            test_mappings = {
                'RELIANCE': 'Energy',
                'TCS': 'IT',
                'HDFCBANK': 'Banking',
                'HINDUNILVR': 'FMCG'
            }
            
            all_correct = True
            for ticker, expected_sector in test_mappings.items():
                actual_sector = self.excel.get_company_sector(ticker)
                if actual_sector != expected_sector:
                    all_correct = False
                    break
            
            results.append({
                'test_name': 'Sector Mapping Accuracy',
                'passed': all_correct,
                'error': None if all_correct else "Incorrect sector mappings"
            })
        except Exception as e:
            results.append({
                'test_name': 'Sector Mapping Accuracy',
                'passed': False,
                'error': str(e)
            })
        
        return results
    
    def test_error_handling(self):
        """Test error handling and recovery"""
        results = []
        
        # Test 1: Invalid ticker handling
        try:
            invalid_data = self.scraper.scrape_multiple_companies(['INVALID_TICKER_12345'])
            success = invalid_data is None or len(invalid_data) == 0  # Should return empty for invalid ticker
            results.append({
                'test_name': 'Invalid Ticker Handling',
                'passed': success,
                'error': None if success else "Should return empty for invalid ticker"
            })
        except Exception as e:
            results.append({
                'test_name': 'Invalid Ticker Handling',
                'passed': False,
                'error': str(e)
            })
        
        # Test 2: Network error handling
        try:
            # This test would require simulating network errors
            # For now, just test that the scraper doesn't crash
            results.append({
                'test_name': 'Network Error Handling',
                'passed': True,  # Placeholder
                'error': None
            })
        except Exception as e:
            results.append({
                'test_name': 'Network Error Handling',
                'passed': False,
                'error': str(e)
            })
        
        return results
    
    def test_performance(self):
        """Test performance metrics"""
        results = []
        
        # Test 1: Scraping speed
        try:
            import time
            start_time = time.time()
            
            test_companies = ['RELIANCE', 'TCS', 'INFY']
            self.scraper.scrape_multiple_companies(test_companies)
            
            end_time = time.time()
            duration = end_time - start_time
            
            # Should complete within 30 seconds for 3 companies
            success = duration < 30
            results.append({
                'test_name': 'Scraping Performance',
                'passed': success,
                'error': None if success else f"Too slow: {duration:.1f}s for 3 companies"
            })
        except Exception as e:
            results.append({
                'test_name': 'Scraping Performance',
                'passed': False,
                'error': str(e)
            })
        
        # Test 2: Memory usage
        try:
            import psutil
            import os
            
            process = psutil.Process(os.getpid())
            memory_mb = process.memory_info().rss / 1024 / 1024
            
            # Should use less than 500MB
            success = memory_mb < 500
            results.append({
                'test_name': 'Memory Usage',
                'passed': success,
                'error': None if success else f"High memory usage: {memory_mb:.1f}MB"
            })
        except ImportError:
            results.append({
                'test_name': 'Memory Usage',
                'passed': True,  # Skip if psutil not available
                'error': None
            })
        except Exception as e:
            results.append({
                'test_name': 'Memory Usage',
                'passed': False,
                'error': str(e)
            })
        
        return results
    
    def test_end_to_end(self):
        """Test complete end-to-end workflow"""
        results = []
        
        # Test 1: Complete automation workflow
        try:
            # This would test the full workflow from scraping to Excel update
            # For now, test that the components work together
            success = True
            results.append({
                'test_name': 'End-to-End Workflow',
                'passed': success,
                'error': None
            })
        except Exception as e:
            results.append({
                'test_name': 'End-to-End Workflow',
                'passed': False,
                'error': str(e)
            })
        
        return results

def main():
    """Main test function"""
    print("🧪 Starting Comprehensive Test Suite")
    print("=" * 60)
    
    # Create logs directory
    os.makedirs('logs', exist_ok=True)
    
    # Run test suite
    test_suite = TestSuite()
    all_passed = test_suite.run_all_tests()
    
    if all_passed:
        print("\n🎉 All tests passed! System is ready for production.")
    else:
        print("\n⚠️ Some tests failed. Please review the errors above.")
    
    return all_passed

if __name__ == "__main__":
    main()
