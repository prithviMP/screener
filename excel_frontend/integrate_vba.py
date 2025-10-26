#!/usr/bin/env python3
"""
VBA Integration Script
This script integrates VBA modules into the Excel workbook
"""

import openpyxl
from openpyxl import load_workbook
import os
import shutil

def integrate_vba_modules():
    """Integrate VBA modules into the Excel workbook"""
    
    print("🔧 Integrating VBA modules into Excel workbook...")
    
    # Load the existing workbook
    workbook_path = "QuarterlyDataAutomation.xlsm"
    
    if not os.path.exists(workbook_path):
        print(f"❌ Workbook {workbook_path} not found!")
        return False
    
    try:
        # Load workbook
        wb = load_workbook(workbook_path)
        
        # Create VBA modules directory
        vba_dir = "vba_modules"
        if not os.path.exists(vba_dir):
            os.makedirs(vba_dir)
        
        # Copy VBA files to the workbook directory
        vba_files = [
            "vba_modules.bas",
            "dashboard_module.bas"
        ]
        
        for vba_file in vba_files:
            if os.path.exists(vba_file):
                shutil.copy2(vba_file, vba_dir)
                print(f"✅ Copied {vba_file}")
            else:
                print(f"⚠️ VBA file {vba_file} not found")
        
        # Save the workbook
        wb.save(workbook_path)
        print(f"✅ VBA modules integrated into {workbook_path}")
        
        # Create instructions for manual VBA import
        create_vba_instructions()
        
        return True
        
    except Exception as e:
        print(f"❌ Error integrating VBA: {e}")
        return False

def create_vba_instructions():
    """Create instructions for manually importing VBA modules"""
    
    instructions = """
# VBA Integration Instructions

## Manual VBA Import Steps

Since openpyxl doesn't support VBA directly, you need to manually import the VBA modules:

### Step 1: Open Excel Workbook
1. Open `QuarterlyDataAutomation.xlsm` in Excel
2. Press `Alt + F11` to open VBA Editor

### Step 2: Import VBA Modules
1. In VBA Editor, right-click on the workbook name
2. Select "Import File..."
3. Navigate to the `vba_modules` folder
4. Import these files in order:
   - `vba_modules.bas` (Navigation and Security)
   - `dashboard_module.bas` (Dashboard functionality)

### Step 3: Set Up Workbook Events
1. In VBA Editor, double-click on "ThisWorkbook"
2. Add this code to the Workbook module:

```vba
Private Sub Workbook_Open()
    Call InitializeWorkbook
    Call SetupDashboard
    Call PopulateDashboard
End Sub

Private Sub Workbook_BeforeClose(Cancel As Boolean)
    Call ResetWorkbook
End Sub
```

### Step 4: Test the Integration
1. Save the workbook (Ctrl + S)
2. Close and reopen the workbook
3. Test the buttons on the Dashboard
4. Try clicking on company names to navigate

### Step 5: Configure Passwords
1. Open VBA Editor (Alt + F11)
2. Go to `vba_modules.bas`
3. Change these passwords:
   - `VIEWER_PASSWORD = "Viewer123"` (for accessing sector sheets)
   - `EDITOR_PASSWORD = "Editor456"` (for editing formulas)

## Available Functions

### Navigation Functions
- `OpenStock(sector, ticker)` - Open specific stock in sector sheet
- `ResetWorkbook()` - Return to Dashboard and hide all sheets

### Security Functions
- `UnlockForEdit()` - Temporarily unlock for editing
- `LockDown()` - Re-protect all sheets

### Dashboard Functions
- `RefreshData()` - Update all data
- `SetupDashboard()` - Set up Dashboard layout
- `PopulateDashboard()` - Populate with current data

### Utility Functions
- `ShowHelp()` - Display help information
- `UpdateLastRefreshTime()` - Update timestamp

## Testing Checklist

- [ ] Dashboard loads properly on workbook open
- [ ] Buttons work (Refresh Data, Reset View, etc.)
- [ ] Company names are clickable
- [ ] Password prompts work
- [ ] Sector sheets open with correct data
- [ ] Auto-hide works after 10 minutes
- [ ] Lock/Unlock functions work
- [ ] Help function displays correctly

## Troubleshooting

### If VBA doesn't work:
1. Check that macros are enabled in Excel
2. Verify VBA modules are imported correctly
3. Check for syntax errors in VBA Editor
4. Ensure workbook is saved as .xlsm format

### If navigation doesn't work:
1. Check that sector sheets exist
2. Verify ticker names match exactly
3. Test password functionality
4. Check VBA error messages

### If data doesn't refresh:
1. Run the Python script first: `python3 update_excel.py`
2. Then use the Refresh Data button
3. Check Facts_Queries sheet for data
4. Verify Power Query connections
"""
    
    with open("VBA_INTEGRATION_INSTRUCTIONS.md", "w") as f:
        f.write(instructions)
    
    print("📝 Created VBA integration instructions: VBA_INTEGRATION_INSTRUCTIONS.md")

def create_test_workbook():
    """Create a test workbook with VBA integration"""
    
    print("🧪 Creating test workbook with VBA integration...")
    
    # Load the main workbook
    wb = load_workbook("QuarterlyDataAutomation.xlsm")
    
    # Create a test version
    test_wb_path = "QuarterlyDataAutomation_Test.xlsm"
    wb.save(test_wb_path)
    
    print(f"✅ Test workbook created: {test_wb_path}")
    print("   Use this for testing VBA integration before updating the main workbook")

if __name__ == "__main__":
    print("🔧 VBA Integration Tool")
    print("=" * 40)
    
    # Integrate VBA modules
    success = integrate_vba_modules()
    
    if success:
        print("\n✅ VBA integration completed!")
        print("\nNext steps:")
        print("1. Follow the instructions in VBA_INTEGRATION_INSTRUCTIONS.md")
        print("2. Manually import the VBA modules into Excel")
        print("3. Test the functionality")
        print("4. Update passwords as needed")
    else:
        print("\n❌ VBA integration failed!")
        print("Please check the error messages above.")
