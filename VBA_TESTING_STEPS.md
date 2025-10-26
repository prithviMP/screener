# 🔧 **VBA TESTING - STEP BY STEP**

## **How to Test the VBA Automation**

### **Step 1: Open Excel Workbook**
1. Open `excel_frontend/QuarterlyDataAutomation.xlsm` in Excel
2. **Enable Macros** when prompted
3. You should see the Dashboard with company data

### **Step 2: Import VBA Modules**

1. **Open VBA Editor**:
   - Press `Alt + F11` (Windows) or `Cmd + Option + F11` (Mac)

2. **Import VBA Modules**:
   - Right-click on "QuarterlyDataAutomation" in the Project Explorer
   - Select "Import File..."
   - Navigate to `excel_frontend/vba_modules/`
   - Import these files in order:
     - `vba_modules.bas`
     - `dashboard_module.bas`

3. **Add Workbook Events**:
   - In VBA Editor, double-click on "ThisWorkbook"
   - Add this code:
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

4. **Save and Close**:
   - Save the workbook (Ctrl + S)
   - Close and reopen to test

### **Step 3: Test VBA Functions**

#### **Test 1: Dashboard Buttons**
1. **Look for buttons on the Dashboard**:
   - Refresh Data
   - Reset View
   - Unlock Edit
   - Lock Down
   - Help

2. **Test each button**:
   - Click "Refresh Data" → Should update data
   - Click "Reset View" → Should return to Dashboard
   - Click "Unlock Edit" → Should prompt for password
   - Click "Lock Down" → Should re-protect sheets
   - Click "Help" → Should show help information

#### **Test 2: Password Protection**
1. **Test Viewer Password**:
   - Try to access a sector sheet
   - Should prompt for password
   - Default password: `Viewer123`
   - Wrong password should show "Access Denied"

2. **Test Editor Password**:
   - Click "Unlock Edit"
   - Should prompt for password
   - Default password: `Editor456`
   - Wrong password should show "Access Denied"

#### **Test 3: Navigation**
1. **Click on Company Names**:
   - Should prompt for Viewer password
   - After entering correct password, should open sector sheet
   - Should show detailed quarterly data

2. **Test Auto-hide**:
   - Wait 10 minutes
   - Sheets should automatically hide
   - Should return to Dashboard

### **Step 4: Test VBA Functions Manually**

1. **Open VBA Editor** (`Alt + F11`)
2. **Go to Immediate Window** (`Ctrl + G`)
3. **Test Functions**:
   ```vba
   ' Test navigation
   OpenStock "IT", "TCS"
   
   ' Test reset
   ResetWorkbook
   
   ' Test refresh
   RefreshData
   
   ' Test help
   ShowHelp
   ```

### **Step 5: Test Complete Workflow**

1. **Run Python Script**:
   ```bash
   python3 update_excel.py
   ```

2. **Open Excel Workbook**:
   - Should load with fresh data
   - Dashboard should show updated signals
   - VBA functions should work

3. **Test Navigation**:
   - Click company names
   - Enter Viewer password
   - Should open sector sheets
   - Should show detailed data

### **Step 6: Troubleshooting**

#### **If VBA Doesn't Work:**
1. **Check Macros Enabled**:
   - File → Options → Trust Center → Trust Center Settings
   - Enable all macros

2. **Check VBA Modules**:
   - Verify modules are imported
   - Check for syntax errors
   - Ensure workbook is saved as .xlsm

3. **Check Password Settings**:
   - Default passwords are in vba_modules.bas
   - Viewer: `Viewer123`
   - Editor: `Editor456`

#### **If Navigation Fails:**
1. **Check Sector Sheets**:
   - Verify sheets exist
   - Check ticker names match exactly

2. **Check VBA Code**:
   - Look for error messages in VBA Editor
   - Check Immediate Window for errors

### **Step 7: Success Criteria**

**All of these should work:**
- [ ] Dashboard loads with data
- [ ] Buttons respond to clicks
- [ ] Password prompts work
- [ ] Navigation opens sector sheets
- [ ] Auto-hide works after 10 minutes
- [ ] VBA functions execute without errors

### **Step 8: Advanced Testing**

#### **Test Error Handling:**
1. **Wrong Passwords**:
   - Should show "Access Denied"
   - Should not crash

2. **Invalid Navigation**:
   - Should handle gracefully
   - Should show error messages

3. **Data Refresh**:
   - Should update all sheets
   - Should maintain VBA functionality

---

## **🎯 QUICK TEST COMMANDS**

```bash
# Test Python backend
python3 test_suite.py

# Update Excel with fresh data
python3 update_excel.py

# Open Excel for VBA testing
open excel_frontend/QuarterlyDataAutomation.xlsm
```

---

## **📞 IF YOU NEED HELP**

1. **Check Logs**: Look in `logs/` directory
2. **Run Tests**: Use `python3 test_suite.py`
3. **Check VBA Editor**: Look for error messages
4. **Review Documentation**: Check `RUNBOOK.md`

**🎉 Once all tests pass, your VBA automation is working perfectly!**
