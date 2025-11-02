#!/usr/bin/env python3
"""
Create Excel workbook structure for Quarterly Data Automation
This script creates the basic Excel file with all required sheets
"""

import pandas as pd
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.worksheet.protection import SheetProtection
import os
from datetime import datetime

def create_workbook():
    """Create the main Excel workbook with all required sheets"""
    
    # Create workbook
    wb = Workbook()
    
    # Remove default sheet
    wb.remove(wb.active)
    
    # Create sheets
    sheets_config = [
        ('Dashboard', 'Main dashboard visible to all users'),
        ('Defence', 'Defence sector stocks'),
        ('Banking', 'Banking sector stocks'),
        ('FMCG', 'FMCG sector stocks'),
        ('IT', 'IT sector stocks'),
        ('Pharma', 'Pharmaceutical sector stocks'),
        ('Auto', 'Automobile sector stocks'),
        ('Energy', 'Energy sector stocks'),
        ('Config_Tickers', 'Configuration for stock tickers'),
        ('Config_Metrics', 'Configuration for additional metrics'),
        ('Logic', 'Signal logic and formulas (hidden)'),
        ('Facts_Queries', 'Data storage from Python scraper'),
        ('Log', 'System logging and status')
    ]
    
    for sheet_name, description in sheets_config:
        ws = wb.create_sheet(sheet_name)
        setup_sheet(ws, sheet_name, description)
    
    # Set up Dashboard as the active sheet
    wb.active = wb['Dashboard']
    
    # Save workbook
    # Note: openpyxl creates .xlsx files, not .xlsm files
    # To create .xlsm files with VBA support, use xlwings instead
    output_file = 'QuarterlyDataAutomation.xlsx'
    wb.save(output_file)
    print(f"Excel workbook created: {output_file}")
    
    return output_file

def setup_sheet(ws, sheet_name, description):
    """Set up individual sheet with appropriate structure"""
    
    if sheet_name == 'Dashboard':
        setup_dashboard(ws)
    elif sheet_name in ['Defence', 'Banking', 'FMCG', 'IT', 'Pharma', 'Auto', 'Energy']:
        setup_sector_sheet(ws, sheet_name)
    elif sheet_name == 'Config_Tickers':
        setup_config_tickers(ws)
    elif sheet_name == 'Config_Metrics':
        setup_config_metrics(ws)
    elif sheet_name == 'Logic':
        setup_logic_sheet(ws)
    elif sheet_name == 'Facts_Queries':
        setup_facts_queries(ws)
    elif sheet_name == 'Log':
        setup_log_sheet(ws)

def setup_dashboard(ws):
    """Set up the main dashboard sheet"""
    
    # Title
    ws['A1'] = 'Quarterly Data Automation Dashboard'
    ws['A1'].font = Font(size=16, bold=True)
    ws['A1'].fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
    ws['A1'].font = Font(size=16, bold=True, color='FFFFFF')
    
    # Last updated
    ws['A2'] = f'Last Updated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'
    ws['A2'].font = Font(size=10, italic=True)
    
    # BUY signals section
    ws['A4'] = 'BUY SIGNALS'
    ws['A4'].font = Font(size=14, bold=True)
    ws['A4'].fill = PatternFill(start_color='00FF00', end_color='00FF00', fill_type='solid')
    
    # BUY table headers
    buy_headers = ['Stock', 'Sector', 'Latest Quarter', 'Sales Growth %', 'EPS Growth %', 'Reason']
    for col, header in enumerate(buy_headers, 1):
        cell = ws.cell(row=5, column=col, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color='E6FFE6', end_color='E6FFE6', fill_type='solid')
    
    # SELL signals section
    ws['A15'] = 'SELL SIGNALS'
    ws['A15'].font = Font(size=14, bold=True)
    ws['A15'].fill = PatternFill(start_color='FF0000', end_color='FF0000', fill_type='solid')
    ws['A15'].font = Font(size=14, bold=True, color='FFFFFF')
    
    # SELL table headers
    for col, header in enumerate(buy_headers, 1):
        cell = ws.cell(row=16, column=col, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color='FFE6E6', end_color='FFE6E6', fill_type='solid')
    
    # OTHER signals section
    ws['A26'] = 'OTHER SIGNALS'
    ws['A26'].font = Font(size=14, bold=True)
    ws['A26'].fill = PatternFill(start_color='FFA500', end_color='FFA500', fill_type='solid')
    ws['A26'].font = Font(size=14, bold=True, color='FFFFFF')
    
    # OTHER table headers
    for col, header in enumerate(buy_headers, 1):
        cell = ws.cell(row=27, column=col, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color='FFF0E6', end_color='FFF0E6', fill_type='solid')
    
    # Refresh button placeholder
    ws['A40'] = 'Refresh Data'
    ws['A40'].font = Font(bold=True)
    ws['A40'].fill = PatternFill(start_color='4CAF50', end_color='4CAF50', fill_type='solid')
    ws['A40'].font = Font(bold=True, color='FFFFFF')
    
    # Auto-fit columns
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

