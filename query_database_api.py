#!/usr/bin/env python3
"""
Database Query API for VBA Integration
Provides command-line interface for VBA to query database and get JSON output
"""

import sys
import json
import argparse
from pathlib import Path
from datetime import datetime
import logging

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from database_handler import ScreenerDatabase
from python_backend.config import DATABASE_CONFIG

# Configure logging (suppress to stdout for clean JSON output)
logging.basicConfig(
    level=logging.WARNING,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler('logs/query_api.log')]
)
logger = logging.getLogger(__name__)


def get_sector_data_json(sector: str, db_path: str = None) -> dict:
    """
    Get all data for a sector in JSON format optimized for VBA consumption
    
    Args:
        sector: Sector name (e.g., 'IT', 'Banking')
        db_path: Database file path (optional, uses config default if not provided)
    
    Returns:
        Dictionary with companies and their data in pivoted format
    """
    if db_path is None:
        db_path = DATABASE_CONFIG.get('database', 'screener_data.db')
    
    db = ScreenerDatabase(db_path)
    
    try:
        # Get all companies in sector
        companies_list = db.get_sector_all_companies(sector)
        
        # Get all distinct quarters for sector
        cursor = db.conn.cursor()
        cursor.execute("""
            SELECT DISTINCT quarter 
            FROM quarterly_data 
            WHERE custom_sector = ?
            ORDER BY quarter
        """, (sector,))
        raw_quarters = [row[0] for row in cursor.fetchall()]
        
        # Normalize quarters from database format (e.g., "Dec 2022") to Excel format (e.g., "Dec-22")
        from datetime import datetime
        quarters = []
        month_map = {
            'Jan': 'Jan', 'Feb': 'Feb', 'Mar': 'Mar', 'Apr': 'Apr',
            'May': 'May', 'Jun': 'Jun', 'Jul': 'Jul', 'Aug': 'Aug',
            'Sep': 'Sep', 'Oct': 'Oct', 'Nov': 'Nov', 'Dec': 'Dec'
        }
        
        for q in raw_quarters:
            # Try to parse "Dec 2022" format
            if ' ' in q:
                parts = q.split()
                if len(parts) >= 2:
                    month = parts[0]
                    year_str = parts[1]
                    try:
                        year = int(year_str)
                        if year > 100:
                            year_short = year % 100
                            normalized = f"{month}-{year_short:02d}"
                            quarters.append(normalized)
                        else:
                            quarters.append(q)  # Keep as-is if can't parse
                    except:
                        quarters.append(q)  # Keep as-is if can't parse
                else:
                    quarters.append(q)
            else:
                quarters.append(q)  # Already in correct format or unknown format
        
        # Build companies data structure
        companies_data = []
        
        for ticker in companies_list:
            # Get all data for this company
            company_data = db.get_sector_company_data(sector, ticker)
            
            if not company_data:
                continue
            
            # Get company name
            company_name = company_data[0].get('company_name', ticker)
            
            # Organize data by metric
            metrics_dict = {}
            
            # Get latest data for each metric/quarter combination
            for row in company_data:
                metric_name = row.get('metric_name')
                quarter = row.get('quarter')
                metric_value = row.get('metric_value')
                
                if metric_name not in metrics_dict:
                    metrics_dict[metric_name] = {}
                
                # Use latest scrape (if multiple scrapes exist, this gets the latest due to query order)
                metrics_dict[metric_name][quarter] = metric_value
            
            # Structure data for easy VBA consumption
            company_obj = {
                'ticker': ticker,
                'company_name': company_name,
                'sector': sector,
                'metrics': metrics_dict
            }
            
            companies_data.append(company_obj)
        
        # Build final JSON structure
        result = {
            'sector': sector,
            'companies': companies_data,
            'quarters': quarters,
            'query_timestamp': datetime.now().isoformat(),
            'company_count': len(companies_data)
        }
        
        return result
        
    finally:
        db.close()


