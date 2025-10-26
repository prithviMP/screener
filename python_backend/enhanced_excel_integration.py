#!/usr/bin/env python3
"""
Enhanced Excel Integration - Proper sector-wise data filling
This module handles writing scraped data directly to Excel workbook with proper sector organization
"""

import pandas as pd
import openpyxl
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.worksheet.protection import SheetProtection
import os
import sys
from datetime import datetime
import logging

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from screener_scraper import ScreenerScraper

logger = logging.getLogger(__name__)

class EnhancedExcelIntegration:
    """Enhanced Excel integration with proper sector-wise data filling"""
    
    def __init__(self, workbook_path="excel_frontend/QuarterlyDataAutomation.xlsm"):
        self.workbook_path = workbook_path
        self.wb = None
        self.facts_sheet = None
        
        # Company to sector mapping
        self.sector_mapping = {
            # Banking
            'HDFCBANK': 'Banking', 'ICICIBANK': 'Banking', 'KOTAKBANK': 'Banking', 
            'SBIN': 'Banking', 'AXISBANK': 'Banking', 'INDUSINDBK': 'Banking',
            'BANDHANBNK': 'Banking', 'FEDERALBNK': 'Banking',
            
            # IT
            'TCS': 'IT', 'INFY': 'IT', 'WIPRO': 'IT', 'HCLTECH': 'IT', 'TECHM': 'IT',
            'MINDTREE': 'IT', 'LTI': 'IT', 'PERSISTENT': 'IT',
            
            # Oil & Gas / Energy
            'RELIANCE': 'Energy', 'ONGC': 'Energy', 'IOC': 'Energy', 'BPCL': 'Energy', 
            'HPCL': 'Energy', 'GAIL': 'Energy', 'PETRONET': 'Energy',
            
            # FMCG
            'HINDUNILVR': 'FMCG', 'ITC': 'FMCG', 'NESTLEIND': 'FMCG', 'DABUR': 'FMCG', 
            'MARICO': 'FMCG', 'GODREJCP': 'FMCG', 'BRITANNIA': 'FMCG',
            
            # Auto
            'MARUTI': 'Auto', 'TATAMOTORS': 'Auto', 'M&M': 'Auto', 'BAJAJ-AUTO': 'Auto', 
            'HEROMOTOCO': 'Auto', 'EICHERMOT': 'Auto', 'BOSCHLTD': 'Auto',
            
            # Pharma
            'SUNPHARMA': 'Pharma', 'DRREDDY': 'Pharma', 'CIPLA': 'Pharma', 
            'DIVISLAB': 'Pharma', 'BIOCON': 'Pharma', 'LUPIN': 'Pharma',
            
            # Others (will be mapped to specific sectors)
            'BHARTIARTL': 'Telecom', 'ASIANPAINT': 'Paints', 'TITAN': 'Jewellery', 
            'ULTRACEMCO': 'Cement', 'POWERGRID': 'Power', 'NTPC': 'Power',
            'COALINDIA': 'Mining', 'TATASTEEL': 'Steel', 'JSWSTEEL': 'Steel'
        }
        
        # Available sector sheets in Excel
        self.available_sectors = ['Defence', 'Banking', 'FMCG', 'IT', 'Pharma', 'Auto', 'Energy']
        
    def load_workbook(self):
        """Load the Excel workbook"""
        try:
            if os.path.exists(self.workbook_path):
                self.wb = load_workbook(self.workbook_path)
                logger.info(f"Loaded existing workbook: {self.workbook_path}")
            else:
                logger.error(f"Workbook not found: {self.workbook_path}")
                return False
                
            # Get the Facts_Queries sheet
            if 'Facts_Queries' in self.wb.sheetnames:
                self.facts_sheet = self.wb['Facts_Queries']
            else:
                logger.error("Facts_Queries sheet not found")
                return False
                
            return True
        except Exception as e:
            logger.error(f"Error loading workbook: {e}")
            return False
    
    def save_workbook(self):
        """Save the workbook"""
        try:
            self.wb.save(self.workbook_path)
            logger.info(f"Workbook saved: {self.workbook_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving workbook: {e}")
            return False
    
    def get_company_sector(self, ticker):
        """Get the sector for a company ticker"""
        return self.sector_mapping.get(ticker, 'Others')
    
    def clear_facts_sheet(self):
        """Clear existing data from Facts_Queries sheet"""
        try:
            # Clear all data except headers
            for row in range(2, self.facts_sheet.max_row + 1):
                for col in range(1, self.facts_sheet.max_column + 1):
                    self.facts_sheet.cell(row=row, column=col).value = None
            
            logger.info("Cleared existing data from Facts_Queries sheet")
            return True
        except Exception as e:
            logger.error(f"Error clearing facts sheet: {e}")
            return False
    
    def write_scraped_data(self, scraped_data):
        """Write scraped data to Facts_Queries sheet"""
        try:
            if not scraped_data:
                logger.warning("No data to write")
                return False
            
            # Convert to DataFrame
            df = self._convert_to_dataframe(scraped_data)
            
            # Clear existing data
            self.clear_facts_sheet()
            
            # Write headers
            headers = ['Ticker', 'Company_Name', 'Sector', 'Quarter', 'Sales', 'EPS', 'Net_Profit', 'Scrape_Timestamp']
            for col, header in enumerate(headers, 1):
                cell = self.facts_sheet.cell(row=1, column=col)
                cell.value = header
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Write data
            for row_idx, (_, row) in enumerate(df.iterrows(), 2):
                for col_idx, value in enumerate(row, 1):
                    cell = self.facts_sheet.cell(row=row_idx, column=col_idx)
                    cell.value = value
                    if col_idx in [5, 6, 7]:  # Sales, EPS, Net_Profit columns
                        cell.number_format = '#,##0.00'
            
            # Auto-adjust column widths
            for column in self.facts_sheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                self.facts_sheet.column_dimensions[column_letter].width = adjusted_width
            
            logger.info(f"Written {len(df)} records to Facts_Queries sheet")
            return True
            
        except Exception as e:
            logger.error(f"Error writing data to Excel: {e}")
            return False
    
    def _convert_to_dataframe(self, scraped_data):
        """Convert scraped data to DataFrame"""
        records = []
        
        for data in scraped_data:
            # Determine sector
            sector = self.get_company_sector(data.ticker)
            
            for i, quarter in enumerate(data.quarters):
                record = {
                    'Ticker': data.ticker,
                    'Company_Name': data.company_name,
                    'Sector': sector,
                    'Quarter': quarter,
                    'Sales': data.sales[i] if i < len(data.sales) else None,
                    'EPS': data.eps[i] if i < len(data.eps) else None,
                    'Net_Profit': data.net_profit[i] if i < len(data.net_profit) else None,
                    'Scrape_Timestamp': data.scrape_timestamp
                }
                records.append(record)
        
        return pd.DataFrame(records)
    
    def update_sector_sheets(self, scraped_data):
        """Update individual sector sheets with data"""
        try:
            # Group data by sector
            sector_data = {}
            for data in scraped_data:
                sector = self.get_company_sector(data.ticker)
                if sector not in sector_data:
                    sector_data[sector] = []
                sector_data[sector].append(data)
            
            # Update each sector sheet
            for sector, companies in sector_data.items():
                if sector in self.available_sectors and sector in self.wb.sheetnames:
                    self._update_sector_sheet(sector, companies)
                    logger.info(f"Updated {sector} sheet with {len(companies)} companies")
                else:
                    # Create Others sheet if needed
                    if sector not in self.wb.sheetnames:
                        self._create_others_sheet(sector, companies)
                    else:
                        self._update_sector_sheet(sector, companies)
                    logger.info(f"Updated {sector} sheet with {len(companies)} companies")
            
            return True
            
        except Exception as e:
            logger.error(f"Error updating sector sheets: {e}")
            return False
    
    def _create_others_sheet(self, sector_name, companies):
        """Create a new sheet for sectors not in the main list"""
        try:
            ws = self.wb.create_sheet(sector_name)
            self._update_sector_sheet(sector_name, companies)
            logger.info(f"Created new sheet: {sector_name}")
        except Exception as e:
            logger.error(f"Error creating {sector_name} sheet: {e}")
    
    def _update_sector_sheet(self, sector, companies):
        """Update a specific sector sheet with detailed quarterly data"""
        try:
            ws = self.wb[sector]
            
            # Clear existing data
            for row in range(1, ws.max_row + 1):
                for col in range(1, ws.max_column + 1):
                    ws.cell(row=row, column=col).value = None
            
            # Set up headers
            headers = ['Company', 'Ticker', 'Latest Quarter', 'Sales (Cr)', 'YoY Sales %', 'QoQ Sales %', 
                      'EPS (Rs)', 'YoY EPS %', 'QoQ EPS %', 'Net Profit (Cr)', 'Signal', 'Reason']
            
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col)
                cell.value = header
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Add company data
            for row_idx, company in enumerate(companies, 2):
                # Basic info
                ws.cell(row=row_idx, column=1, value=company.company_name)
                ws.cell(row=row_idx, column=2, value=company.ticker)
                
                if company.quarters:
                    ws.cell(row=row_idx, column=3, value=company.quarters[-1])
                
                if company.sales:
                    ws.cell(row=row_idx, column=4, value=company.sales[-1])
                    # Add YoY and QoQ formulas
                    if len(company.sales) >= 4:
                        # YoY formula (current vs same quarter last year)
                        ws.cell(row=row_idx, column=5, value=f"=IFERROR((D{row_idx}-D{row_idx-4})/D{row_idx-4}*100,\"N/A\")")
                    if len(company.sales) >= 2:
                        # QoQ formula (current vs previous quarter)
                        ws.cell(row=row_idx, column=6, value=f"=IFERROR((D{row_idx}-D{row_idx-1})/D{row_idx-1}*100,\"N/A\")")
                
                if company.eps:
                    ws.cell(row=row_idx, column=7, value=company.eps[-1])
                    # Add YoY and QoQ formulas for EPS
                    if len(company.eps) >= 4:
                        ws.cell(row=row_idx, column=8, value=f"=IFERROR((G{row_idx}-G{row_idx-4})/G{row_idx-4}*100,\"N/A\")")
                    if len(company.eps) >= 2:
                        ws.cell(row=row_idx, column=9, value=f"=IFERROR((G{row_idx}-G{row_idx-1})/G{row_idx-1}*100,\"N/A\")")
                
                if company.net_profit:
                    ws.cell(row=row_idx, column=10, value=company.net_profit[-1])
                
                # Generate signal
                signal, reason = self._generate_signal(company)
                ws.cell(row=row_idx, column=11, value=signal)
                ws.cell(row=row_idx, column=12, value=reason)
                
                # Color code the signal
                signal_cell = ws.cell(row=row_idx, column=11)
                if signal == "BUY":
                    signal_cell.fill = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
                elif signal == "SELL":
                    signal_cell.fill = PatternFill(start_color="FFB6C1", end_color="FFB6C1", fill_type="solid")
                else:
                    signal_cell.fill = PatternFill(start_color="FFFFE0", end_color="FFFFE0", fill_type="solid")
            
            # Add quarterly data table for each company
            self._add_quarterly_tables(ws, companies, len(companies) + 3)
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            logger.info(f"Updated {sector} sheet with {len(companies)} companies")
            
        except Exception as e:
            logger.error(f"Error updating {sector} sheet: {e}")
    
    def _add_quarterly_tables(self, ws, companies, start_row):
        """Add detailed quarterly data tables for each company"""
        try:
            current_row = start_row
            
            for company in companies:
                # Company header
                ws.cell(row=current_row, column=1, value=f"{company.company_name} ({company.ticker}) - Quarterly Data")
                ws.cell(row=current_row, column=1).font = Font(bold=True, size=12)
                ws.cell(row=current_row, column=1).fill = PatternFill(start_color="D3D3D3", end_color="D3D3D3", fill_type="solid")
                current_row += 1
                
                # Quarterly data headers
                headers = ['Quarter', 'Sales (Cr)', 'EPS (Rs)', 'Net Profit (Cr)', 'Sales Growth %', 'EPS Growth %']
                for col, header in enumerate(headers, 1):
                    cell = ws.cell(row=current_row, column=col, value=header)
                    cell.font = Font(bold=True)
                    cell.fill = PatternFill(start_color="E6E6FA", end_color="E6E6FA", fill_type="solid")
                current_row += 1
                
                # Add quarterly data
                for i, quarter in enumerate(company.quarters):
                    ws.cell(row=current_row, column=1, value=quarter)
                    
                    if i < len(company.sales):
                        ws.cell(row=current_row, column=2, value=company.sales[i])
                    if i < len(company.eps):
                        ws.cell(row=current_row, column=3, value=company.eps[i])
                    if i < len(company.net_profit):
                        ws.cell(row=current_row, column=4, value=company.net_profit[i])
                    
                    # Growth calculations
                    if i > 0 and i < len(company.sales):
                        sales_growth = ((company.sales[i] - company.sales[i-1]) / company.sales[i-1]) * 100
                        ws.cell(row=current_row, column=5, value=f"{sales_growth:+.1f}%")
                    
                    if i > 0 and i < len(company.eps):
                        eps_growth = ((company.eps[i] - company.eps[i-1]) / company.eps[i-1]) * 100
                        ws.cell(row=current_row, column=6, value=f"{eps_growth:+.1f}%")
                    
                    current_row += 1
                
                # Add spacing between companies
                current_row += 2
                
        except Exception as e:
            logger.error(f"Error adding quarterly tables: {e}")
    
    def _generate_signal(self, company):
        """Generate BUY/SELL/OTHER signal for a company"""
        try:
            if len(company.sales) >= 2 and len(company.eps) >= 2:
                # Calculate QoQ growth
                sales_growth = ((company.sales[-1] - company.sales[-2]) / company.sales[-2]) * 100
                eps_growth = ((company.eps[-1] - company.eps[-2]) / company.eps[-2]) * 100
                
                # Signal logic
                if sales_growth > 10 and eps_growth > 5:
                    return "BUY", f"Sales +{sales_growth:.1f}%, EPS +{eps_growth:.1f}%"
                elif sales_growth < -5 or eps_growth < -5:
                    return "SELL", f"Sales {sales_growth:+.1f}%, EPS {eps_growth:+.1f}%"
                else:
                    return "OTHER", f"Sales {sales_growth:+.1f}%, EPS {eps_growth:+.1f}%"
            else:
                return "INSUFFICIENT DATA", "Need at least 2 quarters"
        except:
            return "ERROR", "Calculation error"
    
    def update_dashboard(self, scraped_data):
        """Update the Dashboard with current signals"""
        try:
            if 'Dashboard' not in self.wb.sheetnames:
                logger.error("Dashboard sheet not found")
                return False
            
            ws = self.wb['Dashboard']
            
            # Clear existing data
            for row in range(2, ws.max_row + 1):
                for col in range(1, ws.max_column + 1):
                    ws.cell(row=row, column=col).value = None
            
            # Set up headers
            headers = ['Company', 'Ticker', 'Sector', 'Latest Quarter', 'Sales (Cr)', 'EPS (Rs)', 'Signal', 'Reason']
            
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col)
                cell.value = header
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Add company data
            for row_idx, company in enumerate(scraped_data, 2):
                sector = self.get_company_sector(company.ticker)
                
                ws.cell(row=row_idx, column=1, value=company.company_name)
                ws.cell(row=row_idx, column=2, value=company.ticker)
                ws.cell(row=row_idx, column=3, value=sector)
                
                if company.quarters:
                    ws.cell(row=row_idx, column=4, value=company.quarters[-1])
                
                if company.sales:
                    ws.cell(row=row_idx, column=5, value=company.sales[-1])
                
                if company.eps:
                    ws.cell(row=row_idx, column=6, value=company.eps[-1])
                
                signal, reason = self._generate_signal(company)
                ws.cell(row=row_idx, column=7, value=signal)
                ws.cell(row=row_idx, column=8, value=reason)
                
                # Color code the signal
                signal_cell = ws.cell(row=row_idx, column=7)
                if signal == "BUY":
                    signal_cell.fill = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
                elif signal == "SELL":
                    signal_cell.fill = PatternFill(start_color="FFB6C1", end_color="FFB6C1", fill_type="solid")
                else:
                    signal_cell.fill = PatternFill(start_color="FFFFE0", end_color="FFFFE0", fill_type="solid")
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            logger.info("Updated Dashboard with current signals")
            return True
            
        except Exception as e:
            logger.error(f"Error updating Dashboard: {e}")
            return False
    
    def log_update(self, scraped_data, success_count, failed_count):
        """Log the update in the Log sheet"""
        try:
            if 'Log' not in self.wb.sheetnames:
                logger.warning("Log sheet not found")
                return False
            
            ws = self.wb['Log']
            
            # Find next empty row
            next_row = ws.max_row + 1
            
            # Add log entry
            ws.cell(row=next_row, column=1, value=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            ws.cell(row=next_row, column=2, value="Data Update")
            ws.cell(row=next_row, column=3, value=f"Success: {success_count}, Failed: {failed_count}")
            ws.cell(row=next_row, column=4, value=f"Total Records: {sum(len(data.quarters) for data in scraped_data)}")
            
            logger.info("Logged update in Log sheet")
            return True
            
        except Exception as e:
            logger.error(f"Error logging update: {e}")
            return False

def main():
    """Main function to test enhanced Excel integration"""
    print("🔗 Testing Enhanced Excel Integration")
    print("=" * 50)
    
    # Initialize Excel integration
    excel = EnhancedExcelIntegration()
    
    # Load workbook
    if not excel.load_workbook():
        print("❌ Failed to load workbook")
        return False
    
    # Initialize scraper
    scraper = ScreenerScraper()
    
    # Test companies
    test_companies = ['RELIANCE', 'TCS', 'INFY', 'HINDUNILVR', 'ITC']
    
    print(f"📊 Scraping {len(test_companies)} companies...")
    scraped_data = scraper.scrape_multiple_companies(test_companies)
    
    if scraped_data:
        print(f"✅ Successfully scraped {len(scraped_data)} companies")
        
        # Write to Excel
        print("📝 Writing to Excel workbook...")
        excel.write_scraped_data(scraped_data)
        excel.update_sector_sheets(scraped_data)
        excel.update_dashboard(scraped_data)
        excel.log_update(scraped_data, len(scraped_data), 0)
        
        # Save workbook
        if excel.save_workbook():
            print("✅ Excel workbook updated successfully!")
            print(f"📁 File: {excel.workbook_path}")
        else:
            print("❌ Failed to save workbook")
    else:
        print("❌ No data scraped")

if __name__ == "__main__":
    main()