def setup_sector_sheet(ws, sector_name):
    """Set up a sector sheet with quarterly data structure"""
    
    # Title
    ws['A1'] = f'{sector_name} Sector - Quarterly Data'
    ws['A1'].font = Font(size=14, bold=True)
    ws['A1'].fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
    ws['A1'].font = Font(size=14, bold=True, color='FFFFFF')
    
    # Sample data structure
    ws['A3'] = 'Stock'
    ws['A3'].font = Font(bold=True)
    
    # Quarter headers (sample)
    quarters = ['Sep 2022', 'Dec 2022', 'Mar 2023', 'Jun 2023', 'Sep 2023', 'Dec 2023', 'Mar 2024', 'Jun 2024', 'Sep 2024', 'Dec 2024']
    for col, quarter in enumerate(quarters, 2):
        cell = ws.cell(row=3, column=col, value=quarter)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color='D9E2F3', end_color='D9E2F3', fill_type='solid')
    
    # Sample stock data structure
    sample_stocks = [
        'Sample Stock 1',
        'Sample Stock 2',
        'Sample Stock 3'
    ]
    
    for row, stock in enumerate(sample_stocks, 4):
        ws.cell(row=row, column=1, value=stock)
        ws.cell(row=row, column=1).font = Font(bold=True)
        
        # Add sample data for each quarter
        for col in range(2, 12):
            ws.cell(row=row, column=col, value=f'=RAND()*1000')  # Sample formula
    
    # Add metric rows
    metrics = ['Sales', 'YoY Sales %', 'QoQ Sales %', 'EPS', 'YoY EPS %', 'QoQ EPS %', 'Signal']
    for row, metric in enumerate(metrics, 7):
        ws.cell(row=row, column=1, value=metric)
        ws.cell(row=row, column=1).font = Font(bold=True, italic=True)
    
    # Auto-fit columns
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 20)
        ws.column_dimensions[column_letter].width = adjusted_width

def setup_config_tickers(ws):
    """Set up the Config_Tickers sheet"""
    
    # Headers
    headers = ['Sector', 'Ticker', 'Company Name', 'Screener URL', 'Exchange Code', 'Active']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
        cell.font = Font(bold=True, color='FFFFFF')
    
    # Sample data
    sample_data = [
        ['Banking', 'HDFCBANK', 'HDFC Bank Ltd', 'HDFCBANK', 'NSE', 'Yes'],
        ['IT', 'TCS', 'Tata Consultancy Services', 'TCS', 'NSE', 'Yes'],
        ['Oil & Gas', 'RELIANCE', 'Reliance Industries', 'RELIANCE', 'NSE', 'Yes'],
        ['FMCG', 'HINDUNILVR', 'Hindustan Unilever', 'HINDUNILVR', 'NSE', 'Yes'],
        ['Banking', 'ICICIBANK', 'ICICI Bank Ltd', 'ICICIBANK', 'NSE', 'Yes']
    ]
    
    for row, data in enumerate(sample_data, 2):
        for col, value in enumerate(data, 1):
            ws.cell(row=row, column=col, value=value)
    
    # Auto-fit columns
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 30)
        ws.column_dimensions[column_letter].width = adjusted_width

def setup_config_metrics(ws):
    """Set up the Config_Metrics sheet"""
    
    # Headers
    headers = ['Metric Name', 'Screener Field', 'Target Row Label', 'Include', 'Priority']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
        cell.font = Font(bold=True, color='FFFFFF')
    
    # Sample metrics
    sample_metrics = [
        ['Sales', 'Sales +', 'Sales', 'Yes', 'High'],
        ['EPS', 'EPS in Rs', 'EPS', 'Yes', 'High'],
        ['Net Profit', 'Net Profit +', 'Net Profit', 'Yes', 'High'],
        ['Operating Profit', 'Operating Profit', 'OP', 'Yes', 'Medium'],
        ['OPM %', 'OPM %', 'OPM %', 'Yes', 'Medium'],
        ['ROE', 'ROE %', 'ROE %', 'No', 'Low']
    ]
    
    for row, data in enumerate(sample_metrics, 2):
        for col, value in enumerate(data, 1):
            ws.cell(row=row, column=col, value=value)
    
    # Auto-fit columns
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 25)
        ws.column_dimensions[column_letter].width = adjusted_width

