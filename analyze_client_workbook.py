#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Client Workbook Analysis Script
Analyzes the client's existing Excel workbook to understand structure
"""

import openpyxl
import pandas as pd
from pathlib import Path
import json
from datetime import datetime

def analyze_workbook(workbook_path):
    """Analyze the client's Excel workbook structure"""
    
    print("Analyzing Client Workbook Structure...")
    print("=" * 50)
    
    try:
        # Load workbook
        wb = openpyxl.load_workbook(workbook_path, data_only=False)
        
        analysis = {
            "workbook_path": str(workbook_path),
            "analysis_date": datetime.now().isoformat(),
            "sheets": {},
            "summary": {}
        }
        
        print(f"Workbook: {workbook_path}")
        print(f"Total Sheets: {len(wb.sheetnames)}")
        print()
        
        # Analyze each sheet
        for sheet_name in wb.sheetnames:
            print(f"Analyzing Sheet: {sheet_name}")
            ws = wb[sheet_name]
            
            sheet_analysis = analyze_sheet(ws, sheet_name)
            analysis["sheets"][sheet_name] = sheet_analysis
            
            print(f"   Dimensions: {sheet_analysis['dimensions']}")
            print(f"   Data Range: {sheet_analysis['data_range']}")
            print(f"   Formula Count: {sheet_analysis['formula_count']}")
            print(f"   Potential Headers: {sheet_analysis['potential_headers'][:5]}...")
            print()
        
        # Generate summary
        analysis["summary"] = generate_summary(analysis)
        
        # Save analysis
        save_analysis(analysis)
        
        # Generate recommendations
        generate_recommendations(analysis)
        
        return analysis
        
    except Exception as e:
        print(f"Error analyzing workbook: {e}")
        return None

def analyze_sheet(ws, sheet_name):
    """Analyze individual sheet structure"""
    
    sheet_data = {
        "name": sheet_name,
        "dimensions": f"{ws.max_row} rows x {ws.max_column} columns",
        "data_range": f"A1:{openpyxl.utils.get_column_letter(ws.max_column)}{ws.max_row}",
        "formula_count": 0,
        "potential_headers": [],
        "data_samples": [],
        "merged_cells": [],
        "named_ranges": [],
        "charts": len(ws._charts) if hasattr(ws, '_charts') else 0,
        "conditional_formatting": len(ws.conditional_formatting) if hasattr(ws, 'conditional_formatting') else 0
    }
    
    # Analyze first few rows for headers
    for row in range(1, min(6, ws.max_row + 1)):
        row_data = []
        for col in range(1, min(ws.max_column + 1, 20)):  # Limit to first 20 columns
            cell = ws.cell(row=row, column=col)
            if cell.value:
                row_data.append(str(cell.value))
                
                # Count formulas
                if str(cell.value).startswith('='):
                    sheet_data["formula_count"] += 1
        
        if row_data:
            if row == 1:
                sheet_data["potential_headers"] = row_data
            else:
                sheet_data["data_samples"].append(f"Row {row}: {row_data[:5]}")
    
    # Check for merged cells
    if hasattr(ws, 'merged_cells'):
        sheet_data["merged_cells"] = [str(cell_range) for cell_range in ws.merged_cells.ranges]
    
    return sheet_data

def generate_summary(analysis):
    """Generate summary of the workbook analysis"""
    
    summary = {
        "total_sheets": len(analysis["sheets"]),
        "sheets_with_data": 0,
        "sheets_with_formulas": 0,
        "potential_dashboard_sheets": [],
        "potential_data_sheets": [],
        "potential_config_sheets": [],
        "buy_sell_indicators": []
    }
    
    for sheet_name, sheet_data in analysis["sheets"].items():
        # Count sheets with data
        if sheet_data["formula_count"] > 0 or len(sheet_data["data_samples"]) > 0:
            summary["sheets_with_data"] += 1
        
        # Count sheets with formulas
        if sheet_data["formula_count"] > 0:
            summary["sheets_with_formulas"] += 1
        
        # Identify potential sheet types
        headers = ' '.join(sheet_data["potential_headers"]).lower()
        
        # Look for dashboard indicators
        if any(word in headers for word in ['buy', 'sell', 'signal', 'dashboard', 'summary']):
            summary["potential_dashboard_sheets"].append(sheet_name)
        
        # Look for data sheets
        if any(word in headers for word in ['ticker', 'company', 'sales', 'eps', 'quarter', 'revenue']):
            summary["potential_data_sheets"].append(sheet_name)
        
        # Look for config sheets
        if any(word in headers for word in ['config', 'setup', 'tickers', 'symbols']):
            summary["potential_config_sheets"].append(sheet_name)
        
        # Look for BUY/SELL indicators
        if 'buy' in headers or 'sell' in headers:
            summary["buy_sell_indicators"].append({
                "sheet": sheet_name,
                "headers": sheet_data["potential_headers"]
            })
    
    return summary

def save_analysis(analysis):
    """Save analysis to JSON file"""
    
    output_file = "client_workbook_analysis.json"
    
    with open(output_file, 'w') as f:
        json.dump(analysis, f, indent=2)
    
    print(f"Analysis saved to: {output_file}")

def generate_recommendations(analysis):
    """Generate integration recommendations"""
    
    print("\nINTEGRATION RECOMMENDATIONS")
    print("=" * 50)
    
    summary = analysis["summary"]
    
    # Dashboard recommendations
    if summary["potential_dashboard_sheets"]:
        print("DASHBOARD INTEGRATION:")
        for sheet in summary["potential_dashboard_sheets"]:
            print(f"   {sheet} - Potential dashboard sheet")
            print(f"      -> Integrate BUY/SELL signals here")
    
    # Data sheet recommendations
    if summary["potential_data_sheets"]:
        print("\nDATA SHEET INTEGRATION:")
        for sheet in summary["potential_data_sheets"]:
            print(f"   {sheet} - Potential data sheet")
            print(f"      -> Populate with scraped quarterly data")
    
    # BUY/SELL section recommendations
    if summary["buy_sell_indicators"]:
        print("\nBUY/SELL SECTIONS FOUND:")
        for indicator in summary["buy_sell_indicators"]:
            print(f"   {indicator['sheet']} - Contains BUY/SELL indicators")
            print(f"      -> Headers: {indicator['headers']}")
    
    # New sheets to add
    print("\nRECOMMENDED NEW SHEETS:")
    print("   Config_Tickers - For ticker input")
    print("   Facts_Queries - For raw scraped data")
    print("   Log - For automation tracking")
    
    # Integration strategy
    print("\nINTEGRATION STRATEGY:")
    print("   1. Add Config_Tickers sheet for user input")
    print("   2. Add Facts_Queries sheet for data storage")
    print("   3. Link existing sheets to Facts_Queries data")
    print("   4. Preserve all existing formulas and formatting")
    print("   5. Add VBA automation for seamless updates")

def main():
    """Main function"""
    
    # Analyze client workbook
    client_workbook = "Excel/ClientWorkbook.xlsm"
    
    if not Path(client_workbook).exists():
        print(f"Client workbook not found: {client_workbook}")
        print("Please ensure the client workbook is copied to Excel/ClientWorkbook.xlsm")
        return
    
    analysis = analyze_workbook(client_workbook)
    
    if analysis:
        print("\nAnalysis completed successfully!")
        print("Check client_workbook_analysis.json for detailed results")
    else:
        print("\nAnalysis failed!")

if __name__ == "__main__":
    main()
