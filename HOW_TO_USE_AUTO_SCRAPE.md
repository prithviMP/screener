# 🎯 **QUICK START: Auto-Scraping from Excel**

## **What We Built**

A system where adding a new stock in Excel's Config_Tickers sheet automatically fetches data from Screener.in and updates your Excel workbook!

---

## **🚀 How to Use (3 Simple Steps)**

### **Step 1: Start the Listener**

Open a terminal and run:
```bash
cd /Users/prithvirajpillai/Documents/work/scrapper-screener
python3 excel_frontend/listen_excel.py
```

**Keep this terminal running!** It watches for changes.

### **Step 2: Import VBA Module**

1. Open `excel_frontend/QuarterlyDataAutomation.xlsm` in Excel
2. Press `Alt + F11` to open VBA Editor
3. Right-click on "QuarterlyDataAutomation" → "Import File..."
4. Import `excel_frontend/auto_scrape_vba.bas`
5. Save the workbook (`Ctrl + S`)

### **Step 3: Add a New Stock**

1. Go to **Config_Tickers** sheet in Excel
2. In column B (Ticker), add a new ticker (e.g., "ADANIENT")
3. Press **Enter**
4. Popup appears: **"New ticker detected. Would you like to fetch data?"**
5. Click **"Yes"**
6. **Done!** Data is automatically fetched and Excel updates

---

## **📊 What Happens**

```
You add "ADANIENT" in Excel
            ↓
VBA detects the change
            ↓
VBA shows popup: "Fetch data?"
            ↓
You click "Yes"
            ↓
Python fetches data from Screener.in
            ↓
Excel workbook updates automatically
            ↓
Dashboard shows new signals
```

---

## **🔍 Monitoring**

### **Check if It's Working**

**Excel Status Bar** (bottom of Excel):
- Shows "Fetching data for ADANIENT..."
- Then "Data updated successfully!"

**Log Sheet in Excel**:
- Records every action
- Shows timestamps and status

**Terminal Output** (listener window):
```
🔍 Excel Listener - Monitoring Excel for Changes
==================================================
Triggered scraping for tickers: ['ADANIENT']
Successfully scraped 1 tickers
Excel workbook updated successfully
```

---

## **📁 Files Involved**

1. **`auto_scrape_vba.bas`** - VBA module that detects changes
2. **`listen_excel.py`** - Python listener (must be running)
3. **`trigger_scraping.py`** - Python scraper that fetches data
4. **`.trigger.json`** - Trigger file (auto-generated)

---

## **✅ Success Checklist**

- [ ] Listener is running (check terminal)
- [ ] VBA module is imported (check VBA Editor)
- [ ] Adding new ticker shows popup
- [ ] Clicking "Yes" updates Excel
- [ ] Data appears in Dashboard
- [ ] Data appears in sector sheets
- [ ] Log shows success

---

## **🚨 Troubleshooting**

### **Popup Not Showing?**
- Check VBA module is imported
- Check Config_Tickers sheet exists
- Check you're editing column B

### **No Data Fetched?**
- Check listener is running (`ps aux | grep listen_excel`)
- Check internet connection
- Check Screener.in is accessible
- Check logs: `tail -f logs/excel_listener.log`

### **Excel Not Updating?**
- Check Python has write access
- Check Excel file is not read-only
- Check logs for errors

---

## **🎉 That's It!**

Just add a ticker in Excel, click "Yes", and watch the magic happen! 🎊

**Full details**: See `AUTO_SCRAPE_IMPLEMENTATION.md`