def setup_logic_sheet(ws):
    """Set up the Logic sheet with signal formulas"""
    
    # Title
    ws['A1'] = 'Signal Logic and Formulas'
    ws['A1'].font = Font(size=14, bold=True)
    ws['A1'].fill = PatternFill(start_color='8B4513', end_color='8B4513', fill_type='solid')
    ws['A1'].font = Font(size=14, bold=True, color='FFFFFF')
    
    # Signal logic explanation
    ws['A3'] = 'Master Signal Function:'
    ws['A3'].font = Font(bold=True)
    
    ws['A4'] = 'MySignal(last2Sales, last2EPS)'
    ws['A4'].font = Font(name='Courier New', size=10)
    
    ws['A6'] = 'Logic:'
    ws['A6'].font = Font(bold=True)
    
    logic_rules = [
        '1. If Sales Growth > 10% AND EPS Growth > 5% → BUY',
        '2. If Sales Growth < -5% OR EPS Growth < -5% → SELL',
        '3. Otherwise → OTHER',
        '',
        'YoY Sales % = (Current - Previous Year) / Previous Year * 100',
        'QoQ Sales % = (Current - Previous Quarter) / Previous Quarter * 100',
        'YoY EPS % = (Current - Previous Year) / Previous Year * 100',
        'QoQ EPS % = (Current - Previous Quarter) / Previous Quarter * 100'
    ]
    
    for row, rule in enumerate(logic_rules, 7):
        ws.cell(row=row, column=1, value=rule)
        if rule.startswith(('1.', '2.', '3.')):
            ws.cell(row=row, column=1).font = Font(bold=True)

def setup_facts_queries(ws):
    """Set up the Facts_Queries sheet for data storage"""
    
    # Title
    ws['A1'] = 'Facts and Queries - Data Storage'
    ws['A1'].font = Font(size=14, bold=True)
    ws['A1'].fill = PatternFill(start_color='2F4F4F', end_color='2F4F4F', fill_type='solid')
    ws['A1'].font = Font(size=14, bold=True, color='FFFFFF')
    
    # Headers for normalized data
    headers = ['Ticker', 'Sector', 'Quarter', 'Sales', 'EPS', 'Net Profit', 'Source Time']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=3, column=col, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color='708090', end_color='708090', fill_type='solid')
        cell.font = Font(bold=True, color='FFFFFF')
    
    # Sample data
    ws['A4'] = 'This sheet will be populated by Power Query from Python CSV output'
    ws['A4'].font = Font(italic=True)

def setup_log_sheet(ws):
    """Set up the Log sheet for system monitoring"""
    
    # Title
    ws['A1'] = 'System Log and Status'
    ws['A1'].font = Font(size=14, bold=True)
    ws['A1'].fill = PatternFill(start_color='800080', end_color='800080', fill_type='solid')
    ws['A1'].font = Font(size=14, bold=True, color='FFFFFF')
    
    # Headers
    headers = ['Timestamp', 'Status', 'Action', 'Details', 'Error Count']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=3, column=col, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color='9370DB', end_color='9370DB', fill_type='solid')
        cell.font = Font(bold=True, color='FFFFFF')
    
    # Sample log entry
    ws['A4'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    ws['B4'] = 'INFO'
    ws['C4'] = 'Workbook Created'
    ws['D4'] = 'Initial workbook structure created successfully'
    ws['E4'] = '0'

def main():
    """Main function to create the workbook"""
    print("Creating Excel workbook structure...")
    
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    # Create the workbook
    output_file = create_workbook()
    
    print(f"Excel workbook created successfully: {output_file}")
    print("\nWorkbook structure:")
    print("- Dashboard: Main interface visible to all users")
    print("- Sector sheets: Individual sector data (Defence, Banking, FMCG, etc.)")
    print("- Config_Tickers: Stock configuration")
    print("- Config_Metrics: Additional metrics configuration")
    print("- Logic: Signal formulas and logic")
    print("- Facts_Queries: Data storage from Python scraper")
    print("- Log: System logging and monitoring")
    
    print("\nNext steps:")
    print("1. Run the Python scraper to populate data")
    print("2. Set up Power Query connections")
    print("3. Implement VBA macros for security and navigation")
    print("4. Configure automated refresh")

if __name__ == "__main__":
    main()
