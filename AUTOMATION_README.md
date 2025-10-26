# 🚀 Excel Automation - Complete Guide

## 🎯 **What This Does**

This system automatically:
1. **Scrapes** quarterly financial data from Screener.in
2. **Updates** your Excel workbook directly (no manual CSV import!)
3. **Generates** BUY/SELL/OTHER signals automatically
4. **Updates** Dashboard and sector sheets with live data
5. **Logs** all activities for monitoring

## 🚀 **Quick Start**

### **One-Command Update**
```bash
python3 update_excel.py
```

That's it! Your Excel workbook will be updated with fresh data.

## 📁 **File Structure**

```
scrapper-screener/
├── update_excel.py              # 🚀 MAIN SCRIPT - Run this!
├── auto_update_excel.py         # Complete automation engine
├── my_companies.py              # 📝 Edit this to add/remove companies
├── python_backend/
│   ├── screener_scraper.py      # Web scraping engine
│   └── excel_integration.py     # Excel writing engine
├── excel_frontend/
│   └── QuarterlyDataAutomation.xlsm  # 📊 Your Excel workbook
├── data/                        # CSV backups
├── logs/                        # System logs
└── backup/                      # Excel backups
```

## ⚙️ **Configuration**

### **Add/Remove Companies**
Edit `my_companies.py`:
```python
MY_COMPANIES = [
    'RELIANCE',    # Oil & Gas
    'TCS',         # IT
    'HDFCBANK',    # Banking
    # Add more companies here...
]
```

### **Available Companies by Sector**
- **Banking**: HDFCBANK, ICICIBANK, KOTAKBANK, SBIN, AXISBANK
- **IT**: TCS, INFY, WIPRO, HCLTECH, TECHM
- **Oil & Gas**: RELIANCE, ONGC, IOC, BPCL, HPCL
- **FMCG**: HINDUNILVR, ITC, NESTLEIND, DABUR, MARICO
- **Auto**: MARUTI, TATAMOTORS, M&M, BAJAJ-AUTO, HEROMOTOCO
- **Pharma**: SUNPHARMA, DRREDDY, CIPLA, DIVISLAB, BIOCON
- **Others**: BHARTIARTL, ASIANPAINT, TITAN, ULTRACEMCO, POWERGRID

## 📊 **What Gets Updated**

### **1. Facts_Queries Sheet**
- Raw quarterly data from Screener.in
- Sales, EPS, Net Profit for each quarter
- Company information and timestamps

### **2. Dashboard Sheet**
- Current BUY/SELL/OTHER signals
- Latest quarterly data
- Color-coded signals (Green=BUY, Red=SELL, Yellow=OTHER)

### **3. Sector Sheets**
- Individual sheets for each sector
- YoY and QoQ growth calculations
- Signal generation with reasons

### **4. Log Sheet**
- Update timestamps
- Success/failure counts
- Error tracking

## 🔧 **Advanced Usage**

### **Manual Scraping**
```bash
# Test with specific companies
python3 quick_test.py

# Scrape your configured companies
python3 scrape_my_companies.py
```

### **Excel Integration Only**
```bash
# Just update Excel (if you have CSV data)
python3 python_backend/excel_integration.py
```

### **Scheduled Updates**
```bash
# Run daily at 06:00 IST
python3 python_backend/scheduler.py
```

## 📈 **Signal Logic**

The system generates signals based on:
- **BUY**: Sales growth > 10% AND EPS growth > 5%
- **SELL**: Sales growth < -5% OR EPS growth < -5%
- **OTHER**: Everything else

## 🛠️ **Troubleshooting**

### **Common Issues**

1. **"Excel workbook not found"**
   ```bash
   python3 excel_frontend/create_workbook.py
   ```

2. **"No data scraped"**
   - Check internet connection
   - Verify company tickers are correct
   - Check Screener.in accessibility

3. **"Failed to save workbook"**
   - Make sure Excel file is not open
   - Check file permissions
   - Ensure sufficient disk space

### **Logs**
Check `logs/auto_update.log` for detailed error information.

## 📋 **Current Status**

✅ **Working Features:**
- Web scraping from Screener.in
- Direct Excel workbook updates
- Signal generation
- Dashboard updates
- Sector sheet updates
- Logging and monitoring
- Company configuration
- Error handling

⚠️ **Known Issues:**
- Some banking companies (HDFCBANK, ICICIBANK, KOTAKBANK) fail to scrape
- Sector detection needs improvement
- VBA macros not yet implemented

## 🎯 **Next Steps**

1. **Fix banking company scraping**
2. **Implement VBA macros** for security and navigation
3. **Add Power Query connections** for automatic refresh
4. **Implement two-layer security** (Viewer/Editor passwords)
5. **Create comprehensive runbook**

## 📞 **Support**

- Check logs in `logs/` directory
- Review error messages in console output
- Verify company tickers in `my_companies.py`
- Ensure Excel workbook exists and is not open

---

**🎉 You now have a fully automated Excel system that updates itself with fresh quarterly data!**
