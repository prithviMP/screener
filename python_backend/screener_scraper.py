#!/usr/bin/env python3
"""
Screener.in Web Scraper for Quarterly Financial Data
Extracts Sales, EPS, and Net Profit data for stock analysis
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import json
import os

# Configure logging
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class QuarterlyData:
    """Data class for quarterly financial information"""
    ticker: str
    company_name: str
    sector: str
    quarters: List[str]
    sales: List[float]
    eps: List[float]
    net_profit: List[float]
    scrape_timestamp: str

class ScreenerScraper:
    """Main scraper class for Screener.in data extraction"""
    
    def __init__(self, delay_range: Tuple[int, int] = (2, 5)):
        self.delay_range = delay_range
        self.session = requests.Session()
        self.setup_session()
        
    def setup_session(self):
        """Configure session with headers and user agent"""
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
    def random_delay(self):
        """Add random delay to avoid rate limiting"""
        delay = random.uniform(*self.delay_range)
        time.sleep(delay)
        
    def get_company_data(self, ticker: str) -> Optional[QuarterlyData]:
        """
        Scrape quarterly data for a specific company
        
        Args:
            ticker: Stock ticker symbol (e.g., 'RELIANCE')
            
        Returns:
            QuarterlyData object or None if scraping fails
        """
        url = f"https://www.screener.in/company/{ticker}/consolidated/#quarters"
        
        try:
            logger.info(f"Scraping data for {ticker}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract company name and sector
            company_name = self._extract_company_name(soup)
            sector = self._extract_sector(soup)
            
            # Extract quarterly data
            quarterly_data = self._extract_quarterly_data(soup, ticker)
            
            if quarterly_data:
                return QuarterlyData(
                    ticker=ticker,
                    company_name=company_name,
                    sector=sector,
                    quarters=quarterly_data['quarters'],
                    sales=quarterly_data['sales'],
                    eps=quarterly_data['eps'],
                    net_profit=quarterly_data['net_profit'],
                    scrape_timestamp=datetime.now().isoformat()
                )
            else:
                logger.warning(f"No quarterly data found for {ticker}")
                return None
                
        except requests.RequestException as e:
            logger.error(f"Request failed for {ticker}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error scraping {ticker}: {e}")
            return None
        finally:
            self.random_delay()
    
    def _extract_company_name(self, soup: BeautifulSoup) -> str:
        """Extract company name from the page"""
        try:
            # Look for company name in various possible locations
            name_selectors = [
                'h1',
                '.company-name',
                '[data-testid="company-name"]',
                'title'
            ]
            
            for selector in name_selectors:
                element = soup.select_one(selector)
                if element and element.get_text(strip=True):
                    name = element.get_text(strip=True)
                    # Clean up the name (remove extra text)
                    if 'share price' in name.lower():
                        name = name.split('share price')[0].strip()
                    return name
            
            return "Unknown Company"
        except Exception as e:
            logger.warning(f"Could not extract company name: {e}")
            return "Unknown Company"
    
    def _extract_sector(self, soup: BeautifulSoup) -> str:
        """Extract sector information from the page"""
        try:
            # Look for sector information
            sector_selectors = [
                '.sector',
                '[data-testid="sector"]',
                'text*="Sector"',
                'text*="Industry"'
            ]
            
            for selector in sector_selectors:
                element = soup.select_one(selector)
                if element and element.get_text(strip=True):
                    return element.get_text(strip=True)
            
            return "Unknown Sector"
        except Exception as e:
            logger.warning(f"Could not extract sector: {e}")
            return "Unknown Sector"
    
    def _extract_quarterly_data(self, soup: BeautifulSoup, ticker: str) -> Optional[Dict]:
        """Extract quarterly financial data from the page"""
        try:
            # Find the quarterly results table
            tables = soup.find_all('table')
            quarterly_table = None
            
            for table in tables:
                table_text = table.get_text()
                if ('Sales' in table_text and 'EPS' in table_text and 
                    ('Sep 2022' in table_text or 'Mar 2023' in table_text)):
                    quarterly_table = table
                    break
            
            if not quarterly_table:
                logger.warning(f"No quarterly table found for {ticker}")
                return None
            
            # Extract quarter headers
            quarters = self._extract_quarters(quarterly_table)
            
            # Extract financial data
            sales = self._extract_financial_data(quarterly_table, 'Sales')
            eps = self._extract_financial_data(quarterly_table, 'EPS in Rs')
            net_profit = self._extract_financial_data(quarterly_table, 'Net Profit')
            
            if not quarters or not sales:
                logger.warning(f"Insufficient data extracted for {ticker}")
                return None
            
            return {
                'quarters': quarters,
                'sales': sales,
                'eps': eps,
                'net_profit': net_profit
            }
            
        except Exception as e:
            logger.error(f"Error extracting quarterly data for {ticker}: {e}")
            return None
    
    def _extract_quarters(self, table) -> List[str]:
        """Extract quarter headers from the table"""
        quarters = []
        try:
            # Look for quarter headers in th or td elements
            headers = table.find_all(['th', 'td'])
            for header in headers:
                text = header.get_text(strip=True)
                if text and ('Sep' in text or 'Dec' in text or 'Mar' in text or 'Jun' in text) and '20' in text:
                    quarters.append(text)
            
            # Remove duplicates while preserving order
            quarters = list(dict.fromkeys(quarters))
            return quarters
        except Exception as e:
            logger.warning(f"Error extracting quarters: {e}")
            return []
    
    def _extract_financial_data(self, table, metric_name: str) -> List[float]:
        """Extract financial data for a specific metric"""
        try:
            # Find the row containing the metric
            rows = table.find_all('tr')
            target_row = None
            
            for row in rows:
                row_text = row.get_text()
                if metric_name in row_text and ('+' in row_text or 'Rs' in row_text):
                    target_row = row
                    break
            
            if not target_row:
                logger.warning(f"Could not find row for {metric_name}")
                return []
            
            # Extract numeric values from the row
            cells = target_row.find_all('td')
            values = []
            
            for cell in cells:
                text = cell.get_text(strip=True)
                # Try to convert to float, handling commas
                try:
                    if text and text.replace(',', '').replace('.', '').isdigit():
                        value = float(text.replace(',', ''))
                        values.append(value)
                except ValueError:
                    continue
            
            return values
            
        except Exception as e:
            logger.warning(f"Error extracting {metric_name}: {e}")
            return []
    
    def scrape_multiple_companies(self, tickers: List[str]) -> List[QuarterlyData]:
        """
        Scrape data for multiple companies
        
        Args:
            tickers: List of stock ticker symbols
            
        Returns:
            List of QuarterlyData objects
        """
        results = []
        
        for i, ticker in enumerate(tickers, 1):
            logger.info(f"Scraping {ticker} ({i}/{len(tickers)})")
            
            data = self.get_company_data(ticker)
            if data:
                results.append(data)
                logger.info(f"Successfully scraped {ticker}")
            else:
                logger.error(f"Failed to scrape {ticker}")
        
        return results
    
    def save_to_csv(self, data_list: List[QuarterlyData], filename: str = None):
        """Save scraped data to CSV file"""
        if not data_list:
            logger.warning("No data to save")
            return
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"quarterly_data_{timestamp}.csv"
        
        # Convert to DataFrame
        rows = []
        for data in data_list:
            for i, quarter in enumerate(data.quarters):
                row = {
                    'ticker': data.ticker,
                    'company_name': data.company_name,
                    'sector': data.sector,
                    'quarter': quarter,
                    'sales': data.sales[i] if i < len(data.sales) else None,
                    'eps': data.eps[i] if i < len(data.eps) else None,
                    'net_profit': data.net_profit[i] if i < len(data.net_profit) else None,
                    'scrape_timestamp': data.scrape_timestamp
                }
                rows.append(row)
        
        df = pd.DataFrame(rows)
        df.to_csv(filename, index=False)
        logger.info(f"Data saved to {filename}")
        
        return filename

def main():
    """Main function for testing the scraper"""
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)
    
    # Initialize scraper
    scraper = ScreenerScraper()
    
    # Test with a few companies
    test_tickers = ['RELIANCE', 'TCS', 'HDFCBANK', 'INFY']
    
    logger.info("Starting scraper test...")
    results = scraper.scrape_multiple_companies(test_tickers)
    
    if results:
        logger.info(f"Successfully scraped {len(results)} companies")
        scraper.save_to_csv(results)
        
        # Print summary
        for data in results:
            print(f"\n{data.ticker} ({data.company_name})")
            print(f"Sector: {data.sector}")
            print(f"Quarters: {len(data.quarters)}")
            print(f"Latest Sales: {data.sales[-1] if data.sales else 'N/A'}")
            print(f"Latest EPS: {data.eps[-1] if data.eps else 'N/A'}")
    else:
        logger.error("No data scraped")

if __name__ == "__main__":
    main()
