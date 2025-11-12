#!/usr/bin/env python3
"""
Enhanced Client Workbook Handler for Row-Based Data Format
Handles comprehensive quarterly data with multiple rows per company
"""

import xlwings as xw
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple, Optional
from enhanced_screener_scraper import EnhancedQuarterlyData
from database_handler import ScreenerDatabase
from python_backend.config import DATABASE_CONFIG

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnhancedClientWorkbookHandler:
    """Enhanced handler for client workbook with comprehensive row-based data format"""
    
    def __init__(self, workbook_path: str):
        self.workbook_path = Path(workbook_path)
        self.wb = None
        self.app = None
        
        # Define the row structure for each company
        self.company_row_structure = [
            "Sales",
            "Sales Growth(YoY) %",
            "Sales Growth(QoQ) %",
            "Expenses",
            "Operating Profit",
            "OPM %",
            "Other Income",
            "Interest",
            "Depreciation", 
            "Profit before tax",
            "Tax %",
            "Net Profit",
            "EPS in Rs",
            "EPS Growth(YoY) %",
            "EPS Growth(QoQ) %"
        ]
        
        # Sector mapping
        self.sector_mapping = {
            'SWIGGY': 'FMCG', 'ZOMATO': 'FMCG', 'PAYTM': 'FinTech',
            'HDFCBANK': 'Banking', 'ICICIBANK': 'Banking', 'KOTAKBANK': 'Banking',
            'TCS': 'IT', 'INFY': 'IT', 'WIPRO': 'IT', 'HCLTECH': 'IT', 'TECHM': 'IT',
            'RELIANCE': 'Energy', 'ONGC': 'Energy', 'ADANIENT': 'Energy',
            'HINDUNILVR': 'FMCG', 'ITC': 'FMCG', 'NESTLEIND': 'FMCG',
            'MARUTI': 'Auto', 'TATAMOTORS': 'Auto',
            'CIPLA': 'Pharma', 'DRREDDY': 'Pharma',
            'HAL': 'Defence', 'BEL': 'Defence'
        }

    def _get_sector(self, ticker: str) -> str:
        """Get sector for a ticker"""
        return self.sector_mapping.get(ticker.upper(), 'Others')

    def _connect_to_existing_or_new(self) -> xw.App:
        """Attach to an existing Excel instance if available, else create a new hidden one."""
        try:
            app = xw.apps.active
            if app is not None:
                return app
        except Exception:
            pass
        return xw.App(visible=False, add_book=False)

    def _excel_ready(self) -> bool:
        """Best-effort check whether Excel is ready to accept COM calls."""
        try:
            return bool(self.app.api.Ready)
        except Exception:
            return True

    def _safe_write(self, ws: xw.Sheet, address: str, value, retries: int = 240, delay_s: float = 0.25) -> bool:
        """Write to Excel cell with retries to overcome Excel busy/edit mode (RPC_E_CALL_REJECTED)."""
        for attempt in range(retries):
            try:
                if not self._excel_ready():
                    raise RuntimeError('Excel not ready')
                ws.range(address).value = value
                return True
            except Exception as e:
                msg = str(e)
                busy = ('0x800ac472' in msg) or ('RPC_E_CALL_REJECTED' in msg) or ('not ready' in msg.lower())
                if busy:
                    if attempt % 10 == 0:
                        logger.warning(f"Excel busy on write {address}; retry {attempt}/{retries}")
                    time.sleep(delay_s)
                    continue
                logger.error(f"Write failed at {address}: {e}")
                return False
        logger.error(f"Excel busy timeout writing {address} after {retries} retries")
        return False

    def process_scraped_data(self, scraped_data: List[EnhancedQuarterlyData], update_sector_sheets: bool = False, 
                             update_dashboard: bool = False, write_to_database: bool = True, 
                             write_to_excel: bool = True) -> bool:
        """
        Process scraped data and update client workbook and/or database
        
        Args:
            scraped_data: List of EnhancedQuarterlyData objects
            update_sector_sheets: Whether to update sector sheets (deprecated with DB)
            update_dashboard: Whether to update dashboard (deprecated with DB)
            write_to_database: Write to database (default: True)
            write_to_excel: Write to Excel (default: True, for dual-write safety)
        """
        try:
            # Harden Excel automation against OLE busy/interactivity issues
            self.app = self._connect_to_existing_or_new()
            try:
                # Turn off interactivity and events to prevent RPC_E_CALL_REJECTED (0x800ac472)
                self.app.display_alerts = False
                self.app.screen_updating = False
                self.app.api.EnableEvents = False
                self.app.api.Interactive = False
            except Exception:
                pass

            # Open workbook in a controlled way
            # First try to attach to an already open workbook, otherwise open it
            self.wb = None
            try:
                for b in self.app.books:
                    if Path(b.fullname).resolve() == self.workbook_path.resolve():
                        self.wb = b
                        break
            except Exception:
                pass
            if not self.wb:
                self.wb = self.app.books.open(self.workbook_path, update_links=False, read_only=False)
            logger.info(f"Connected to workbook: {self.workbook_path.name}")

            logger.info(f"Processing {len(scraped_data)} companies with enhanced data")

            # Write to database if enabled
            if write_to_database and DATABASE_CONFIG.get('enabled', False):
                try:
                    db_path = DATABASE_CONFIG.get('database', 'screener_data.db')
                    db = ScreenerDatabase(db_path)
                    rows_inserted = db.insert_quarterly_data(scraped_data)
                    db.create_views()  # Create views for Excel queries
                    db.close()
                    logger.info(f"Written {rows_inserted} rows to database: {db_path}")
                except Exception as e:
                    logger.error(f"Error writing to database: {e}")
                    import traceback
                    logger.error(traceback.format_exc())
                    # Continue with Excel writing even if DB fails

            # Update Facts_Queries sheet with comprehensive data (dual-write mode)
            if write_to_excel:
                self._update_facts_queries_enhanced(scraped_data)

                # Optionally update sector sheets and dashboard (default off)
                # Note: With database architecture, sector sheets should refresh from DB
                if update_sector_sheets:
                    self._update_sector_sheets_enhanced(scraped_data)
                if update_dashboard:
                    self._update_dashboard_enhanced(scraped_data)

                self.wb.save()
                logger.info("Enhanced workbook saved successfully")

            return True
            
        except Exception as e:
            logger.error(f"Error processing enhanced scraped data: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
        finally:
            # Restore Excel state and clean up
            try:
                if self.app is not None:
                    try:
                        self.app.api.EnableEvents = True
                        self.app.api.Interactive = True
                    except Exception:
                        pass
                    try:
                        self.app.screen_updating = True
                        self.app.display_alerts = True
                    except Exception:
                        pass
            except Exception:
                pass
            if self.wb:
                try:
                    self.wb.close()
                except Exception:
                    pass
            if self.app:
                try:
                    self.app.quit()
                except Exception:
                    pass

    def _update_facts_queries_enhanced(self, scraped_data: List[EnhancedQuarterlyData]):
        """Update Facts_Queries sheet with comprehensive quarterly data"""
        try:
            ws = self.wb.sheets['Facts_Queries']
            
            # Find the last row with data
            last_row = 2  # Default to row 2 (after header)
            for row_num in range(1000, 1, -1):
                if ws.range(f'A{row_num}').value is not None:
                    last_row = row_num + 1
                    break

            logger.info(f"Appending enhanced data starting from row {last_row}")

            current_row = last_row
            for company_data in scraped_data:
                # Create multiple rows for each company (one per metric)
                for metric_name in self.company_row_structure:
                    for i, quarter in enumerate(company_data.quarters):
                        # Always append without duplicate checks (as requested)
                        metric_value = self._get_metric_value(company_data, metric_name, i)
                        self._safe_write(ws, f'A{current_row}', company_data.ticker)
                        self._safe_write(ws, f'B{current_row}', company_data.company_name)
                        self._safe_write(ws, f'C{current_row}', self._get_sector(company_data.ticker))
                        self._safe_write(ws, f'D{current_row}', quarter)
                        self._safe_write(ws, f'E{current_row}', metric_name)
                        self._safe_write(ws, f'F{current_row}', metric_value)
                        self._safe_write(ws, f'G{current_row}', company_data.scrape_timestamp)
                        current_row += 1

            rows_added = current_row - last_row
            logger.info(f"Updated Facts_Queries sheet with {rows_added} rows of enhanced data")

        except Exception as e:
            logger.error(f"Error updating Facts_Queries sheet: {e}")

    def _get_metric_value(self, company_data: EnhancedQuarterlyData, metric_name: str, quarter_index: int) -> float:
        """Get the value for a specific metric and quarter"""
        try:
            metric_mapping = {
                "Sales": company_data.sales,
                "Sales Growth(YoY) %": company_data.sales_yoy,
                "Sales Growth(QoQ) %": company_data.sales_qoq,
                "Expenses": company_data.expenses,
                "Operating Profit": company_data.operating_profit,
                "OPM %": company_data.opm_percent,
                "Other Income": company_data.other_income,
                "Interest": company_data.interest,
                "Depreciation": company_data.depreciation,
                "Profit before tax": company_data.profit_before_tax,
                "Tax %": company_data.tax_percent,
                "Net Profit": company_data.net_profit,
                "EPS in Rs": company_data.eps,
                "EPS Growth(YoY) %": company_data.eps_yoy,
                "EPS Growth(QoQ) %": company_data.eps_qoq
            }
            
            metric_data = metric_mapping.get(metric_name, [])
            if quarter_index < len(metric_data):
                return metric_data[quarter_index]
            return 0.0
            
        except Exception as e:
            logger.error(f"Error getting metric value for {metric_name}: {e}")
            return 0.0

    def _update_sector_sheets_enhanced(self, scraped_data: List[EnhancedQuarterlyData]):
        """Update sector sheets with row-based format"""
        try:
            # Group data by sector
            sector_data: Dict[str, List[EnhancedQuarterlyData]] = {}
            for data in scraped_data:
                sector = self._get_sector(data.ticker)
                if sector not in sector_data:
                    sector_data[sector] = []
                sector_data[sector].append(data)

            # Update each sector sheet
            for sector, companies in sector_data.items():
                self._update_single_sector_sheet_enhanced(sector, companies)

        except Exception as e:
            logger.error(f"Error updating sector sheets: {e}")

    def _update_single_sector_sheet_enhanced(self, sector_name: str, companies: List[EnhancedQuarterlyData]):
        """Update a single sector sheet with comprehensive row-based format"""
        try:
            # Get or create sector sheet
            try:
                ws = self.wb.sheets[sector_name]
                logger.info(f"Found existing {sector_name} sheet")
            except:
                # Create new sector sheet
                ws = self.wb.sheets.add(sector_name)
                self._setup_enhanced_sector_sheet_template(ws, sector_name)
                logger.info(f"Created new {sector_name} sheet")
            
            # Process each company
            for company in companies:
                self._add_or_update_company_enhanced(ws, company, sector_name)
            
            logger.info(f"Updated {sector_name} sheet with {len(companies)} companies using enhanced format")
            
        except Exception as e:
            logger.error(f"Error updating {sector_name} sheet: {e}")

    def _setup_enhanced_sector_sheet_template(self, ws: xw.Sheet, sector_name: str):
        """Setup template for new sector sheet with row-based format"""
        try:
            # Set up headers
            ws.range('A1').value = "Company"
            ws.range('B1').value = "Metric"
            
            # Add quarter headers starting from column C
            # These will be populated dynamically when data is added
            
            # Apply formatting
            ws.range('A1:B1').api.Font.Bold = True
            ws.range('A1:B1').color = (200, 220, 255)  # Light blue background
            
            # Set column widths
            ws.range('A:A').column_width = 25  # Company name column
            ws.range('B:B').column_width = 20  # Metric name column
            ws.range('C:Z').column_width = 12  # Data columns
            
            logger.info(f"Set up enhanced template for {sector_name} sheet")
            
        except Exception as e:
            logger.error(f"Error setting up enhanced sector sheet template: {e}")

    def _add_or_update_company_enhanced(self, ws: xw.Sheet, company: EnhancedQuarterlyData, sector_name: str):
        """Add or update a company with comprehensive row-based data"""
        try:
            # Find if company already exists
            company_start_row = self._find_company_start_row(ws, company.ticker)
            
            if company_start_row:
                # Update existing company
                logger.info(f"Updating existing company {company.ticker} in {sector_name}")
                self._update_existing_company_enhanced(ws, company, company_start_row)
            else:
                # Add new company
                logger.info(f"Adding new company {company.ticker} to {sector_name}")
                self._add_new_company_enhanced(ws, company, sector_name)
                
        except Exception as e:
            logger.error(f"Error adding/updating {company.ticker} in {sector_name}: {e}")

    def _find_company_start_row(self, ws: xw.Sheet, ticker: str) -> Optional[int]:
        """Find the starting row for a company (first metric row)"""
        try:
            for row in range(3, 1000):  # Start from row 3, skip headers
                cell_value = ws.range(f'A{row}').value
                if cell_value and str(cell_value).strip().upper() == ticker.upper():
                    return row
            return None
        except Exception as e:
            logger.error(f"Error finding company {ticker}: {e}")
            return None

    def _add_new_company_enhanced(self, ws: xw.Sheet, company: EnhancedQuarterlyData, sector_name: str):
        """Add new company with comprehensive row-based format"""
        try:
            # Find the next available row
            next_row = self._find_next_available_row_enhanced(ws)
            
            # Ensure quarter headers exist
            self._ensure_quarter_headers(ws, company.quarters)
            
            # Add all metric rows for this company
            current_row = next_row
            for metric_name in self.company_row_structure:
                # Add company name in first column (only for first row)
                if metric_name == self.company_row_structure[0]:
                    self._safe_write(ws, f'A{current_row}', company.company_name)
                else:
                    self._safe_write(ws, f'A{current_row}', "")  # Empty for subsequent rows
                
                # Add metric name in second column
                self._safe_write(ws, f'B{current_row}', metric_name)
                
                # Add quarterly data starting from column C
                for i, quarter in enumerate(company.quarters):
                    quarter_col = self._get_quarter_column(ws, quarter)
                    if quarter_col:
                        metric_value = self._get_metric_value(company, metric_name, i)
                        self._safe_write(ws, f'{chr(64+quarter_col)}{current_row}', metric_value)
                        # Debug log for first few cells
                        if i < 3:
                            logger.info(f"WRITE DEBUG {company.ticker} row={current_row} metric='{metric_name}' quarter='{quarter}' col={quarter_col} val={metric_value}")
                
                current_row += 1
            
            # Apply formatting
            self._apply_company_formatting(ws, next_row, current_row - 1)
            
            logger.info(f"Added new company {company.ticker} with {len(self.company_row_structure)} metric rows")
            
        except Exception as e:
            logger.error(f"Error adding new company: {e}")

    def _find_next_available_row_enhanced(self, ws: xw.Sheet) -> int:
        """Find the next available row for adding data"""
        try:
            for row in range(3, 1000):  # Start from row 3 (after headers)
                if ws.range(f'A{row}').value is None and ws.range(f'B{row}').value is None:
                    return row
            return 3  # Default to row 3
        except:
            return 3

    def _ensure_quarter_headers(self, ws: xw.Sheet, quarters: List[str]):
        """Ensure quarter headers exist in row 1"""
        try:
            current_col = 3  # Start from column C
            
            for quarter in quarters:
                # Check if quarter already exists
                quarter_col = self._get_quarter_column(ws, quarter)
                if not quarter_col:
                    # Add new quarter header
                    ws.range(f'{chr(64+current_col)}1').value = quarter
                    ws.range(f'{chr(64+current_col)}1').api.Font.Bold = True
                    ws.range(f'{chr(64+current_col)}1').color = (200, 220, 255)
                    current_col += 1
                else:
                    current_col = max(current_col, quarter_col + 1)
                    
        except Exception as e:
            logger.error(f"Error ensuring quarter headers: {e}")

    def _get_quarter_column(self, ws: xw.Sheet, quarter: str) -> Optional[int]:
        """Get the column number for a specific quarter"""
        try:
            target = self._normalize_quarter_label(quarter)
            for col in range(3, 26):  # Check columns C through Z
                header_val = ws.range(f'{chr(64+col)}1').value
                if not header_val:
                    continue
                header_norm = self._normalize_quarter_label(str(header_val))
                if header_norm == target:
                    return col
            return None
        except Exception as e:
            logger.error(f"Error getting quarter column: {e}")
            return None

    def _normalize_quarter_label(self, label: str) -> str:
        """Normalize labels like 'Sep 2024', 'Sep-24', '2024 Sep' to a common 'Mon-YY' form."""
        try:
            s = label.strip().replace('\u00a0', ' ')
            s = s.replace('/', '-').replace('–', '-').replace('--', '-')
            parts = s.replace('-', ' ').split()
            months = {
                'JAN': 'Jan','FEB': 'Feb','MAR': 'Mar','APR': 'Apr','MAY': 'May','JUN': 'Jun',
                'JUL': 'Jul','AUG': 'Aug','SEP': 'Sep','SEPT': 'Sep','OCT': 'Oct','NOV': 'Nov','DEC': 'Dec'
            }
            mon = None
            yr = None
            for p in parts:
                up = p.upper()
                if up in months:
                    mon = months[up]
                elif p.isdigit() and len(p) in (2,4):
                    y = int(p)
                    yr = y % 100 if y > 100 else y
            if mon is not None and yr is not None:
                return f"{mon}-{yr:02d}"
        except Exception:
            pass
        return label.strip()

    def _apply_company_formatting(self, ws: xw.Sheet, start_row: int, end_row: int):
        """Apply formatting to company rows"""
        try:
            # Apply borders
            ws.range(f'A{start_row}:Z{end_row}').api.Borders.Weight = 1
            
            # Set row height
            for row in range(start_row, end_row + 1):
                ws.range(f'{row}:{row}').row_height = 18
                
        except Exception as e:
            logger.error(f"Error applying formatting: {e}")

    def _update_existing_company_enhanced(self, ws: xw.Sheet, company: EnhancedQuarterlyData, start_row: int):
        """Update existing company with new quarterly data"""
        try:
            # Ensure quarter headers exist
            self._ensure_quarter_headers(ws, company.quarters)
            
            # Update each metric row
            current_row = start_row
            for metric_name in self.company_row_structure:
                # Update quarterly data for this metric
                for i, quarter in enumerate(company.quarters):
                    quarter_col = self._get_quarter_column(ws, quarter)
                    if quarter_col:
                        metric_value = self._get_metric_value(company, metric_name, i)
                        ws.range(f'{chr(64+quarter_col)}{current_row}').value = metric_value
                        if i < 3:
                            logger.info(f"UPDATE DEBUG {company.ticker} row={current_row} metric='{metric_name}' quarter='{quarter}' col={quarter_col} val={metric_value}")
                
                current_row += 1
            
            logger.info(f"Updated existing company {company.ticker} with enhanced data")
            
        except Exception as e:
            logger.error(f"Error updating existing company: {e}")

    def _update_dashboard_enhanced(self, scraped_data: List[EnhancedQuarterlyData]):
        """Update ALL SIGNALS dashboard with enhanced data"""
        try:
            ws = self.wb.sheets['ALL SIGNALS']
            
            # Find the last row in the dashboard
            last_row = 2
            for row_num in range(1000, 1, -1):
                if ws.range(f'A{row_num}').value is not None:
                    last_row = row_num + 1
                    break
            
            current_row = last_row
            for company in scraped_data:
                signal, reason = self._generate_enhanced_signal(company)
                
                # Get latest quarter data
                latest_quarter = company.quarters[-1] if company.quarters else "N/A"
                latest_sales = company.sales[-1] if company.sales else 0
                latest_eps = company.eps[-1] if company.eps else 0
                latest_sales_yoy = company.sales_yoy[-1] if company.sales_yoy else 0
                latest_eps_yoy = company.eps_yoy[-1] if company.eps_yoy else 0
                
                # Append to the dashboard
                ws.range(f'A{current_row}').value = company.company_name
                ws.range(f'B{current_row}').value = company.ticker
                ws.range(f'C{current_row}').value = self._get_sector(company.ticker)
                ws.range(f'D{current_row}').value = latest_quarter
                ws.range(f'E{current_row}').value = latest_sales
                ws.range(f'F{current_row}').value = latest_eps
                ws.range(f'G{current_row}').value = latest_sales_yoy
                ws.range(f'H{current_row}').value = latest_eps_yoy
                ws.range(f'I{current_row}').value = signal
                ws.range(f'J{current_row}').value = reason
                
                # Apply color coding
                signal_cell = ws.range(f'I{current_row}')
                if signal == "BUY":
                    signal_cell.color = (144, 238, 144)  # Light green
                elif signal == "SELL":
                    signal_cell.color = (255, 182, 193)  # Light pink
                else:
                    signal_cell.color = (255, 255, 224)  # Light yellow
                
                current_row += 1
            
            logger.info("Updated ALL SIGNALS dashboard with enhanced data")
            
        except Exception as e:
            logger.error(f"Error updating dashboard: {e}")

    def _generate_enhanced_signal(self, company: EnhancedQuarterlyData) -> Tuple[str, str]:
        """Generate BUY/HOLD/SELL signal based on enhanced financial metrics"""
        try:
            if not company.sales_yoy or not company.eps_yoy:
                return "HOLD", "Insufficient growth data"

            latest_sales_yoy = company.sales_yoy[-1] if company.sales_yoy else 0
            latest_eps_yoy = company.eps_yoy[-1] if company.eps_yoy else 0
            latest_opm = company.opm_percent[-1] if company.opm_percent else 0

            # Enhanced signal logic
            if latest_sales_yoy > 20 and latest_eps_yoy > 15 and latest_opm > 15:
                return "BUY", f"Strong growth: Sales {latest_sales_yoy:.1f}%, EPS {latest_eps_yoy:.1f}%, OPM {latest_opm:.1f}%"
            elif latest_sales_yoy > 10 and latest_eps_yoy > 10:
                return "BUY", f"Good growth: Sales {latest_sales_yoy:.1f}%, EPS {latest_eps_yoy:.1f}%"
            elif latest_sales_yoy < -10 or latest_eps_yoy < -15:
                return "SELL", f"Poor performance: Sales {latest_sales_yoy:.1f}%, EPS {latest_eps_yoy:.1f}%"
            elif latest_sales_yoy < 0 and latest_eps_yoy < 0:
                return "SELL", f"Negative growth: Sales {latest_sales_yoy:.1f}%, EPS {latest_eps_yoy:.1f}%"
            else:
                return "HOLD", f"Moderate performance: Sales {latest_sales_yoy:.1f}%, EPS {latest_eps_yoy:.1f}%"

        except Exception as e:
            logger.error(f"Error generating enhanced signal: {e}")
            return "HOLD", "Error in analysis"

def test_enhanced_client_integration():
    """Test the enhanced client workbook integration"""
    
    print("Testing Enhanced Client Workbook Integration")
    print("=" * 50)
    
    # Check if client workbook exists
    client_workbook_path = Path("excel_frontend/MYBINIYOGEXCEL.xlsm")
    
    if not client_workbook_path.exists():
        print("Client workbook not found. Please ensure MYBINIYOGEXCEL.xlsm is in excel_frontend/")
        return False
    
    # Create sample enhanced data
    from datetime import datetime
    
    sample_data = EnhancedQuarterlyData(
        ticker="TCS",
        company_name="Tata Consultancy Services Ltd.",
        sector="IT",
        quarters=["Dec-23", "Mar-24", "Jun-24", "Sep-24", "Dec-24"],
        sales=[50000.0, 51000.0, 52000.0, 53000.0, 54000.0],
        sales_yoy=[10.5, 12.3, 15.2, 18.1, 20.4],
        sales_qoq=[2.1, 2.0, 1.9, 1.9, 1.9],
        expenses=[35000.0, 35500.0, 36000.0, 36500.0, 37000.0],
        operating_profit=[15000.0, 15500.0, 16000.0, 16500.0, 17000.0],
        opm_percent=[30.0, 30.4, 30.8, 31.1, 31.5],
        other_income=[500.0, 520.0, 540.0, 560.0, 580.0],
        interest=[100.0, 105.0, 110.0, 115.0, 120.0],
        depreciation=[800.0, 820.0, 840.0, 860.0, 880.0],
        profit_before_tax=[14700.0, 15195.0, 15690.0, 16185.0, 16680.0],
        tax_percent=[25.0, 25.0, 25.0, 25.0, 25.0],
        net_profit=[11025.0, 11396.0, 11768.0, 12139.0, 12510.0],
        eps=[500.0, 515.0, 530.0, 545.0, 560.0],
        eps_yoy=[8.5, 10.2, 12.8, 15.5, 18.2],
        eps_qoq=[1.8, 3.0, 2.9, 2.8, 2.8],
        scrape_timestamp=datetime.now().isoformat()
    )
    
    # Test the enhanced handler
    try:
        handler = EnhancedClientWorkbookHandler("excel_frontend/MYBINIYOGEXCEL.xlsm")
        success = handler.process_scraped_data([sample_data])
        
        if success:
            print("Enhanced client workbook integration test PASSED")
            return True
        else:
            print("Enhanced client workbook integration test FAILED")
            return False
            
    except Exception as e:
        print(f"Enhanced client workbook integration test ERROR: {e}")
        return False

if __name__ == "__main__":
    test_enhanced_client_integration()
