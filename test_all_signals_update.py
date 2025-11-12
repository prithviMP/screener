#!/usr/bin/env python3
"""Test ALL SIGNALS sheet update"""

import sys
sys.path.append('.')

import xlwings as xw
from trigger_scraping import _update_all_signals_sheet

def test_all_signals_update():
    """Test updating ALL SIGNALS sheet"""
    try:
        print("Opening Excel workbook...")
        wb = xw.Book('excel_frontend/MYBINIYOGEXCEL.xlsm')
        
        print("Updating ALL SIGNALS sheet...")
        _update_all_signals_sheet(wb)
        
        print("Successfully updated ALL SIGNALS sheet!")
        
        # Check the sheet contents
        if 'ALL SIGNALS' in wb.sheet_names:
            ws = wb.sheets['ALL SIGNALS']
            print("\nALL SIGNALS sheet contents:")
            for row in range(1, 30):
                cell_a = ws.range('A{}'.format(row)).value
                cell_b = ws.range('B{}'.format(row)).value
                if cell_a or cell_b:
                    print("Row {}: A='{}', B='{}'".format(row, cell_a or '', cell_b or ''))
        
    except Exception as e:
        print("Error: {}".format(e))
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_all_signals_update()
