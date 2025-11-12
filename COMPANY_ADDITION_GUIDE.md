# Adding New Companies to Your Excel Sheets

This guide explains how to add new companies to your Screener.in data collection using the desktop GUI application.

## 🎯 Quick Start

1. **Launch the Desktop GUI:**
   ```bash
   # Double-click this file:
   run_desktop_gui.bat

   # Or run directly:
   venv\Scripts\python.exe sector_updater_desktop_gui.py
   ```

2. **Go to "➕ Add Companies" Tab**

3. **Add a New Company:**
   - Select sector from dropdown (IT, Banking, Energy, etc.)
   - Enter company ticker (e.g., "TCS", "RELIANCE", "INFY")
   - Click "➕ Scrape & Add Company"

## 📋 What Happens When You Add a Company

The system performs these steps automatically:

### 1. **Data Scraping** 🔍
- Connects to Screener.in
- Scrapes all quarterly financial data
- Extracts 15+ metrics for each quarter

### 2. **Database Storage** 💾
- Saves company data to SQLite database
- Updates database views for Excel connectivity
- Links company to selected sector

### 3. **Excel Sheet Update** 📊
- Adds company to appropriate sector sheet
- Updates all quarterly columns
- Maintains existing formatting

## 📊 Available Sectors

The GUI provides these sectors from Screener.in:

- **IT** - Information Technology
- **Banking** - Banks & Financial Services
- **Energy** - Oil, Gas & Power
- **FMCG** - Fast Moving Consumer Goods
- **Auto** - Automobiles & Auto Ancillaries
- **Pharma** - Pharmaceuticals
- **Chemicals** - Chemicals & Fertilizers
- **Defence** - Defence & Aerospace
- **Metals** - Metals & Mining
- **Cement** - Cement & Construction
- **And more...**

## 💡 Tips for Adding Companies

### **Finding Company Tickers**
- Use Screener.in search: https://www.screener.in/
- Common examples:
  - **TCS** (Tata Consultancy Services)
  - **INFY** (Infosys)
  - **WIPRO** (Wipro)
  - **HCLTECH** (HCL Technologies)
  - **TECHM** (Tech Mahindra)

### **Sector Selection**
- Choose the **primary business sector** of the company
- IT companies go in "IT" sector
- Banks go in "Banking" sector
- Energy companies go in "Energy" sector

### **Company Validation**
- The system will verify the ticker exists on Screener.in
- If scraping fails, you'll see an error message
- Check the activity log for detailed error information

## 🔍 Monitoring Progress

### **Progress Indicators**
- **Progress Bar**: Shows overall completion
- **Status Text**: Current operation description
- **Activity Log**: Detailed step-by-step logging

### **Success Indicators**
```
✅ Successfully added TCS to IT sector!
📊 Sector: IT
🏢 Company: Tata Consultancy Services Ltd
```

### **Error Indicators**
```
❌ Failed to scrape data for INVALID - company not found or no data available
💥 Failed to add company 'INVALID'
```

## 📈 What Gets Added

For each company added, you'll get:

### **Financial Metrics (15 total):**
- Sales & Sales Growth (YoY & QoQ)
- Expenses & Operating Profit
- OPM % (Operating Profit Margin)
- Other Income, Interest, Depreciation
- Profit before tax, Tax %, Net Profit
- EPS in Rs & EPS Growth (YoY & QoQ)

### **Quarterly Coverage:**
- All available quarters from Screener.in
- Typically 10-15 quarters of historical data
- Automatically formatted as "Mar-22", "Jun-22", etc.

## 🛠️ Troubleshooting

### **Common Issues**

1. **"Company not found"**
   - Verify ticker symbol is correct
   - Check if company exists on Screener.in
   - Try different capitalization

2. **"Sector sheet update failed"**
   - Company data was saved to database
   - Try updating sector manually from "Update Sectors" tab

3. **Network/Slow Response**
   - Screener.in scraping includes delays to be respectful
   - Progress may appear slow but is working
   - Check activity log for current status

### **Logs Location**
- Desktop GUI: `logs/sector_updater_desktop_gui.log`
- Check logs for detailed error messages and debugging info

## 🎯 Best Practices

### **Batch Adding Companies**
- Add companies from the same sector together
- Update the sector sheet after adding multiple companies
- This reduces redundant Excel operations

### **Data Verification**
- After adding, check your Excel file
- Verify data appears in the correct sector sheet
- Confirm all quarters and metrics are populated

### **Regular Updates**
- Add new companies as you discover them
- Update existing sectors periodically
- Keep your data collection current

## 📞 Support

If you encounter persistent issues:

1. Check the activity log for error details
2. Verify your ticker symbols on Screener.in
3. Ensure stable internet connection
4. Try running with administrator privileges

---

**Happy data collecting! Your Excel sheets will be automatically populated with fresh Screener.in data.** 📊✨
