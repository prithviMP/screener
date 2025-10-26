#!/usr/bin/env python3
"""
My Companies Configuration
Edit this file to add/remove companies from your scraping list
"""

# Your company list - modify this as needed
MY_COMPANIES = [
    # Banking
    'HDFCBANK',
    'ICICIBANK', 
    'KOTAKBANK',
    'SBIN',
    'AXISBANK',
    
    # IT
    'TCS',
    'INFY',
    'WIPRO',
    'HCLTECH',
    'TECHM',
    
    # Oil & Gas
    'RELIANCE',
    'ONGC',
    'IOC',
    'BPCL',
    'HPCL',
    
    # FMCG
    'HINDUNILVR',
    'ITC',
    'NESTLEIND',
    'DABUR',
    'MARICO',
    
    # Auto
    'MARUTI',
    'TATAMOTORS',
    'M&M',
    'BAJAJ-AUTO',
    'HEROMOTOCO',
    
    # Pharma
    'SUNPHARMA',
    'DRREDDY',
    'CIPLA',
    'DIVISLAB',
    'BIOCON',
    
    # Others
    'BHARTIARTL',
    'ASIANPAINT',
    'TITAN',
    'ULTRACEMCO',
    'POWERGRID'
]

# Configuration
SCRAPING_DELAY = 2  # Seconds between requests (be polite to server)
MAX_RETRIES = 3     # Maximum retry attempts for failed companies
TIMEOUT = 10        # Request timeout in seconds

# Excel settings
EXCEL_FILE = "excel_frontend/QuarterlyDataAutomation.xlsm"
BACKUP_DIR = "backup"
LOG_DIR = "logs"

def get_companies():
    """Get the list of companies to scrape"""
    return MY_COMPANIES

def get_config():
    """Get scraping configuration"""
    return {
        'delay': SCRAPING_DELAY,
        'max_retries': MAX_RETRIES,
        'timeout': TIMEOUT,
        'excel_file': EXCEL_FILE,
        'backup_dir': BACKUP_DIR,
        'log_dir': LOG_DIR
    }

if __name__ == "__main__":
    print("📋 My Companies Configuration")
    print("=" * 40)
    print(f"Total companies: {len(MY_COMPANIES)}")
    print("\nCompanies by sector:")
    
    sectors = {
        'Banking': ['HDFCBANK', 'ICICIBANK', 'KOTAKBANK', 'SBIN', 'AXISBANK'],
        'IT': ['TCS', 'INFY', 'WIPRO', 'HCLTECH', 'TECHM'],
        'Oil & Gas': ['RELIANCE', 'ONGC', 'IOC', 'BPCL', 'HPCL'],
        'FMCG': ['HINDUNILVR', 'ITC', 'NESTLEIND', 'DABUR', 'MARICO'],
        'Auto': ['MARUTI', 'TATAMOTORS', 'M&M', 'BAJAJ-AUTO', 'HEROMOTOCO'],
        'Pharma': ['SUNPHARMA', 'DRREDDY', 'CIPLA', 'DIVISLAB', 'BIOCON'],
        'Others': ['BHARTIARTL', 'ASIANPAINT', 'TITAN', 'ULTRACEMCO', 'POWERGRID']
    }
    
    for sector, companies in sectors.items():
        print(f"\n{sector}:")
        for company in companies:
            if company in MY_COMPANIES:
                print(f"  ✅ {company}")
            else:
                print(f"  ❌ {company}")
    
    print(f"\nTo modify companies:")
    print(f"1. Edit the MY_COMPANIES list in this file")
    print(f"2. Run 'python3 update_excel.py' to update Excel")
