#!/usr/bin/env python3
"""
Trigger Scraping Script
This script is called by VBA when new tickers are added in Excel
"""

import sys
import os
import argparse
import logging
from pathlib import Path

# Add python_backend to path
sys.path.append(str(Path(__file__).parent / 'python_backend'))

from screener_scraper import ScreenerScraper
from enhanced_screener_scraper import EnhancedScreenerScraper
from enhanced_excel_integration import EnhancedExcelIntegration
from client_workbook_handler import ClientWorkbookHandler
from enhanced_client_workbook_handler import EnhancedClientWorkbookHandler
import xlwings as xw
import win32com.client as win32
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/trigger_scraping.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def scrape_new_tickers(tickers):
    """Scrape data for new tickers only"""
    
    logger.info(f"Triggered scraping for tickers: {tickers}")
    
    # Check if we're working with client workbook
    client_workbook_path = Path("excel_frontend/MYBINIYOGEXCEL.xlsm")
    
    if client_workbook_path.exists():
        logger.info("Using client workbook integration")
        return scrape_for_client_workbook(tickers)
    else:
        logger.info("Using standard workbook integration")
        return scrape_for_standard_workbook(tickers)

def scrape_for_client_workbook(tickers):
    """Scrape data for client workbook"""
    try:
        # Initialize components with enhanced scraper and handler
        scraper = EnhancedScreenerScraper()
        client_handler = EnhancedClientWorkbookHandler("excel_frontend/MYBINIYOGEXCEL.xlsm")
        
        # Scrape data
        scraped_data = []
        for ticker in tickers:
            logger.info(f"Scraping data for {ticker}")
            data = scraper.get_company_data(ticker)
            if data:
                scraped_data.append(data)
                logger.info(f"Successfully scraped data for {ticker}")
            else:
                logger.warning(f"No data found for {ticker}")
        
        if scraped_data:
            # Append to Facts_Queries only
            success = client_handler.process_scraped_data(scraped_data, update_sector_sheets=False, update_dashboard=False)
            if success:
                logger.info("Client workbook updated (Facts_Queries appended)")
                # Trigger VBA macro to populate sector sheet per ticker
                try:
                    excel = win32.Dispatch("Excel.Application")
                    wb = None
                    for book in excel.Workbooks:
                        try:
                            if book.FullName.lower().endswith("excel_frontend\\mybiniyogexcel.xlsm"):
                                wb = book
                                break
                        except Exception:
                            continue
                    if wb is None:
                        wb = excel.Workbooks.Open(str(Path("excel_frontend/MYBINIYOGEXCEL.xlsm").resolve()))
                    for t in tickers:
                        try:
                            excel.Run("PopulateSectorFromFacts.PopulateSectorForTicker", t)
                            logger.info(f"VBA PopulateSectorForTicker executed for {t}")
                        except Exception as e:
                            logger.error(f"Error running VBA for {t}: {e}")
                except Exception as e:
                    logger.error(f"Unable to trigger VBA macro: {e}")
                return True
            else:
                logger.error("Failed to update client workbook")
                return False
        else:
            logger.warning("No data to process")
            return False
            
    except Exception as e:
        logger.error(f"Error in client workbook scraping: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False

def scrape_for_standard_workbook(tickers):
    """Scrape data for standard workbook (original logic)"""
    
    # Initialize components
    scraper = ScreenerScraper()
    excel = EnhancedExcelIntegration()
    
    # Store excel instance globally for _write_data_to_open_workbook
    global excel_instance
    excel_instance = excel
    
    try:
        # Load Excel workbook
        if not excel.load_workbook():
            logger.error("Failed to load Excel workbook")
            return False
        
        # Scrape data for new tickers only
        scraped_data = scraper.scrape_multiple_companies(tickers)
        
        if scraped_data and len(scraped_data) > 0:
            logger.info(f"Successfully scraped {len(scraped_data)} tickers")
            
            # Try to update open Excel workbook using xlwings
            try:
                logger.info("Attempting to update open Excel workbook...")
                app = xw.App()
                
                # Try to connect to existing workbook
                try:
                    wb = xw.Book('QuarterlyDataAutomation.xlsm')
                    logger.info("Connected to open Excel workbook")
                    
                    # Update Facts_Queries sheet
                    _write_data_to_open_workbook(wb, scraped_data)
                    
                    logger.info("✅ Updated open Excel workbook successfully!")
                    
                except Exception as e:
                    logger.warning(f"Could not connect to open workbook: {e}")
                    logger.info("Falling back to openpyxl method...")
                    
                    # Fallback to openpyxl (will fail if Excel is open)
                    excel.write_scraped_data(scraped_data)
                    excel.update_sector_sheets(scraped_data)
                    excel.update_dashboard(scraped_data)
                    excel.save_workbook()
                    
                finally:
                    app.quit()
                
                logger.info("Excel workbook updated successfully")
                return True
                
            except Exception as e:
                logger.error(f"Error updating Excel: {e}")
                return False
        else:
            logger.warning("No data scraped for new tickers")
            return False
            
    except Exception as e:
        logger.error(f"Error in scrape_new_tickers: {e}")
        return False

def _write_data_to_open_workbook(wb, scraped_data):
    """Write data directly to open Excel workbook using xlwings"""
    global excel_instance
    try:
        # Use the global excel instance for sector mapping
        # If not available, create a simple mapping
        if 'excel_instance' in globals() and excel_instance:
            def get_sector(ticker):
                return excel_instance.get_company_sector(ticker)
        else:
            # Fallback sector mapping
            sector_mapping = {
                'SWIGGY': 'FMCG', 'ZOMATO': 'FMCG', 'PAYTM': 'FinTech',
                'HDFCBANK': 'Banking', 'ICICIBANK': 'Banking', 'KOTAKBANK': 'Banking',
                'TCS': 'IT', 'INFY': 'IT', 'WIPRO': 'IT', 'HCLTECH': 'IT', 'TECHM': 'IT',
                'RELIANCE': 'Energy', 'ONGC': 'Energy',
                'HINDUNILVR': 'FMCG', 'ITC': 'FMCG', 'NESTLEIND': 'FMCG',
                'MARUTI': 'Auto', 'TATAMOTORS': 'Auto', 'ADANIENT': 'Energy'
            }
            
            def get_sector(ticker):
                return sector_mapping.get(ticker, 'Others')
        
        # Update Facts_Queries sheet
        if 'Facts_Queries' in wb.sheet_names:
            ws = wb.sheets['Facts_Queries']
            
            # Find the last row with data (start from row 1000 and go up)
            last_row = 2  # Default to row 2 (after header)
            for row_num in range(1000, 1, -1):
                if ws.range(f'A{row_num}').value is not None:
                    last_row = row_num + 1
                    break
            
            logger.info(f"Found last row: {last_row}. Appending new data...")
            
            # Write new data row by row, APPENDING to existing data
            current_row = last_row
            for data in scraped_data:
                # Write one row per quarter
                for i, quarter in enumerate(data.quarters):
                    # Check if this ticker/quarter combination already exists
                    exists = False
                    for check_row in range(2, current_row):
                        if (ws.range(f'A{check_row}').value == data.ticker and 
                            ws.range(f'D{check_row}').value == quarter):
                            exists = True
                            break
                    
                    # Only write if doesn't exist
                    if not exists:
                        ws.range(f'A{current_row}').value = data.ticker
                        ws.range(f'B{current_row}').value = data.company_name if data.company_name else "N/A"
                        ws.range(f'C{current_row}').value = get_sector(data.ticker)
                        ws.range(f'D{current_row}').value = quarter if quarter else "N/A"
                        
                        # Write Sales (always show even if 0)
                        if data.sales and i < len(data.sales):
                            ws.range(f'E{current_row}').value = data.sales[i]
                        else:
                            ws.range(f'E{current_row}').value = 0
                        
                        # Write EPS (can be empty for some companies)
                        if data.eps and i < len(data.eps):
                            ws.range(f'F{current_row}').value = data.eps[i]
                        else:
                            ws.range(f'F{current_row}').value = 0
                        
                        # Write Net Profit (can be empty for some companies)
                        if data.net_profit and i < len(data.net_profit):
                            ws.range(f'G{current_row}').value = data.net_profit[i]
                        else:
                            ws.range(f'G{current_row}').value = 0
                        
                        # Write timestamp
                        ws.range(f'H{current_row}').value = data.scrape_timestamp if data.scrape_timestamp else datetime.now().isoformat()
                        
                        current_row += 1
            
            rows_added = current_row - last_row
            logger.info(f"Appended {rows_added} rows to Facts_Queries sheet. Total companies: {len(scraped_data)}")
        
        # Update sector sheets
        _update_sector_sheets_xlwings(wb, scraped_data, get_sector)
        
        # Update dashboard
        _update_dashboard_xlwings(wb, scraped_data, get_sector)
        
        # Refresh the workbook to show changes
        wb.save()
        logger.info("Saved changes to Excel workbook")
        
    except Exception as e:
        logger.error(f"Error writing to open workbook: {e}")
        import traceback
        logger.error(traceback.format_exc())

def _update_sector_sheets_xlwings(wb, scraped_data, get_sector):
    """Update sector-specific sheets (IT, Banking, Energy, etc.) using xlwings"""
    try:
        available_sectors = ['IT', 'Banking', 'Energy', 'FMCG', 'Auto', 'Pharma', 'Defence']
        
        # Group data by sector
        sector_data = {}
        for data in scraped_data:
            sector = get_sector(data.ticker)
            if sector not in sector_data:
                sector_data[sector] = []
            sector_data[sector].append(data)
        
        # Update each sector sheet
        for sector, companies in sector_data.items():
            if sector not in wb.sheet_names:
                logger.warning(f"Sector sheet '{sector}' not found, skipping")
                continue
            
            logger.info(f"Updating {sector} sheet with {len(companies)} companies")
            ws = wb.sheets[sector]
            
            # Find last row
            last_row = 2
            for row_num in range(1000, 1, -1):
                if ws.range(f'B{row_num}').value is not None:  # Check ticker column
                    last_row = row_num + 1
                    break
            
            # Append new companies (check for duplicates)
            current_row = last_row
            for company in companies:
                # Check if ticker already exists
                exists = False
                for check_row in range(2, last_row):
                    if ws.range(f'B{check_row}').value == company.ticker:
                        exists = True
                        break
                
                if not exists and company.quarters:
                    # Write company data
                    ws.range(f'A{current_row}').value = company.company_name
                    ws.range(f'B{current_row}').value = company.ticker
                    ws.range(f'C{current_row}').value = company.quarters[-1] if company.quarters else ""
                    
                    # Latest Sales
                    if company.sales:
                        ws.range(f'D{current_row}').value = company.sales[-1]
                        
                        # YoY Sales % (compare with 4 quarters ago if available)
                        if len(company.sales) >= 4:
                            try:
                                yoy_sales = ((company.sales[-1] - company.sales[-4]) / company.sales[-4] * 100) if company.sales[-4] != 0 else 0
                                ws.range(f'E{current_row}').value = f"={yoy_sales:.2f}%"
                            except:
                                ws.range(f'E{current_row}').value = "N/A"
                        else:
                            ws.range(f'E{current_row}').value = "N/A"
                        
                        # QoQ Sales % (compare with previous quarter if available)
                        if len(company.sales) >= 2:
                            try:
                                qoq_sales = ((company.sales[-1] - company.sales[-2]) / company.sales[-2] * 100) if company.sales[-2] != 0 else 0
                                ws.range(f'F{current_row}').value = f"={qoq_sales:.2f}%"
                            except:
                                ws.range(f'F{current_row}').value = "N/A"
                        else:
                            ws.range(f'F{current_row}').value = "N/A"
                    else:
                        ws.range(f'D{current_row}').value = 0
                        ws.range(f'E{current_row}').value = "N/A"
                        ws.range(f'F{current_row}').value = "N/A"
                    
                    # Latest EPS
                    if company.eps:
                        ws.range(f'G{current_row}').value = company.eps[-1]
                        
                        # YoY EPS % (compare with 4 quarters ago if available)
                        if len(company.eps) >= 4:
                            try:
                                yoy_eps = ((company.eps[-1] - company.eps[-4]) / company.eps[-4] * 100) if company.eps[-4] != 0 else 0
                                ws.range(f'H{current_row}').value = f"={yoy_eps:.2f}%"
                            except:
                                ws.range(f'H{current_row}').value = "N/A"
                        else:
                            ws.range(f'H{current_row}').value = "N/A"
                        
                        # QoQ EPS % (compare with previous quarter if available)
                        if len(company.eps) >= 2:
                            try:
                                qoq_eps = ((company.eps[-1] - company.eps[-2]) / company.eps[-2] * 100) if company.eps[-2] != 0 else 0
                                ws.range(f'I{current_row}').value = f"={qoq_eps:.2f}%"
                            except:
                                ws.range(f'I{current_row}').value = "N/A"
                        else:
                            ws.range(f'I{current_row}').value = "N/A"
                    else:
                        ws.range(f'G{current_row}').value = 0
                        ws.range(f'H{current_row}').value = "N/A"
                        ws.range(f'I{current_row}').value = "N/A"
                    
                    # Latest Net Profit
                    if company.net_profit:
                        ws.range(f'J{current_row}').value = company.net_profit[-1]
                    else:
                        ws.range(f'J{current_row}').value = 0
                    
                    # Generate signal
                    signal, reason = _generate_signal(company)
                    ws.range(f'K{current_row}').value = signal
                    ws.range(f'L{current_row}').value = reason
                    
                    # Color code signal
                    signal_cell = ws.range(f'K{current_row}')
                    if signal == "BUY":
                        signal_cell.color = (144, 238, 144)  # Light green
                    elif signal == "SELL":
                        signal_cell.color = (255, 182, 193)  # Light pink
                    else:
                        signal_cell.color = (255, 255, 224)  # Light yellow
                    
                    current_row += 1
            
            logger.info(f"Updated {sector} sheet")
        
        return True
        
    except Exception as e:
        logger.error(f"Error updating sector sheets: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False

def _update_dashboard_xlwings(wb, scraped_data, get_sector):
    """Update Dashboard sheet with newly added tickers using xlwings"""
    try:
        if 'Dashboard' not in wb.sheet_names:
            logger.warning("Dashboard sheet not found")
            return False
        
        logger.info("Updating Dashboard...")
        ws = wb.sheets['Dashboard']
        
        # Find last row
        last_row = 2
        for row_num in range(1000, 1, -1):
            if ws.range(f'B{row_num}').value is not None:  # Check ticker column
                last_row = row_num + 1
                break
        
        # Append new companies (check for duplicates)
        current_row = last_row
        for company in scraped_data:
            # Check if ticker already exists
            exists = False
            for check_row in range(2, last_row):
                if ws.range(f'B{check_row}').value == company.ticker:
                    exists = True
                    break
            
            if not exists:
                sector = get_sector(company.ticker)
                
                # Write company data
                ws.range(f'A{current_row}').value = company.company_name
                ws.range(f'B{current_row}').value = company.ticker
                ws.range(f'C{current_row}').value = sector
                
                if company.quarters:
                    ws.range(f'D{current_row}').value = company.quarters[-1]
                
                if company.sales:
                    ws.range(f'E{current_row}').value = company.sales[-1]
                else:
                    ws.range(f'E{current_row}').value = 0
                
                if company.eps:
                    ws.range(f'F{current_row}').value = company.eps[-1]
                else:
                    ws.range(f'F{current_row}').value = 0
                
                # Generate signal
                signal, reason = _generate_signal(company)
                ws.range(f'G{current_row}').value = signal
                ws.range(f'H{current_row}').value = reason
                
                # Color code signal
                signal_cell = ws.range(f'G{current_row}')
                if signal == "BUY":
                    signal_cell.color = (144, 238, 144)  # Light green
                elif signal == "SELL":
                    signal_cell.color = (255, 182, 193)  # Light pink
                else:
                    signal_cell.color = (255, 255, 224)  # Light yellow
                
                current_row += 1
        
        logger.info("Updated Dashboard successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error updating Dashboard: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False

def _generate_signal(company):
    """Generate BUY/HOLD/SELL signal based on financial metrics"""
    try:
        # Simple signal generation logic
        # BUY: Strong YoY growth (>15% sales AND >10% EPS)
        # SELL: Negative growth or significant decline
        # HOLD: Otherwise
        
        if not company.sales or not company.eps:
            return "HOLD", "Insufficient data"
        
        sales_yoy = None
        eps_yoy = None
        
        # Calculate YoY metrics if we have at least 4 quarters
        if len(company.sales) >= 4:
            try:
                if company.sales[-4] != 0:
                    sales_yoy = ((company.sales[-1] - company.sales[-4]) / company.sales[-4] * 100)
            except:
                pass
        
        if len(company.eps) >= 4:
            try:
                if company.eps[-4] != 0:
                    eps_yoy = ((company.eps[-1] - company.eps[-4]) / company.eps[-4] * 100)
            except:
                pass
        
        # Generate signal
        if sales_yoy is not None and eps_yoy is not None:
            if sales_yoy > 15 and eps_yoy > 10:
                return "BUY", f"Strong growth: Sales {sales_yoy:.1f}%, EPS {eps_yoy:.1f}%"
            elif sales_yoy < -10 or eps_yoy < -10:
                return "SELL", f"Weak performance: Sales {sales_yoy:.1f}%, EPS {eps_yoy:.1f}%"
            elif sales_yoy < 0 or eps_yoy < 0:
                return "SELL", f"Negative growth: Sales {sales_yoy:.1f}%, EPS {eps_yoy:.1f}%"
            else:
                return "HOLD", f"Moderate growth: Sales {sales_yoy:.1f}%, EPS {eps_yoy:.1f}%"
        elif sales_yoy is not None:
            if sales_yoy > 15:
                return "BUY", f"Strong sales growth: {sales_yoy:.1f}%"
            elif sales_yoy < -10:
                return "SELL", f"Weak sales: {sales_yoy:.1f}%"
            else:
                return "HOLD", f"Sales growth: {sales_yoy:.1f}%"
        else:
            return "HOLD", "Insufficient historical data"
            
    except Exception as e:
        logger.error(f"Error generating signal: {e}")
        return "HOLD", "Error in analysis"

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Scrape new tickers from Screener.in')
    parser.add_argument('tickers', nargs='*', help='List of tickers to scrape')
    
    args = parser.parse_args()
    
    if not args.tickers:
        logger.error("No tickers provided")
        return 1
    
    logger.info(f"Starting scraping for: {', '.join(args.tickers)}")
    
    # Create logs directory
    Path('logs').mkdir(exist_ok=True)
    
    # Scrape the new tickers
    success = scrape_new_tickers(args.tickers)
    
    if success:
        logger.info("Scraping completed successfully")
        return 0
    else:
        logger.error("Scraping failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
