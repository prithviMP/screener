# 🚀 **AUTO-SCRAPE IMPLEMENTATION GUIDE**

## **📋 Overview**

This system automatically fetches data from Screener.in whenever you add a new stock in the Excel frontend's `Config_Tickers` sheet.

**How it works:**
1. You add a new ticker in Excel's Config_Tickers sheet
2. VBA detects the change
3. VBA writes a trigger file to disk
4. Python listener (background process) detects the trigger file
5. Python scraper fetches data from Screener.in
6. Excel workbook is updated with new data

---

## **🔧 Implementation Steps**

### **Step 1: Import VBA Module**

1. **Open Excel Workbook**:
   ```bash
   open excel_frontend/QuarterlyDataAutomation.xlsm
   ```

2. **Open VBA Editor**:
   - Press `Alt + F11` (Windows) or `Cmd + Option + F11` (Mac)

3. **Import VBA Module**:
   - Right-click on "QuarterlyDataAutomation" in Project Explorer
   - Select "Import File..."
   - Navigate to `excel_frontend/`
   - Import `auto_scrape_vba.bas`

4. **Save the Workbook**:
   - Press `Ctrl + S` to save

### **Step 2: Start Python Listener**

Open a terminal and run the listener in the background:

```bash
cd /Users/prithvirajpillai/Documents/work/scrapper-screener
python3 excel_frontend/listen_excel.py
```

**Keep this terminal running!** It will watch for changes and trigger scraping.

### **Step 3: Test the System**

1. **Open Excel Workbook**:
   ```bash
   open excel_frontend/QuarterlyDataAutomation.xlsm
   ```

2. **Go to Config_Tickers Sheet**:
   - Find the Config_Tickers sheet
   - Look at the current tickers

3. **Add a New Ticker**:
   - In column B (Ticker column)
   - Add a new row with a ticker (e.g., "RELIANCE")
   - Press Enter

4. **Watch the Magic**:
   - VBA detects the change
   - Shows a popup: "New ticker detected: RELIANCE. Would you like to fetch data?"
   - Click "Yes"
   - Data is fetched from Screener.in
   - Excel workbook is updated
   - Dashboard shows the new data

---

## **📊 How It Works - Technical Details**

### **Architecture**

```
Excel Config_Tickers Sheet
         ↓ (User adds new ticker)
VBA Worksheet_Change Event
         ↓ (Detects change)
VBA Write Trigger File (.trigger.json)
         ↓ (File written to disk)
Python Listener (Background Process)
         ↓ (Detects trigger file)
Python Scraper (trigger_scraping.py)
         ↓ (Fetches data from Screener.in)
Excel Workbook Updated
         ↓ (Data populated)
Dashboard Refreshed
```

### **Component Details**

#### **1. VBA Module (auto_scrape_vba.bas)**
- **Worksheet_Change Event**: Fires when any cell changes
- **Detects New Tickers**: Compares current tickers with last known
- **Shows Prompt**: Asks user if they want to fetch data
- **Writes Trigger File**: Creates .trigger.json file with ticker info
- **Logs Activity**: Records all actions in Log sheet

#### **2. Python Listener (listen_excel.py)**
- **Background Process**: Runs continuously
- **Checks Trigger File**: Every 5 seconds
- **Triggers Scraper**: Calls trigger_scraping.py when triggered
- **Monitors Status**: Tracks processing state

#### **3. Python Scraper (trigger_scraping.py)**
- **Fetches Data**: Calls Screener.in API
- **Updates Excel**: Writes to Facts_Queries sheet
- **Updates Dashboard**: Refreshes signals
- **Logs Activity**: Records success/failure

---

## **🎯 User Workflow**

### **Adding a New Stock**

1. **Open Excel**:
   ```
   open excel_frontend/QuarterlyDataAutomation.xlsm
   ```

2. **Navigate to Config_Tickers Sheet**:
   - Click on the "Config_Tickers" sheet tab

3. **Add New Ticker Row**:
   - Scroll to the bottom of the list
   - In column B (Ticker), type the ticker symbol (e.g., "ADANIENT")
   - Fill in other columns (Sector, Company Name, etc.)
   - Press Enter

4. **Confirm Scraping**:
   - Popup appears: "New ticker detected: ADANIENT. Would you like to fetch data?"
   - Click "Yes"

