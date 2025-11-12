#!/usr/bin/env python3
"""
Database Handler for Screener.in Financial Data
Handles SQLite database operations for storing and retrieving quarterly financial data
"""

import sqlite3
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict, Tuple
import logging
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

try:
    from enhanced_screener_scraper import EnhancedQuarterlyData
except ImportError:
    # Fallback if import fails
    EnhancedQuarterlyData = None

logger = logging.getLogger(__name__)


class ScreenerDatabase:
    """Database handler for Screener.in financial data storage"""
    
    def __init__(self, db_path: str = "screener_data.db"):
        """
        Initialize database connection
        
        Args:
            db_path: Path to SQLite database file (relative to project root)
        """
        # Resolve absolute path
        project_root = Path(__file__).parent
        self.db_path = project_root / db_path
        self.conn = None
        self._initialize_database()
    
    def _initialize_database(self):
        """Create database and tables if they don't exist"""
        try:
            # Ensure directory exists
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Connect to database
            self.conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
            self.conn.row_factory = sqlite3.Row  # Return rows as dict-like objects
            cursor = self.conn.cursor()
            
            # Create quarterly_data table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS quarterly_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ticker TEXT NOT NULL,
                    company_name TEXT,
                    sector TEXT,
                    screener_sector TEXT,
                    custom_sector TEXT,
                    quarter TEXT NOT NULL,
                    metric_name TEXT NOT NULL,
                    metric_value REAL,
                    scrape_timestamp DATETIME,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(ticker, quarter, metric_name, scrape_timestamp)
                )
            """)
            
            # Create indexes for faster queries
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_ticker_quarter 
                ON quarterly_data(ticker, quarter)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_sector 
                ON quarterly_data(sector)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_scrape_timestamp 
                ON quarterly_data(scrape_timestamp)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_ticker_sector 
                ON quarterly_data(ticker, sector)
            """)
            
            # Create sector_mappings table for storing screener sector to custom sector mappings
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sector_mappings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    screener_sector TEXT NOT NULL UNIQUE,
                    custom_sector TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create index for faster lookups
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_screener_sector 
                ON sector_mappings(screener_sector)
            """)
            
            self.conn.commit()
            logger.info(f"Database initialized: {self.db_path}")
            
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            raise
    
    def _get_sector(self, ticker: str) -> str:
        """Get sector for a ticker (placeholder - should be enhanced with actual mapping)"""
        sector_mapping = {
            'TCS': 'IT', 'INFY': 'IT', 'WIPRO': 'IT', 'HCLTECH': 'IT',
            'RELIANCE': 'Energy', 'ONGC': 'Energy', 'BPCL': 'Energy',
            'HDFCBANK': 'Banking', 'ICICIBANK': 'Banking', 'SBIN': 'Banking', 'AXISBANK': 'Banking',
            'ITC': 'FMCG', 'HUL': 'FMCG', 'NESTLE': 'FMCG',
            'BHARTIARTL': 'Telecom', 'IDEA': 'Telecom',
        }
        return sector_mapping.get(ticker.upper(), 'OTHER')
    
    def get_all_custom_sectors(self) -> List[str]:
        """Get all distinct custom sectors from database"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT DISTINCT custom_sector 
            FROM quarterly_data 
            WHERE custom_sector IS NOT NULL AND custom_sector != ''
            ORDER BY custom_sector
        """)
        return [row[0] for row in cursor.fetchall()]
    
    def insert_quarterly_data(self, scraped_data: List[EnhancedQuarterlyData]) -> int:
        """
        Insert scraped data into database
        
        Args:
            scraped_data: List of EnhancedQuarterlyData objects
            
        Returns:
            Number of rows inserted
        """
        if not scraped_data:
            logger.warning("No data to insert")
            return 0
        
        cursor = self.conn.cursor()
        inserted_count = 0
        
        # Metric mapping for the dataclass
        metric_mapping = {
            "Sales": ("sales", "List[float]"),
            "Sales Growth(YoY) %": ("sales_yoy", "List[float]"),
            "Sales Growth(QoQ) %": ("sales_qoq", "List[float]"),
            "Expenses": ("expenses", "List[float]"),
            "Operating Profit": ("operating_profit", "List[float]"),
            "OPM %": ("opm_percent", "List[float]"),
            "Financing Profit": ("financing_profit", "List[float]"),
            "Financing Margin %": ("financing_margin_percent", "List[float]"),
            "Other Income": ("other_income", "List[float]"),
            "Interest": ("interest", "List[float]"),
            "Depreciation": ("depreciation", "List[float]"),
            "Profit before tax": ("profit_before_tax", "List[float]"),
            "Tax %": ("tax_percent", "List[float]"),
            "Net Profit": ("net_profit", "List[float]"),
            "EPS in Rs": ("eps", "List[float]"),
            "EPS Growth(YoY) %": ("eps_yoy", "List[float]"),
            "EPS Growth(QoQ) %": ("eps_qoq", "List[float]"),
            "Gross NPA %": ("gross_npa_percent", "List[float]"),
        }
        
        try:
            for company_data in scraped_data:
                sector = company_data.sector if company_data.sector else self._get_sector(company_data.ticker)
                timestamp = company_data.scrape_timestamp if company_data.scrape_timestamp else datetime.now().isoformat()
                
                # Get or create custom sector mapping
                try:
                    from settings_manager import SettingsManager
                    settings = SettingsManager()
                    custom_sector = settings.get_sector_mapping(sector)
                    if not custom_sector:
                        custom_sector = sector  # Use same name if no mapping
                except Exception as e:
                    logger.debug(f"Could not load sector mapping, using sector as-is: {e}")
                    custom_sector = sector
                
                # Insert all metrics for all quarters
                for metric_name, (attr_name, attr_type) in metric_mapping.items():
                    # Get the list of values for this metric
                    metric_values = getattr(company_data, attr_name, None)
                    
                    if metric_values is None:
                        continue
                    
                    # Insert one row per quarter for this metric
                    for i, quarter in enumerate(company_data.quarters):
                        if i >= len(metric_values):
                            continue
                        
                        value = metric_values[i]
                        # Handle None or empty values
                        if value is None:
                            value = 0.0
                        
                        try:
                            cursor.execute("""
                                INSERT OR IGNORE INTO quarterly_data 
                                (ticker, company_name, sector, screener_sector, custom_sector, quarter, metric_name, metric_value, scrape_timestamp)
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """, (
                                company_data.ticker,
                                company_data.company_name,
                                custom_sector,  # Primary sector = custom sector
                                sector,          # Screener.in sector
                                custom_sector,   # Custom sector
                                quarter,
                                metric_name,
                                float(value),
                                timestamp
                            ))
                            if cursor.rowcount > 0:
                                inserted_count += 1
                        except Exception as e:
                            logger.error(f"Error inserting data for {company_data.ticker}, {quarter}, {metric_name}: {e}")
                            continue
            
            self.conn.commit()
            logger.info(f"Inserted {inserted_count} rows into database")
            return inserted_count
            
        except Exception as e:
            logger.error(f"Error in insert_quarterly_data: {e}")
            self.conn.rollback()
            raise
    
    def get_latest_data(self, ticker: Optional[str] = None, sector: Optional[str] = None, 
                       limit: Optional[int] = None) -> List[Dict]:
        """
        Get latest data with optional filtering
        
        Args:
            ticker: Filter by ticker (optional)
            sector: Filter by sector (optional)
            limit: Limit number of results (optional)
            
        Returns:
            List of dictionaries with row data
        """
        query = "SELECT * FROM quarterly_data WHERE 1=1"
        params = []
        
        if ticker:
            query += " AND ticker = ?"
            params.append(ticker.upper())
        
        if sector:
            query += " AND sector = ?"
            params.append(sector)
        
        query += " ORDER BY scrape_timestamp DESC, ticker, quarter"
        
        if limit:
            query += f" LIMIT {limit}"
        
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        
        # Convert rows to dictionaries
        results = []
        for row in cursor.fetchall():
            results.append(dict(row))
        
        return results
    
    def get_company_data(self, ticker: str) -> List[Dict]:
        """
        Get all data for a specific company
        
        Args:
            ticker: Company ticker symbol
            
        Returns:
            List of dictionaries with company data
        """
        return self.get_latest_data(ticker=ticker)
    
    def get_sector_data(self, sector: str) -> List[Dict]:
        """
        Get all data for a specific sector
        
        Args:
            sector: Sector name
            
        Returns:
            List of dictionaries with sector data
        """
        return self.get_latest_data(sector=sector)
    
    def get_company_quarters(self, ticker: str) -> List[str]:
        """
        Get distinct quarters for a company
        
        Args:
            ticker: Company ticker symbol
            
        Returns:
            Sorted list of quarter strings
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT DISTINCT quarter 
            FROM quarterly_data 
            WHERE ticker = ?
            ORDER BY quarter
        """, (ticker.upper(),))
        
        return [row[0] for row in cursor.fetchall()]
    
    def get_sector_company_data(self, sector: str, ticker: str) -> List[Dict]:
        """
        Get all metrics for a company in sector format (for sector sheets)
        Gets latest scrape for each ticker/quarter/metric combination
        
        Args:
            sector: Sector name
            ticker: Company ticker symbol
            
        Returns:
            List of dictionaries with company metrics in row format
        """
        query = """
            SELECT q1.*
            FROM quarterly_data q1
            WHERE q1.ticker = ? AND q1.custom_sector = ?
            AND q1.scrape_timestamp = (
                SELECT MAX(q2.scrape_timestamp)
                FROM quarterly_data q2
                WHERE q2.ticker = q1.ticker
                AND q2.quarter = q1.quarter
                AND q2.metric_name = q1.metric_name
            )
            ORDER BY 
                CASE q1.metric_name
                    WHEN 'Sales' THEN 1
                    WHEN 'Sales Growth(YoY) %' THEN 2
                    WHEN 'Sales Growth(QoQ) %' THEN 3
                    WHEN 'Expenses' THEN 4
                    WHEN 'Operating Profit' THEN 5
                    WHEN 'OPM %' THEN 6
                    WHEN 'Other Income' THEN 7
                    WHEN 'Interest' THEN 8
                    WHEN 'Depreciation' THEN 9
                    WHEN 'Profit before tax' THEN 10
                    WHEN 'Tax %' THEN 11
                    WHEN 'Net Profit' THEN 12
                    WHEN 'EPS in Rs' THEN 13
                    WHEN 'EPS Growth(YoY) %' THEN 14
                    WHEN 'EPS Growth(QoQ) %' THEN 15
                    ELSE 99
                END,
                q1.quarter
        """
        
        cursor = self.conn.cursor()
        cursor.execute(query, (ticker.upper(), sector))
        
        results = []
        for row in cursor.fetchall():
            results.append(dict(row))
        
        return results
    
    def get_sector_data_for_update(self, sector: str) -> Dict:
        """
        Get sector data optimized for incremental sheet updates
        Returns latest data per company, organized by metric and quarter
        
        Args:
            sector: Sector name
            
        Returns:
            Dictionary with structure:
            {
                'companies': [
                    {
                        'ticker': 'TCS',
                        'company_name': '...',
                        'quarters': ['Sep-22', 'Dec-22', ...],
                        'metrics': {
                            'Sales': {'Sep-22': 1000, 'Dec-22': 1100, ...},
                            ...
                        }
                    },
                    ...
                ],
                'quarters': ['Sep-22', 'Dec-22', ...]
            }
        """
        # Get all companies
        companies = self.get_sector_all_companies(sector)
        
        # Get distinct quarters
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT DISTINCT quarter 
            FROM quarterly_data 
            WHERE custom_sector = ?
            ORDER BY quarter
        """, (sector,))
        quarters = [row[0] for row in cursor.fetchall()]
        
        companies_data = []
        
        for ticker in companies:
            company_rows = self.get_sector_company_data(sector, ticker)
            
            if not company_rows:
                continue
            
            # Get company name
            company_name = company_rows[0].get('company_name', ticker)
            
            # Organize by metric
            metrics_dict = {}
            for row in company_rows:
                metric_name = row.get('metric_name')
                quarter = row.get('quarter')
                metric_value = row.get('metric_value')
                
                if metric_name not in metrics_dict:
                    metrics_dict[metric_name] = {}
                
                metrics_dict[metric_name][quarter] = metric_value
            
            companies_data.append({
                'ticker': ticker,
                'company_name': company_name,
                'metrics': metrics_dict,
                'quarters': list(set(row.get('quarter') for row in company_rows))
            })
        
        return {
            'sector': sector,
            'companies': companies_data,
            'quarters': quarters
        }
    
    def get_sector_all_companies(self, sector: str) -> List[str]:
        """
        Get all distinct companies in a sector
        
        Args:
            sector: Sector name
            
        Returns:
            List of ticker symbols
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT DISTINCT ticker 
            FROM quarterly_data 
            WHERE custom_sector = ?
            ORDER BY ticker
        """, (sector,))
        
        return [row[0] for row in cursor.fetchall()]
    
    def get_quarter_value(self, ticker: str, quarter: str, metric_name: str) -> Optional[float]:
        """
        Get specific metric value for a ticker and quarter
        
        Args:
            ticker: Company ticker symbol
            quarter: Quarter string (e.g., "Sep-22")
            metric_name: Metric name (e.g., "Sales")
            
        Returns:
            Metric value or None if not found
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT metric_value 
            FROM quarterly_data 
            WHERE ticker = ? AND quarter = ? AND metric_name = ?
            ORDER BY scrape_timestamp DESC
            LIMIT 1
        """, (ticker.upper(), quarter, metric_name))
        
        row = cursor.fetchone()
        return row[0] if row else None
    
    def create_views(self):
        """Create database views for common queries"""
        cursor = self.conn.cursor()
        
        try:
            # View matching Facts_Queries sheet format
            cursor.execute("""
                CREATE VIEW IF NOT EXISTS view_facts_queries AS
                SELECT 
                    ticker,
                    company_name,
                    sector,
                    quarter || ' ' || metric_name AS quarter_metric,
                    metric_value AS value,
                    scrape_timestamp
                FROM quarterly_data
                ORDER BY ticker, quarter, metric_name
            """)
            
            # View for sector-specific data
            cursor.execute("""
                CREATE VIEW IF NOT EXISTS view_sector_data AS
                SELECT 
                    sector,
                    ticker,
                    company_name,
                    quarter,
                    metric_name,
                    metric_value,
                    scrape_timestamp
                FROM quarterly_data
                ORDER BY sector, ticker, quarter, metric_name
            """)
            
            # View for company metrics (pivoted for sector sheet format)
            cursor.execute("""
                CREATE VIEW IF NOT EXISTS view_company_metrics AS
                SELECT 
                    ticker,
                    company_name,
                    sector,
                    quarter,
                    metric_name,
                    metric_value
                FROM quarterly_data
                ORDER BY ticker, quarter, 
                    CASE metric_name
                        WHEN 'Sales' THEN 1
                        WHEN 'Sales Growth(YoY) %' THEN 2
                        WHEN 'Sales Growth(QoQ) %' THEN 3
                        WHEN 'Expenses' THEN 4
                        WHEN 'Operating Profit' THEN 5
                        WHEN 'OPM %' THEN 6
                        WHEN 'Other Income' THEN 7
                        WHEN 'Interest' THEN 8
                        WHEN 'Depreciation' THEN 9
                        WHEN 'Profit before tax' THEN 10
                        WHEN 'Tax %' THEN 11
                        WHEN 'Net Profit' THEN 12
                        WHEN 'EPS in Rs' THEN 13
                        WHEN 'EPS Growth(YoY) %' THEN 14
                        WHEN 'EPS Growth(QoQ) %' THEN 15
                        ELSE 99
                    END
            """)
            
            self.conn.commit()
            logger.info("Database views created successfully")
            
        except Exception as e:
            logger.error(f"Error creating views: {e}")
            self.conn.rollback()
    
    # ===== SECTOR MAPPING METHODS =====
    
    def get_all_sector_mappings(self) -> Dict[str, str]:
        """Get all sector mappings from database
        
        Returns:
            Dict mapping screener_sector to custom_sector
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT screener_sector, custom_sector 
                FROM sector_mappings 
                ORDER BY screener_sector
            """)
            
            mappings = {row[0]: row[1] for row in cursor.fetchall()}
            logger.debug(f"Loaded {len(mappings)} sector mappings from database")
            return mappings
            
        except Exception as e:
            logger.error(f"Error loading sector mappings: {e}")
            return {}
    
    def get_sector_mapping(self, screener_sector: str) -> str:
        """Get custom sector name for a screener sector
        
        Args:
            screener_sector: Screener.in sector name
            
        Returns:
            Custom sector name, or screener_sector if no mapping exists
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT custom_sector 
                FROM sector_mappings 
                WHERE screener_sector = ?
            """, (screener_sector,))
            
            row = cursor.fetchone()
            if row:
                return row[0]
            else:
                # No mapping exists, return the screener sector name as-is
                return screener_sector
                
        except Exception as e:
            logger.error(f"Error getting sector mapping for {screener_sector}: {e}")
            return screener_sector
    
    def save_sector_mapping(self, screener_sector: str, custom_sector: str) -> bool:
        """Save or update a sector mapping
        
        Args:
            screener_sector: Screener.in sector name
            custom_sector: Custom workbook sheet name
            
        Returns:
            True if successful, False otherwise
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO sector_mappings 
                (screener_sector, custom_sector, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
            """, (screener_sector, custom_sector))
            
            self.conn.commit()
            logger.info(f"Sector mapping saved: {screener_sector} -> {custom_sector}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving sector mapping: {e}")
            self.conn.rollback()
            return False
    
    def delete_sector_mapping(self, screener_sector: str) -> bool:
        """Delete a sector mapping
        
        Args:
            screener_sector: Screener.in sector name
            
        Returns:
            True if successful, False otherwise
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                DELETE FROM sector_mappings 
                WHERE screener_sector = ?
            """, (screener_sector,))
            
            self.conn.commit()
            logger.info(f"Sector mapping deleted: {screener_sector}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting sector mapping: {e}")
            self.conn.rollback()
            return False
    
    def import_sector_mappings_from_dict(self, mappings: Dict[str, str]) -> int:
        """Import multiple sector mappings at once
        
        Args:
            mappings: Dict of screener_sector -> custom_sector
            
        Returns:
            Number of mappings imported
        """
        try:
            cursor = self.conn.cursor()
            count = 0
            
            for screener_sector, custom_sector in mappings.items():
                cursor.execute("""
                    INSERT OR REPLACE INTO sector_mappings 
                    (screener_sector, custom_sector, updated_at)
                    VALUES (?, ?, CURRENT_TIMESTAMP)
                """, (screener_sector, custom_sector))
                count += 1
            
            self.conn.commit()
            logger.info(f"Imported {count} sector mappings to database")
            return count
            
        except Exception as e:
            logger.error(f"Error importing sector mappings: {e}")
            self.conn.rollback()
            return 0
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()

