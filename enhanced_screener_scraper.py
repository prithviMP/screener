#!/usr/bin/env python3
"""
Enhanced Screener.in Web Scraper for Quarterly Financial Data
Updated to match exact TCS format and client Excel structure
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
import re

# Configure logging
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/enhanced_scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class EnhancedQuarterlyData:
    """Enhanced data class for quarterly financial information matching client format"""
    ticker: str
    company_name: str
    sector: str
    quarters: List[str]  # ['Sep 2022', 'Dec 2022', 'Mar 2023', ...]
    sales: List[float]   # Sales figures in crores
    sales_yoy: List[float]  # Sales YoY growth %
    sales_qoq: List[float]  # Sales QoQ growth %
    expenses: List[float]  # Expenses figures in crores
    operating_profit: List[float]  # Operating profit figures
    opm_percent: List[float]  # OPM % figures
    financing_profit: List[float]  # Financing profit (for banks/financial institutions)
    financing_margin_percent: List[float]  # Financing Margin % (for banks/financial institutions)
    other_income: List[float]  # Other income figures
    interest: List[float]  # Interest figures
    depreciation: List[float]  # Depreciation figures
    profit_before_tax: List[float]  # Profit before tax figures
    tax_percent: List[float]  # Tax % figures
    net_profit: List[float]  # Net profit figures
    eps: List[float]     # EPS in Rs
    eps_yoy: List[float]  # EPS YoY growth %
    eps_qoq: List[float]  # EPS QoQ growth %
    gross_npa_percent: List[float]  # Gross NPA % (for banks)
    scrape_timestamp: str

class EnhancedScreenerScraper:
    """Enhanced scraper class for Screener.in data extraction"""
    
    def __init__(self, delay_range: Tuple[int, int] = (2, 5)):
        self.delay_range = delay_range
        self.session = requests.Session()
        self.setup_session()
        
    def setup_session(self):
        """Configure session with headers and user agent"""
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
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
        
    def get_company_data(self, ticker: str, sector_override: Optional[str] = None) -> Optional[EnhancedQuarterlyData]:
        """
        Scrape quarterly data for a specific company in TCS format

        Args:
            ticker: Stock ticker symbol (e.g., 'TCS', 'RELIANCE')
            sector_override: Override sector determination (optional)

        Returns:
            EnhancedQuarterlyData object or None if scraping fails
        """
        url = f"https://www.screener.in/company/{ticker}/consolidated/#quarters"
        
        try:
            logger.info(f"Scraping enhanced data for {ticker}")
            self.random_delay()
            
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract company name and sector
            company_name = self._extract_company_name(soup)
            sector = sector_override if sector_override else self._extract_sector(soup, ticker)
            
            # Extract quarterly data in TCS format
            quarterly_data = self._extract_enhanced_quarterly_data(soup, ticker)
            
            if quarterly_data:
                # Debug log of extracted metrics (first 5 values)
                try:
                    debug_keys = [
                        'sales','sales_yoy','sales_qoq','expenses','operating_profit','opm_percent',
                        'other_income','interest','depreciation','profit_before_tax','tax_percent',
                        'net_profit','eps','eps_yoy','eps_qoq'
                    ]
                    for key in debug_keys:
                        vals = quarterly_data.get(key, [])
                        logger.info(f"SCRAPE DEBUG {ticker} {key}: {vals[:5]}")
                except Exception:
                    pass

                return EnhancedQuarterlyData(
                    ticker=ticker,
                    company_name=company_name,
                    sector=sector,
                    quarters=quarterly_data['quarters'],
                    sales=quarterly_data['sales'],
                    sales_yoy=quarterly_data['sales_yoy'],
                    sales_qoq=quarterly_data['sales_qoq'],
                    expenses=quarterly_data['expenses'],
                    operating_profit=quarterly_data['operating_profit'],
                    opm_percent=quarterly_data['opm_percent'],
                    financing_profit=quarterly_data.get('financing_profit', [0.0] * len(quarterly_data['quarters'])),
                    financing_margin_percent=quarterly_data.get('financing_margin_percent', [0.0] * len(quarterly_data['quarters'])),
                    other_income=quarterly_data['other_income'],
                    interest=quarterly_data['interest'],
                    depreciation=quarterly_data['depreciation'],
                    profit_before_tax=quarterly_data['profit_before_tax'],
                    tax_percent=quarterly_data['tax_percent'],
                    net_profit=quarterly_data['net_profit'],
                    eps=quarterly_data['eps'],
                    eps_yoy=quarterly_data['eps_yoy'],
                    eps_qoq=quarterly_data['eps_qoq'],
                    gross_npa_percent=quarterly_data.get('gross_npa_percent', [0.0] * len(quarterly_data['quarters'])),
                    scrape_timestamp=datetime.now().isoformat()
                )
            
            return None
            
        except Exception as e:
            logger.error(f"Error scraping data for {ticker}: {e}")
            return None
    
    def _extract_company_name(self, soup: BeautifulSoup) -> str:
        """Extract company name from the page"""
        try:
            # Try multiple selectors for company name
            selectors = [
                'h1',
                '.company-name',
                'title'
            ]
            
            for selector in selectors:
                element = soup.select_one(selector)
                if element:
                    text = element.get_text(strip=True)
                    if text and 'Ltd' in text:
                        return text
            
            # Fallback: extract from title tag
            title = soup.find('title')
            if title:
                title_text = title.get_text(strip=True)
                if 'Ltd' in title_text:
                    return title_text.split(' - ')[0]
            
            return "Unknown Company"
            
        except Exception as e:
            logger.error(f"Error extracting company name: {e}")
            return "Unknown Company"
    
    def _extract_sector(self, soup: BeautifulSoup, ticker: str) -> str:
        """Extract sector information"""
        try:
            # Look for sector information in various places
            sector_indicators = soup.find_all(text=re.compile(r'sector|industry', re.I))
            
            # Fallback sector mapping based on ticker
            sector_mapping = {
                'TCS': 'IT', 'INFY': 'IT', 'WIPRO': 'IT', 'HCLTECH': 'IT', 'TECHM': 'IT',
                'RELIANCE': 'Energy', 'ONGC': 'Energy', 'ADANIENT': 'Energy',
                'HDFCBANK': 'Banking', 'ICICIBANK': 'Banking', 'KOTAKBANK': 'Banking',
                'SWIGGY': 'FMCG', 'ZOMATO': 'FMCG', 'HINDUNILVR': 'FMCG', 'ITC': 'FMCG',
                'MARUTI': 'Auto', 'TATAMOTORS': 'Auto'
            }
            
            return sector_mapping.get(ticker.upper(), 'Others')
            
        except Exception as e:
            logger.error(f"Error extracting sector: {e}")
            return 'Others'
    
    def _extract_enhanced_quarterly_data(self, soup: BeautifulSoup, ticker: str) -> Optional[Dict]:
        """Extract quarterly financial data in TCS format"""
        try:
            # Find the quarterly results section
            quarterly_section = soup.find('section', {'id': 'quarters'}) or soup.find('div', {'id': 'quarters'})
            
            if not quarterly_section:
                # Look for table with quarterly data
                tables = soup.find_all('table')
                quarterly_table = None
                
                for table in tables:
                    table_text = table.get_text()
                    if ('Sales' in table_text and 'Net Profit' in table_text and 
                        ('2022' in table_text or '2023' in table_text or '2024' in table_text)):
                        quarterly_table = table
                        break
                
                if quarterly_table:
                    return self._parse_quarterly_table(quarterly_table, ticker)
            else:
                # Parse the quarterly section
                return self._parse_quarterly_section(quarterly_section, ticker)
            
            logger.warning(f"No quarterly data found for {ticker}")
            return None
            
        except Exception as e:
            logger.error(f"Error extracting enhanced quarterly data for {ticker}: {e}")
            return None
    
    def _parse_quarterly_table(self, table, ticker: str) -> Optional[Dict]:
        """Parse quarterly data from HTML table"""
        try:
            rows = table.find_all('tr')
            if len(rows) < 2:
                return None
            
            # Extract headers (quarters)
            header_row = rows[0]
            quarter_cells = header_row.find_all(['th', 'td'])
            quarters = []
            
            for cell in quarter_cells[1:]:  # Skip first column (metric names)
                text = cell.get_text(strip=True)
                if text and ('Sep' in text or 'Dec' in text or 'Mar' in text or 'Jun' in text):
                    quarters.append(text)
            
            if not quarters:
                logger.warning(f"No quarters found in table for {ticker}")
                return None
            
            # Initialize comprehensive data structure
            data = {
                'quarters': quarters,
                'sales': [],
                'sales_yoy': [],
                'sales_qoq': [],
                'expenses': [],
                'operating_profit': [],
                'opm_percent': [],
                'financing_profit': [],
                'financing_margin_percent': [],
                'other_income': [],
                'interest': [],
                'depreciation': [],
                'profit_before_tax': [],
                'tax_percent': [],
                'net_profit': [],
                'eps': [],
                'eps_yoy': [],
                'eps_qoq': [],
                'gross_npa_percent': []
            }
            
            # Extract data rows
            for row in rows[1:]:
                cells = row.find_all(['td', 'th'])
                if len(cells) < 2:
                    continue
                
                metric_name = cells[0].get_text(strip=True).lower()
                values = []
                
                for cell in cells[1:len(quarters)+1]:
                    value_text = cell.get_text(strip=True)
                    value = self._parse_numeric_value(value_text)
                    values.append(value)
                
                # Comprehensive metric mapping
                if 'sales' in metric_name and '+' in metric_name:
                    data['sales'] = values
                elif 'expenses' in metric_name and '+' in metric_name:
                    data['expenses'] = values
                elif 'operating profit' in metric_name and 'opm' not in metric_name:
                    data['operating_profit'] = values
                elif 'opm %' in metric_name or 'opm%' in metric_name:
                    data['opm_percent'] = values
                elif 'financing profit' in metric_name:
                    data['financing_profit'] = values
                elif 'financing margin %' in metric_name or 'financing margin%' in metric_name:
                    data['financing_margin_percent'] = values
                elif 'other income' in metric_name and '+' in metric_name:
                    data['other_income'] = values
                elif 'interest' in metric_name and 'other' not in metric_name:
                    data['interest'] = values
                elif 'depreciation' in metric_name:
                    data['depreciation'] = values
                elif 'profit before tax' in metric_name:
                    data['profit_before_tax'] = values
                elif 'tax %' in metric_name or 'tax%' in metric_name:
                    data['tax_percent'] = values
                elif 'net profit' in metric_name and '+' in metric_name:
                    data['net_profit'] = values
                elif 'eps in rs' in metric_name or ('eps' in metric_name and 'growth' not in metric_name):
                    data['eps'] = values
                elif 'gross npa %' in metric_name or 'gross npa%' in metric_name:
                    data['gross_npa_percent'] = values
            
            # Calculate YoY and QoQ growth for sales and EPS
            if data['sales']:
                data['sales_yoy'] = self._calculate_yoy_growth(data['sales'])
                data['sales_qoq'] = self._calculate_qoq_growth(data['sales'])
            
            if data['eps']:
                data['eps_yoy'] = self._calculate_yoy_growth(data['eps'])
                data['eps_qoq'] = self._calculate_qoq_growth(data['eps'])
            
            # Ensure we have at least sales data
            if not data['sales']:
                logger.warning(f"No sales data found for {ticker}")
                return None
            
            # Fill missing data with zeros or empty lists
            for key in data.keys():
                if key != 'quarters' and not data[key]:
                    data[key] = [0.0] * len(quarters)
                elif key != 'quarters' and len(data[key]) < len(quarters):
                    # Pad with zeros if shorter
                    data[key].extend([0.0] * (len(quarters) - len(data[key])))
            
            logger.info(f"Successfully extracted {len(quarters)} quarters with {len(data.keys())} metrics for {ticker}")
            return data
            
        except Exception as e:
            logger.error(f"Error parsing quarterly table for {ticker}: {e}")
            return None
    
    def _calculate_yoy_growth(self, values: List[float]) -> List[float]:
        """Calculate Year-over-Year growth percentages"""
        yoy_growth = []
        for i, current_value in enumerate(values):
            if i >= 4 and values[i-4] != 0:  # Compare with same quarter previous year
                growth = ((current_value - values[i-4]) / values[i-4]) * 100
                yoy_growth.append(round(growth, 2))
            else:
                yoy_growth.append(0.0)  # No comparison available
        return yoy_growth
    
    def _calculate_qoq_growth(self, values: List[float]) -> List[float]:
        """Calculate Quarter-over-Quarter growth percentages"""
        qoq_growth = []
        for i, current_value in enumerate(values):
            if i >= 1 and values[i-1] != 0:  # Compare with previous quarter
                growth = ((current_value - values[i-1]) / values[i-1]) * 100
                qoq_growth.append(round(growth, 2))
            else:
                qoq_growth.append(0.0)  # No comparison available
        return qoq_growth
    
    def _parse_quarterly_section(self, section, ticker: str) -> Optional[Dict]:
        """Parse quarterly data from section element"""
        try:
            # This method would handle parsing from a section element
            # Implementation similar to table parsing but adapted for section structure
            return self._parse_quarterly_table(section, ticker)
            
        except Exception as e:
            logger.error(f"Error parsing quarterly section for {ticker}: {e}")
            return None
    
    def _parse_numeric_value(self, value_text: str) -> float:
        """Parse numeric value from text, handling commas and special cases"""
        try:
            if not value_text or value_text.strip() == '' or value_text.strip() == '-':
                return 0.0
            
            # Remove commas and handle percentage
            clean_text = value_text.replace(',', '').replace('%', '').strip()
            
            # Handle negative values
            if clean_text.startswith('(') and clean_text.endswith(')'):
                clean_text = '-' + clean_text[1:-1]
            
            # Try to convert to float
            return float(clean_text)
            
        except (ValueError, AttributeError):
            logger.debug(f"Could not parse numeric value: {value_text}")
            return 0.0
    
    def scrape_multiple_companies(self, tickers: List[str]) -> List[EnhancedQuarterlyData]:
        """Scrape data for multiple companies"""
        results = []
        
        for ticker in tickers:
            try:
                data = self.get_company_data(ticker)
                if data:
                    results.append(data)
                    logger.info(f"Successfully scraped {ticker}")
                else:
                    logger.warning(f"Failed to scrape {ticker}")
                
                # Add delay between requests
                self.random_delay()
                
            except Exception as e:
                logger.error(f"Error scraping {ticker}: {e}")
                continue
        
        return results

def test_enhanced_scraper():
    """Test the enhanced scraper with TCS data"""
    scraper = EnhancedScreenerScraper()
    
    print("Testing Enhanced Screener Scraper")
    print("=" * 40)
    
    # Test with TCS
    tcs_data = scraper.get_company_data('TCS')
    
    if tcs_data:
        print("Successfully scraped TCS data")
        print(f"Company: {tcs_data.company_name}")
        print(f"Sector: {tcs_data.sector}")
        print(f"Quarters: {len(tcs_data.quarters)}")
        print(f"Sample quarters: {tcs_data.quarters[:5]}")
        print(f"Sample sales: {tcs_data.sales[:5]}")
        print(f"Sample EPS: {tcs_data.eps[:5]}")
        print(f"Sample Net Profit: {tcs_data.net_profit[:5]}")
        print(f"Sample Operating Profit: {tcs_data.operating_profit[:5]}")
    else:
        print("Failed to scrape TCS data")

if __name__ == "__main__":
    test_enhanced_scraper()