def get_company_data_json(ticker: str, db_path: str = None) -> dict:
    """
    Get all data for a specific company
    
    Args:
        ticker: Company ticker symbol
        db_path: Database file path
    
    Returns:
        Dictionary with company data
    """
    if db_path is None:
        db_path = DATABASE_CONFIG.get('database', 'screener_data.db')
    
    db = ScreenerDatabase(db_path)
    
    try:
        company_data = db.get_company_data(ticker)
        
        if not company_data:
            return {'ticker': ticker, 'error': 'Company not found'}
        
        # Get company name and sector
        company_name = company_data[0].get('company_name', ticker)
        sector = company_data[0].get('sector', 'Unknown')
        
        # Organize by metric
        metrics_dict = {}
        quarters_set = set()
        
        for row in company_data:
            metric_name = row.get('metric_name')
            quarter = row.get('quarter')
            metric_value = row.get('metric_value')
            
            quarters_set.add(quarter)
            
            if metric_name not in metrics_dict:
                metrics_dict[metric_name] = {}
            
            metrics_dict[metric_name][quarter] = metric_value
        
        result = {
            'ticker': ticker,
            'company_name': company_name,
            'sector': sector,
            'metrics': metrics_dict,
            'quarters': sorted(list(quarters_set)),
            'query_timestamp': datetime.now().isoformat()
        }
        
        return result
        
    finally:
        db.close()


def get_distinct_quarters_json(sector: str = None, db_path: str = None) -> dict:
    """
    Get distinct quarters for a sector or all sectors
    
    Args:
        sector: Sector name (optional, if None returns all quarters)
        db_path: Database file path
    
    Returns:
        Dictionary with quarters list
    """
    if db_path is None:
        db_path = DATABASE_CONFIG.get('database', 'screener_data.db')
    
    db = ScreenerDatabase(db_path)
    
    try:
        cursor = db.conn.cursor()
        
        if sector:
            cursor.execute("""
                SELECT DISTINCT quarter 
                FROM quarterly_data 
                WHERE custom_sector = ?
                ORDER BY quarter
            """, (sector,))
        else:
            cursor.execute("""
                SELECT DISTINCT quarter 
                FROM quarterly_data 
                ORDER BY quarter
            """)
        
        quarters = [row[0] for row in cursor.fetchall()]
        
        result = {
            'sector': sector or 'ALL',
            'quarters': quarters,
            'quarter_count': len(quarters),
            'query_timestamp': datetime.now().isoformat()
        }
        
        return result
        
    finally:
        db.close()


def main():
    """Main entry point for command-line interface"""
    parser = argparse.ArgumentParser(description='Database Query API for VBA')
    parser.add_argument('--sector', type=str, help='Get data for a specific sector')
    parser.add_argument('--ticker', type=str, help='Get data for a specific ticker')
    parser.add_argument('--quarters', type=str, nargs='?', const='ALL',
                       help='Get distinct quarters (optionally for a sector)')
    parser.add_argument('--update-sector', type=str, help='Update a sector sheet directly')
    parser.add_argument('--db', type=str, help='Database file path (optional)')
    parser.add_argument('--format', type=str, default='json', choices=['json'],
                       help='Output format (default: json)')
    
    args = parser.parse_args()
    
    try:
        if args.update_sector:
            # Update sector sheet directly
            from trigger_scraping import update_sector_sheet_direct
            success = update_sector_sheet_direct(args.update_sector)
            if success:
                print("Sector sheet updated successfully")
                sys.exit(0)
            else:
                print("Failed to update sector sheet")
                sys.exit(1)
        elif args.sector:
            # Get sector data
            result = get_sector_data_json(args.sector, args.db)
        elif args.ticker:
            # Get company data
            result = get_company_data_json(args.ticker, args.db)
        elif args.quarters:
            # Get quarters
            sector = args.quarters if args.quarters != 'ALL' else None
            result = get_distinct_quarters_json(sector, args.db)
        else:
            # Show help
            parser.print_help()
            sys.exit(1)
        
        # Output JSON
        print(json.dumps(result, indent=2))
        
    except Exception as e:
        error_result = {
            'error': str(e),
            'error_type': type(e).__name__,
            'query_timestamp': datetime.now().isoformat()
        }
        print(json.dumps(error_result, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
