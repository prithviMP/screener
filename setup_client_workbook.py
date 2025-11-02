#!/usr/bin/env python3
"""
Setup Client Workbook
Adds necessary sheets and structure to the client's existing workbook
"""

import openpyxl
from pathlib import Path
import logging
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_client_workbook(workbook_path):
    """Add necessary sheets to client workbook"""
    
    try:
        # Load the client workbook
        wb = openpyxl.load_workbook(workbook_path, keep_vba=True)
        logger.info(f"Loaded client workbook: {workbook_path}")
        
        # Add Config_Tickers sheet if it doesn't exist
        if 'Config_Tickers' not in wb.sheetnames:
            logger.info("Adding Config_Tickers sheet")
            ws_config = wb.create_sheet('Config_Tickers')
            
            # Headers
            headers = ['Row', 'Ticker', 'Sector', 'Status', 'Last Updated']
            for i, header in enumerate(headers, 1):
                ws_config.cell(row=1, column=i, value=header)
                ws_config.cell(row=1, column=i).font = openpyxl.styles.Font(bold=True)
            
            # Sample data
            ws_config.cell(row=2, column=1, value=1)
            ws_config.cell(row=2, column=2, value="SWIGGY")
            ws_config.cell(row=2, column=3, value="FMCG")
            ws_config.cell(row=2, column=4, value="Ready")
            ws_config.cell(row=2, column=5, value=datetime.now().strftime("%Y-%m-%d"))
            
            # Auto-fit columns
            for column in ws_config.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = (max_length + 2)
                ws_config.column_dimensions[column_letter].width = adjusted_width
        
        # Add Facts_Queries sheet if it doesn't exist
        if 'Facts_Queries' not in wb.sheetnames:
            logger.info("Adding Facts_Queries sheet")
            ws_facts = wb.create_sheet('Facts_Queries')
            
            # Headers
            headers = ['Ticker', 'Company', 'Sector', 'Quarter', 'Sales', 'EPS', 'Net_Profit', 'Timestamp']
            for i, header in enumerate(headers, 1):
                ws_facts.cell(row=1, column=i, value=header)
                ws_facts.cell(row=1, column=i).font = openpyxl.styles.Font(bold=True)
            
            # Auto-fit columns
            for column in ws_facts.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = (max_length + 2)
                ws_facts.column_dimensions[column_letter].width = adjusted_width
        
        # Add Log sheet if it doesn't exist
        if 'Log' not in wb.sheetnames:
            logger.info("Adding Log sheet")
            ws_log = wb.create_sheet('Log')
            
            # Headers
            headers = ['Timestamp', 'Level', 'Message']
            for i, header in enumerate(headers, 1):
                ws_log.cell(row=1, column=i, value=header)
                ws_log.cell(row=1, column=i).font = openpyxl.styles.Font(bold=True)
            
            # Sample log entry
            ws_log.cell(row=2, column=1, value=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            ws_log.cell(row=2, column=2, value="INFO")
            ws_log.cell(row=2, column=3, value="Client workbook setup completed")
            
            # Auto-fit columns
            for column in ws_log.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = (max_length + 2)
                ws_log.column_dimensions[column_letter].width = adjusted_width
        
        # Save the workbook
        wb.save(workbook_path)
        logger.info(f"Client workbook setup completed: {workbook_path}")
        
        return True
        
    except Exception as e:
        logger.error(f"Error setting up client workbook: {e}")
        return False

def analyze_existing_sheets(workbook_path):
    """Analyze existing sheets in client workbook"""
    
    try:
        wb = openpyxl.load_workbook(workbook_path, data_only=True)
        
        print("\n" + "="*50)
        print("CLIENT WORKBOOK ANALYSIS")
        print("="*50)
        
        print(f"Workbook: {workbook_path}")
        print(f"Total Sheets: {len(wb.sheetnames)}")
        print()
        
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            print(f"Sheet: {sheet_name}")
            print(f"  Dimensions: {ws.max_row} rows x {ws.max_column} columns")
            
            # Check for potential headers
            if ws.max_row > 0:
                headers = []
                for col in range(1, min(ws.max_column + 1, 13)):  # Check first 12 columns
                    cell_value = ws.cell(row=1, column=col).value
                    if cell_value:
                        headers.append(str(cell_value))
                
                if headers:
                    print(f"  Headers: {', '.join(headers[:5])}{'...' if len(headers) > 5 else ''}")
            
            print()
        
        return True
        
    except Exception as e:
        logger.error(f"Error analyzing workbook: {e}")
        return False

def main():
    """Main setup function"""
    
    client_workbook = Path("excel_frontend/MYBINIYOGEXCEL.xlsm")
    
    if not client_workbook.exists():
        print(f"Client workbook not found: {client_workbook}")
        print("Please ensure the client workbook is placed in excel_frontend/MYBINIYOGEXCEL.xlsm")
        return
    
    print("Analyzing existing client workbook...")
    analyze_existing_sheets(client_workbook)
    
    print("Setting up client workbook...")
    success = setup_client_workbook(client_workbook)
    
    if success:
        print("Client workbook setup completed successfully!")
        print()
        print("Next steps:")
        print("1. Open the Excel workbook")
        print("2. Import the VBA module (client_integration_vba.bas)")
        print("3. Run InitializeClientIntegration macro")
        print("4. Add tickers in Config_Tickers sheet to test")
    else:
        print("Client workbook setup failed!")

if __name__ == "__main__":
    main()
