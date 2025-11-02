#!/usr/bin/env python3
"""
Test Client Integration
Tests the client workbook integration with sample data
"""

import sys
from pathlib import Path

# Add python_backend to path
sys.path.append(str(Path(__file__).parent / 'python_backend'))

from client_workbook_handler import ClientWorkbookHandler
from screener_scraper import QuarterlyData
from datetime import datetime
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_sample_data():
    """Create sample quarterly data for testing"""
    
    # Sample SWIGGY data (FMCG sector)
    swiggy_data = QuarterlyData(
        ticker="SWIGGY",
        company_name="Swiggy Limited",
        sector="FMCG",
        quarters=["Dec-21", "Mar-22", "Jun-22", "Sep-22", "Dec-22", "Mar-23", "Jun-23", "Sep-23"],
        sales=[12000, 13500, 15000, 16200, 18000, 19500, 21000, 22500],
        eps=[0, 0, 0, 0, 0, 0, 0, 0],  # Swiggy typically has no EPS (losses)
        net_profit=[-2000, -1800, -1500, -1200, -1000, -800, -600, -400],
        scrape_timestamp=datetime.now().isoformat()
    )
    
    # Sample TCS data (IT sector)
    tcs_data = QuarterlyData(
        ticker="TCS",
        company_name="Tata Consultancy Services",
        sector="IT",
        quarters=["Dec-21", "Mar-22", "Jun-22", "Sep-22", "Dec-22", "Mar-23", "Jun-23", "Sep-23"],
        sales=[50000, 52000, 54000, 56000, 58000, 60000, 62000, 64000],
        eps=[35, 37, 39, 41, 43, 45, 47, 49],
        net_profit=[9000, 9500, 10000, 10500, 11000, 11500, 12000, 12500],
        scrape_timestamp=datetime.now().isoformat()
    )
    
    # Sample RELIANCE data (Energy sector)
    reliance_data = QuarterlyData(
        ticker="RELIANCE",
        company_name="Reliance Industries Limited",
        sector="Energy",
        quarters=["Dec-21", "Mar-22", "Jun-22", "Sep-22", "Dec-22", "Mar-23", "Jun-23", "Sep-23"],
        sales=[180000, 185000, 190000, 195000, 200000, 205000, 210000, 215000],
        eps=[65, 68, 70, 72, 75, 78, 80, 82],
        net_profit=[15000, 15500, 16000, 16500, 17000, 17500, 18000, 18500],
        scrape_timestamp=datetime.now().isoformat()
    )
    
    return [swiggy_data, tcs_data, reliance_data]

def test_client_integration():
    """Test the client workbook integration"""
    
    print("Testing Client Workbook Integration")
    print("=" * 50)
    
    # Check if client workbook exists
    client_workbook_path = Path("excel_frontend/MYBINIYOGEXCEL.xlsm")
    
    if not client_workbook_path.exists():
        print("Client workbook not found!")
        print(f"Please ensure {client_workbook_path} exists")
        return False
    
    try:
        # Create sample data
        print("Creating sample data...")
        sample_data = create_sample_data()
        print(f"Created {len(sample_data)} sample companies")
        
        # Initialize client handler
        print("Connecting to client workbook...")
        client_handler = ClientWorkbookHandler(str(client_workbook_path))
        
        # Test the integration
        print("Processing sample data...")
        success = client_handler.process_scraped_data(sample_data)
        
        if success:
            print("Client integration test completed successfully!")
            print()
            print("What was updated:")
            print("• Facts_Queries sheet - Raw quarterly data")
            print("• FMCG sheet - SWIGGY data with quarterly structure")
            print("• IT sheet - TCS data with quarterly structure") 
            print("• Energy sheet - RELIANCE data with quarterly structure")
            print("• ALL SIGNALS sheet - BUY/SELL segregation")
            print()
            print("Next steps:")
            print("1. Open your Excel workbook")
            print("2. Check the new/updated sheets")
            print("3. Verify the quarterly data format matches your existing sheets")
            print("4. Test adding real tickers via Config_Tickers sheet")
            
            return True
        else:
            print("Client integration test failed!")
            return False
            
    except Exception as e:
        print(f"Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function"""
    
    print("Client Workbook Integration Test")
    print("This will test the integration with sample data")
    print()
    
    # Run the test
    success = test_client_integration()
    
    if success:
        print("\nTest completed successfully!")
        print("Your client workbook integration is ready!")
    else:
        print("\nTest failed!")
        print("Please check the error messages above")

if __name__ == "__main__":
    main()
