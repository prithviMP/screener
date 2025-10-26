#!/usr/bin/env python3
"""
Update Excel - Simple launcher for Excel automation
Just run this script to update your Excel workbook with fresh data
"""

import os
import sys

def main():
    """Main launcher function"""
    print("🎯 Quarterly Data Automation - Update Excel")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists("auto_update_excel.py"):
        print("❌ Please run this script from the project root directory")
        print("   Current directory:", os.getcwd())
        return
    
    # Check if Excel workbook exists
    if not os.path.exists("excel_frontend/QuarterlyDataAutomation.xlsm"):
        print("❌ Excel workbook not found!")
        print("   Creating Excel workbook first...")
        
        # Create Excel workbook
        os.system("python3 excel_frontend/create_workbook.py")
        
        if not os.path.exists("excel_frontend/QuarterlyDataAutomation.xlsm"):
            print("❌ Failed to create Excel workbook")
            return
    
    print("✅ Excel workbook found")
    print("🚀 Starting automated update...")
    print("=" * 50)
    
    # Run the enhanced auto update
    os.system("python3 enhanced_auto_update.py")
    
    print("\n" + "=" * 50)
    print("🎉 Update complete!")
    print("📁 Open excel_frontend/QuarterlyDataAutomation.xlsm to view results")

if __name__ == "__main__":
    main()
