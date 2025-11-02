#!/usr/bin/env python3
"""
Client Workbook Integration Handler
Handles integration with the client's existing Excel workbook structure
"""

import xlwings as xw
import openpyxl
from pathlib import Path
import logging
from datetime import datetime
import json
from enhanced_screener_scraper import EnhancedQuarterlyData

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ClientWorkbookHandler:
    """Handles integration with client's existing workbook structure"""
    
    def __init__(self, workbook_path):
        self.workbook_path = Path(workbook_path)
        self.wb = None
        self.sector_mapping = {
            'SWIGGY': 'FMCG', 'ZOMATO': 'FMCG', 'PAYTM': 'FinTech',
            'HDFCBANK': 'Banking', 'ICICIBANK': 'Banking', 'KOTAKBANK': 'Banking',
            'TCS': 'IT', 'INFY': 'IT', 'WIPRO': 'IT', 'HCLTECH': 'IT', 'TECHM': 'IT',
            'RELIANCE': 'Energy', 'ONGC': 'Energy',
            'HINDUNILVR': 'FMCG', 'ITC': 'FMCG', 'NESTLEIND': 'FMCG',
            'MARUTI': 'Auto', 'TATAMOTORS': 'Auto', 'ADANIENT': 'Energy'
        }
    
    def connect_to_workbook(self):
        """Connect to the open Excel workbook using xlwings"""
        try:
            # Try to connect to open workbook
            self.wb = xw.Book(self.workbook_path.name)
            logger.info(f"Connected to open workbook: {self.workbook_path.name}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to workbook: {e}")
            return False
    
    def get_sector(self, ticker):
        """Get sector for a ticker"""
        return self.sector_mapping.get(ticker.upper(), 'Others')
    
    def update_facts_queries(self, scraped_data):
        """Update Facts_Queries sheet with new data"""
        try:
            if not self.wb:
                logger.error("No workbook connection")
                return False
            
            # Get or create Facts_Queries sheet
            try:
                ws = self.wb.sheets['Facts_Queries']
            except:
                ws = self.wb.sheets.add('Facts_Queries')
                # Add headers
                headers = ['Ticker', 'Company', 'Sector', 'Quarter', 'Sales', 'EPS', 'Net_Profit', 'Timestamp']
                for i, header in enumerate(headers, 1):
                    ws.range(f'{chr(64+i)}1').value = header
                ws.range('A1:H1').api.Font.Bold = True
            
            # Find last row
            last_row = 2
            for row_num in range(1000, 1, -1):
                if ws.range(f'A{row_num}').value is not None:
                    last_row = row_num + 1
                    break
            
            logger.info(f"Appending data starting from row {last_row}")
            
            # Add new data
            current_row = last_row
            for data in scraped_data:
                sector = self.get_sector(data.ticker)
                
                # Add one row per quarter
                for i, quarter in enumerate(data.quarters):
                    # Check for duplicates
                    exists = False
                    for check_row in range(2, current_row):
                        if (ws.range(f'A{check_row}').value == data.ticker and
                            ws.range(f'D{check_row}').value == quarter):
                            exists = True
                            break
                    
                    if not exists:
                        ws.range(f'A{current_row}').value = data.ticker
                        ws.range(f'B{current_row}').value = data.company_name or "N/A"
                        ws.range(f'C{current_row}').value = sector
                        ws.range(f'D{current_row}').value = quarter or "N/A"
                        
                        # Sales
                        if data.sales and i < len(data.sales):
                            ws.range(f'E{current_row}').value = data.sales[i]
                        else:
                            ws.range(f'E{current_row}').value = 0
                        
                        # EPS
                        if data.eps and i < len(data.eps):
                            ws.range(f'F{current_row}').value = data.eps[i]
                        else:
                            ws.range(f'F{current_row}').value = 0
                        
                        # Net Profit
                        if data.net_profit and i < len(data.net_profit):
                            ws.range(f'G{current_row}').value = data.net_profit[i]
                        else:
                            ws.range(f'G{current_row}').value = 0
                        
                        # Timestamp
                        ws.range(f'H{current_row}').value = datetime.now().isoformat()
                        
                        current_row += 1
            
            # Auto-fit columns
            ws.range('A:H').columns.autofit()
            
            logger.info(f"Updated Facts_Queries sheet with {len(scraped_data)} companies")
            return True
            
        except Exception as e:
            logger.error(f"Error updating Facts_Queries: {e}")
            return False
    
    def update_sector_sheets(self, scraped_data):
        """Update or create sector-specific sheets"""
        try:
            # Group data by sector
            sector_data = {}
            for data in scraped_data:
                sector = self.get_sector(data.ticker)
                if sector not in sector_data:
                    sector_data[sector] = []
                sector_data[sector].append(data)
            
            # Update each sector sheet
            for sector, companies in sector_data.items():
                self._update_single_sector_sheet(sector, companies)
            
            return True
            
        except Exception as e:
            logger.error(f"Error updating sector sheets: {e}")
            return False
    
    def _update_single_sector_sheet(self, sector_name, companies):
        """Update a single sector sheet with exact format matching existing sheets"""
        try:
            # Get or create sector sheet
            try:
                ws = self.wb.sheets[sector_name]
                logger.info(f"Found existing {sector_name} sheet")
            except:
                # Create new sector sheet based on existing template
                ws = self.wb.sheets.add(sector_name)
                self._setup_sector_sheet_template(ws, sector_name)
                logger.info(f"Created new {sector_name} sheet")
            
            # Process each company
            for company in companies:
                self._add_or_update_company_in_sector(ws, company, sector_name)
            
            logger.info(f"Updated {sector_name} sheet with {len(companies)} companies")
            
        except Exception as e:
            logger.error(f"Error updating {sector_name} sheet: {e}")
    
    def _add_or_update_company_in_sector(self, ws, company, sector_name):
        """Add or update a company in the sector sheet with exact formatting"""
        try:
            # Find if company already exists
            company_row = self._find_company_in_sector_sheet(ws, company.ticker)
            
            if company_row:
                # Update existing company
                logger.info(f"Updating existing company {company.ticker} in {sector_name}")
                self._update_existing_company_data(ws, company, company_row)
            else:
                # Add new company
                logger.info(f"Adding new company {company.ticker} to {sector_name}")
                self._add_new_company_to_sector(ws, company, sector_name)
                
        except Exception as e:
            logger.error(f"Error adding/updating {company.ticker} in {sector_name}: {e}")
    
    def _find_company_in_sector_sheet(self, ws, ticker):
        """Find if a company already exists in the sector sheet"""
        try:
            # Look through the sheet to find the ticker
            for row in range(2, 1000):  # Start from row 2, skip headers
                cell_value = ws.range(f'A{row}').value
                if cell_value is None:
                    break
                    
                # Check if this row contains the company name and ticker matches
                # Look for ticker in the row (could be in different columns)
                for col in range(1, 25):  # Check first 24 columns
                    try:
                        cell_val = ws.range(f'{chr(64+col)}{row}').value
                        if cell_val and str(cell_val).strip().upper() == ticker.upper():
                            return row
                    except:
                        continue
            return None
        except Exception as e:
            logger.error(f"Error finding company {ticker}: {e}")
            return None
    
    def _update_existing_company_data(self, ws, company, company_row):
        """Update existing company with new quarterly data"""
        try:
            # Get existing quarterly headers to understand the structure
            quarter_headers = []
            for col in range(3, 25):  # Check columns C onwards for quarter headers
                try:
                    header_val = ws.range(f'{chr(64+col)}{2}').value
                    if header_val and '-' in str(header_val):  # Looks like a date
                        quarter_headers.append((col, str(header_val)))
                except:
                    continue
            
            # Update with new quarterly data
            for i, quarter in enumerate(company.quarters):
                if i < len(company.sales):
                    # Find or add column for this quarter
                    quarter_col = self._find_or_add_quarter_column(ws, quarter, quarter_headers)
                    
                    if quarter_col:
                        # Update sales data
                        ws.range(f'{chr(64+quarter_col)}{company_row}').value = company.sales[i]
                        
                        # Update growth calculations if needed
                        self._update_growth_calculations(ws, company_row, quarter_col, company.sales, i)
            
            logger.info(f"Updated existing company data for {company.ticker}")
            
        except Exception as e:
            logger.error(f"Error updating existing company data: {e}")
    
    def _add_new_company_to_sector(self, ws, company, sector_name):
        """Add new company to sector sheet with exact formatting"""
        try:
            # Find the next available row
            next_row = self._find_next_available_row(ws)
            
            # Add company name in column A
            ws.range(f'A{next_row}').value = company.company_name
            
            # Get or create quarterly structure
            quarter_headers = self._get_or_create_quarter_headers(ws, company.quarters)
            
            # Add quarterly data
            for i, quarter in enumerate(company.quarters):
                if i < len(company.sales):
                    quarter_col = self._find_or_add_quarter_column(ws, quarter, quarter_headers)
                    if quarter_col:
                        ws.range(f'{chr(64+quarter_col)}{next_row}').value = company.sales[i]
            
            # Add Sales Growth YoY % row if this is the first company
            if next_row == 4:  # First data row
                self._add_growth_calculation_rows(ws, next_row)
            
            # Apply formatting
            self._apply_sector_sheet_formatting(ws, next_row, sector_name)
            
            logger.info(f"Added new company {company.ticker} to {sector_name}")
            
        except Exception as e:
            logger.error(f"Error adding new company: {e}")
    
    def _find_next_available_row(self, ws):
        """Find the next available row for adding data"""
        try:
            for row in range(4, 1000):  # Start from row 4 (after headers)
                if ws.range(f'A{row}').value is None:
                    return row
            return 4  # Default to row 4
        except:
            return 4
    
    def _get_or_create_quarter_headers(self, ws, quarters):
        """Get existing quarter headers or create new ones"""
        try:
            quarter_headers = []
            
            # Check existing headers in row 2
            for col in range(3, 25):
                try:
                    header_val = ws.range(f'{chr(64+col)}{2}').value
                    if header_val:
                        quarter_headers.append((col, str(header_val)))
                except:
                    continue
            
            # Add new quarters if needed
            next_col = len(quarter_headers) + 3  # Start after existing headers
            for quarter in quarters:
                if not any(quarter in header[1] for header in quarter_headers):
                    # Add new quarter header
                    ws.range(f'{chr(64+next_col)}{2}').value = quarter
                    quarter_headers.append((next_col, quarter))
                    next_col += 1
            
            return quarter_headers
            
        except Exception as e:
            logger.error(f"Error managing quarter headers: {e}")
            return []
    
    def _find_or_add_quarter_column(self, ws, quarter, quarter_headers):
        """Find existing quarter column or add new one"""
        try:
            # Look for existing quarter
            for col, header in quarter_headers:
                if quarter in header:
                    return col
            
            # Add new quarter column
            next_col = max([col for col, _ in quarter_headers]) + 1 if quarter_headers else 3
            ws.range(f'{chr(64+next_col)}{2}').value = quarter
            return next_col
            
        except Exception as e:
            logger.error(f"Error finding/adding quarter column: {e}")
            return None
    
    def _add_growth_calculation_rows(self, ws, data_row):
        """Add Sales Growth YoY % calculation row"""
        try:
            growth_row = data_row + 1
            ws.range(f'A{growth_row}').value = "Sales Growth(YoY) %"
            
            # Add YoY calculation formulas for each quarter column
            for col in range(3, 25):
                try:
                    header_val = ws.range(f'{chr(64+col)}{2}').value
                    if header_val:
                        # Add YoY calculation formula
                        # This would calculate YoY growth compared to same quarter previous year
                        ws.range(f'{chr(64+col)}{growth_row}').value = "N/A"  # Placeholder
                except:
                    continue
                    
        except Exception as e:
            logger.error(f"Error adding growth calculation rows: {e}")
    
    def _apply_sector_sheet_formatting(self, ws, row, sector_name):
        """Apply formatting to match existing sector sheets"""
        try:
            # Apply background colors and formatting similar to existing sheets
            # This would match the blue/gray color scheme from your image
            
            # Set row height
            ws.range(f'{row}:{row}').row_height = 20
            
            # Apply border formatting
            ws.range(f'A{row}:Z{row}').api.Borders.Weight = 1
            
            logger.info(f"Applied formatting to row {row} in {sector_name}")
            
        except Exception as e:
            logger.error(f"Error applying formatting: {e}")
    
    def _update_growth_calculations(self, ws, row, col, sales_data, quarter_index):
        """Update YoY growth calculations"""
        try:
            # Calculate YoY growth if we have enough data
            if quarter_index >= 4 and len(sales_data) > quarter_index:
                current_sales = sales_data[quarter_index]
                previous_year_sales = sales_data[quarter_index - 4]
                
                if previous_year_sales != 0:
                    yoy_growth = ((current_sales - previous_year_sales) / previous_year_sales) * 100
                    
                    # Update growth row (next row after data)
                    growth_row = row + 1
                    ws.range(f'{chr(64+col)}{growth_row}').value = f"{yoy_growth:.2f}%"
                    
        except Exception as e:
            logger.error(f"Error updating growth calculations: {e}")
    
    def _setup_sector_sheet_template(self, ws, sector_name):
        """Setup template for new sector sheet matching existing format"""
        try:
            # Set up the header structure to match your existing format
            # Row 1: Main header with sector name
            ws.range('A1').value = "Company"
            ws.range('B1').value = f"{sector_name} Stocks"
            
            # Merge cells for the main header (B1 across multiple columns)
            try:
                ws.range('B1:Z1').merge()
                ws.range('B1').api.HorizontalAlignment = -4108  # Center alignment
                ws.range('B1').api.Font.Bold = True
                ws.range('B1').color = (200, 220, 255)  # Light blue background
            except:
                pass
            
            # Row 2: Quarter headers (will be populated dynamically)
            # This row will contain the actual quarter dates like "Dec-21", "Mar-22", etc.
            
            # Row 3: Empty separator row (for formatting)
            
            # Set column A header
            ws.range('A1').api.Font.Bold = True
            ws.range('A1').color = (200, 220, 255)  # Light blue background
            
            # Set default column widths
            ws.range('A:A').column_width = 20  # Company name column
            ws.range('B:Z').column_width = 12  # Data columns
            
            # Apply borders to header area
            try:
                ws.range('A1:Z3').api.Borders.Weight = 1
            except:
                pass
            
            logger.info(f"Set up template for {sector_name} sheet")
            
        except Exception as e:
            logger.error(f"Error setting up sector sheet template: {e}")
    
    def update_dashboard(self, scraped_data):
        """Update ALL SIGNALS dashboard with BUY/SELL segregation"""
        try:
            # Get ALL SIGNALS sheet
            try:
                ws = self.wb.sheets['ALL SIGNALS']
            except:
                logger.error("ALL SIGNALS sheet not found")
                return False
            
            # Clear existing data (preserve structure)
            # Assuming BUY section starts at B4, SELL section at H4
            ws.range('B4:D20').clear_contents()  # BUY section
            ws.range('H4:J20').clear_contents()  # SELL section
            
            buy_row = 4
            sell_row = 4
            
            # Process each company
            for company in scraped_data:
                signal, reason = self._generate_signal(company)
                sector = self.get_sector(company.ticker)
                
                if signal == "BUY":
                    ws.range(f'B{buy_row}').value = company.company_name
                    ws.range(f'C{buy_row}').value = company.ticker
                    ws.range(f'D{buy_row}').value = sector
                    buy_row += 1
                elif signal == "SELL":
                    ws.range(f'H{sell_row}').value = company.company_name
                    ws.range(f'I{sell_row}').value = company.ticker
                    ws.range(f'J{sell_row}').value = sector
                    sell_row += 1
            
            logger.info("Updated ALL SIGNALS dashboard")
            return True
            
        except Exception as e:
            logger.error(f"Error updating dashboard: {e}")
            return False
    
    def _generate_signal(self, company):
        """Generate BUY/HOLD/SELL signal based on financial metrics"""
        try:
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
    
    def save_workbook(self):
        """Save the workbook"""
        try:
            if self.wb:
                self.wb.save()
                logger.info("Workbook saved successfully")
                return True
        except Exception as e:
            logger.error(f"Error saving workbook: {e}")
            return False
    
    def process_scraped_data(self, scraped_data):
        """Main method to process scraped data and update all sheets"""
        try:
            if not self.connect_to_workbook():
                return False
            
            logger.info(f"Processing {len(scraped_data)} companies")
            
            # Update all sheets
            success = True
            success &= self.update_facts_queries(scraped_data)
            success &= self.update_sector_sheets(scraped_data)
            success &= self.update_dashboard(scraped_data)
            
            if success:
                self.save_workbook()
                logger.info("All updates completed successfully")
            
            return success
            
        except Exception as e:
            logger.error(f"Error processing scraped data: {e}")
            return False

def main():
    """Test the client workbook handler"""
    # This would be called by the main scraping script
    handler = ClientWorkbookHandler("MYBINIYOGEXCEL.xlsm")
    
    # Test connection
    if handler.connect_to_workbook():
        print("✅ Successfully connected to client workbook")
    else:
        print("❌ Failed to connect to client workbook")

if __name__ == "__main__":
    main()
