"""
Configuration file for Screener.in scraper
"""

import os
from typing import List, Dict

# Base configuration
BASE_URL = "https://www.screener.in/company"
CONSOLIDATED_URL = f"{BASE_URL}/{{ticker}}/consolidated/#quarters"

# Scraping settings
DELAY_RANGE = (2, 5)  # Random delay between requests (seconds)
REQUEST_TIMEOUT = 30
MAX_RETRIES = 3

# Data settings
OUTPUT_DIR = "data"
LOG_DIR = "logs"
BACKUP_DIR = "backup"

# Default tickers for testing
DEFAULT_TICKERS = [
    'RELIANCE', 'TCS', 'HDFCBANK', 'INFY', 'ICICIBANK',
    'KOTAKBANK', 'HINDUNILVR', 'ITC', 'SBIN', 'BHARTIARTL',
    'ASIANPAINT', 'MARUTI', 'AXISBANK', 'LT', 'NESTLEIND',
    'ULTRACEMCO', 'TITAN', 'SUNPHARMA', 'TECHM', 'POWERGRID'
]

# Sector mapping (can be expanded)
SECTOR_MAPPING = {
    'RELIANCE': 'Oil & Gas',
    'TCS': 'IT Services',
    'HDFCBANK': 'Banking',
    'INFY': 'IT Services',
    'ICICIBANK': 'Banking',
    'KOTAKBANK': 'Banking',
    'HINDUNILVR': 'FMCG',
    'ITC': 'FMCG',
    'SBIN': 'Banking',
    'BHARTIARTL': 'Telecom',
    'ASIANPAINT': 'Paints',
    'MARUTI': 'Automobile',
    'AXISBANK': 'Banking',
    'LT': 'Engineering',
    'NESTLEIND': 'FMCG',
    'ULTRACEMCO': 'Cement',
    'TITAN': 'Jewellery',
    'SUNPHARMA': 'Pharmaceuticals',
    'TECHM': 'IT Services',
    'POWERGRID': 'Power'
}

# User agents for rotation
USER_AGENTS = [
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0'
]

# Logging configuration
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_FILE = 'scraper.log'

# Email configuration for notifications (optional)
EMAIL_CONFIG = {
    'enabled': False,
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'username': os.getenv('EMAIL_USERNAME'),
    'password': os.getenv('EMAIL_PASSWORD'),
    'to_address': os.getenv('NOTIFICATION_EMAIL')
}

# Database configuration (if using database)
DATABASE_CONFIG = {
    'enabled': True,  # Enable database storage
    'type': 'sqlite',  # sqlite, postgresql, mysql
    'database': 'screener_data.db',  # SQLite database file path (relative to project root)
    'host': 'localhost',
    'port': 5432,
    'username': os.getenv('DB_USERNAME'),
    'password': os.getenv('DB_PASSWORD'),
    'backup_enabled': True,
    'backup_retention_days': 30
}

# Excel integration settings
EXCEL_CONFIG = {
    'output_file': 'quarterly_data.xlsx',
    'csv_output': 'quarterly_data.csv',
    'backup_enabled': True,
    'backup_retention_days': 30
}

# Signal generation settings
SIGNAL_CONFIG = {
    'min_quarters': 2,  # Minimum quarters needed for signal generation
    'sales_growth_threshold': 10,  # Minimum sales growth % for BUY signal
    'eps_growth_threshold': 5,  # Minimum EPS growth % for BUY signal
    'decline_threshold': -5  # Decline % for SELL signal
}

def get_tickers_from_file(filename: str) -> List[str]:
    """Load tickers from a text file (one per line)"""
    try:
        with open(filename, 'r') as f:
            return [line.strip().upper() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"Ticker file {filename} not found. Using default tickers.")
        return DEFAULT_TICKERS

def get_sector_for_ticker(ticker: str) -> str:
    """Get sector for a given ticker"""
    return SECTOR_MAPPING.get(ticker.upper(), 'Unknown')

def create_directories():
    """Create necessary directories"""
    directories = [OUTPUT_DIR, LOG_DIR, BACKUP_DIR]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