5. **Wait for Data**:
   - Status bar shows: "Fetching data for ADANIENT..."
   - Scraping happens in the background
   - Excel updates automatically

6. **View Results**:
   - Check Dashboard for new signals
   - Check sector sheet for detailed data
   - Check Facts_Queries for raw data

---

## **🔍 Monitoring & Debugging**

### **Check if Listener is Running**

```bash
# Check if listener is running
ps aux | grep listen_excel

# View listener logs
tail -f logs/excel_listener.log

# View scraping logs
tail -f logs/trigger_scraping.log
```

### **Check Trigger File**

```bash
# View trigger file
cat excel_frontend/.trigger.json

# Monitor trigger file changes
watch -n 1 cat excel_frontend/.trigger.json
```

### **Check VBA Logs**

1. Open Excel
2. Go to Log sheet
3. Look for recent "INFO" entries showing trigger activity

### **Troubleshooting**

#### **Trigger Not Detected**
- Check if listener is running: `ps aux | grep listen_excel`
- Check trigger file exists: `ls excel_frontend/.trigger.json`
- Check VBA is active: Open VBA Editor, check for errors

#### **Scraping Fails**
- Check internet connection
- Verify ticker symbol is correct
- Check Screener.in accessibility
- Review logs: `tail -f logs/trigger_scraping.log`

#### **Excel Not Updating**
- Check if Python has write access to Excel file
- Ensure Excel file is not open in read-only mode
- Verify workbook is saved as .xlsm

---

## **⚙️ Configuration**

### **Adjust Check Interval**

Edit `listen_excel.py`:
```python
listener.run(check_interval=5)  # Change from 5 to desired seconds
```

### **Change Trigger File Path**

Edit `auto_scrape_vba.bas`:
```vba
Private Const TRIGGER_FILE_PATH As String = "your/path/to/.trigger.json"
```

### **Disable Auto-Prompt**

Edit `auto_scrape_vba.bas`, in `HandleNewTicker`:
```vba
' Comment out this line to disable prompt
' response = MsgBox(...)

' Automatically trigger instead
Call TriggerAutoScrape
```

---

## **🎉 Success Criteria**

### **Everything Working When:**
- [ ] Listener is running (check with `ps aux | grep listen_excel`)
- [ ] VBA module is imported (check in VBA Editor)
- [ ] Adding new ticker shows popup
- [ ] Clicking "Yes" triggers scraping
- [ ] Data appears in Excel automatically
- [ ] Logs show successful scraping
- [ ] Dashboard updates with new signals

---

## **📝 Advanced Usage**

### **Multiple Tickers at Once**

You can add multiple tickers in one go:
1. Add several rows with different tickers
2. VBA will detect all new tickers
3. All will be scraped together
4. Excel updates with all data at once

### **Batch Scraping**

To scrape multiple existing tickers:
1. Go to Config_Tickers sheet
2. Add/change a ticker (to trigger the event)
3. Or manually call `TriggerAutoScrape()` from VBA

### **Monitoring Status**

Check these locations for status:
- **Excel Status Bar**: Bottom of Excel window
- **Log Sheet**: Excel workbook → Log sheet
- **Listener Logs**: `logs/excel_listener.log`
- **Scraping Logs**: `logs/trigger_scraping.log`

---

## **🚨 Known Limitations**

1. **Mac Excel**: Some VBA features may work differently on Mac
2. **Network Dependency**: Requires internet connection
3. **Screener.in Rate Limits**: Too many requests may get blocked
4. **Excel File Lock**: Excel file must be writable
5. **Listener Process**: Must stay running in background

---

## **🔐 Security Notes**

- VBA code is stored in the Excel workbook
- No external credentials required
- Trigger file is local (not transmitted)
- Python scripts run locally
- Excel workbook is not shared externally

---

## **🎯 Summary**

**To Use Auto-Scraping:**

1. **Start Listener**: `python3 excel_frontend/listen_excel.py`
2. **Open Excel**: `open excel_frontend/QuarterlyDataAutomation.xlsm`
3. **Import VBA**: Import `auto_scrape_vba.bas` module
4. **Add Ticker**: Add ticker in Config_Tickers sheet
5. **Confirm**: Click "Yes" when prompted
6. **Done**: Data automatically fetched and updated!

**It's as simple as adding a ticker and clicking "Yes"!** 🎉
