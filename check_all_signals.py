#!/usr/bin/env python3
"""Check ALL SIGNALS sheet structure"""

import openpyxl

def main():
    # Check ALL SIGNALS sheet structure
    wb = openpyxl.load_workbook('excel_frontend/MYBINIYOGEXCEL.xlsm', keep_vba=True)

    # Check ALL SIGNALS sheet
    ws = wb['ALL SIGNALS']
    print('ALL SIGNALS sheet structure:')
    print('First 15 rows in column A:')
    for row in range(1, 16):
        cell_value = ws['A{}'.format(row)].value
        cell_b_value = ws['B{}'.format(row)].value if ws['B{}'.format(row)].value else ''
        print('  Row {}: A="{}", B="{}"'.format(row, cell_value or '', cell_b_value or ''))

    # Check if there are formulas in column B
    print('\nChecking for formulas in column B:')
    for row in range(1, 20):
        cell = ws['B{}'.format(row)]
        if hasattr(cell, 'value') and cell.value:
            if str(cell.value).startswith('='):
                print('  Row {}: Formula = {}'.format(row, cell.value))

    wb.close()

if __name__ == "__main__":
    main()
