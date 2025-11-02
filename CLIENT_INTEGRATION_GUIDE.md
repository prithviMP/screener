# 🚀 Client Integration Guide

**Integrating Auto-Scraping with Your Existing Excel Workbook**

---

## 📋 **Overview**

This guide will help you integrate the auto-scraping functionality with your existing `MYBINIYOGEXCEL.xlsm` workbook while preserving all your current data, formulas, and formatting.

---

## 🎯 **What You'll Get**

### **Enhanced Features:**
- ✅ **Auto-data fetching** when you add tickers
- ✅ **BUY/SELL segregation** in your ALL SIGNALS sheet
- ✅ **Sector-specific sheets** with quarterly data
- ✅ **YoY/QoQ calculations** automatically
- ✅ **Signal generation** (BUY/SELL/HOLD)
- ✅ **All existing data preserved**

### **New Sheets Added:**
- `Config_Tickers` - Where you add new tickers
- `Facts_Queries` - Raw scraped data storage
- `Log` - System activity tracking

---

## 🛠️ **Step-by-Step Setup**

### **Step 1: Prepare Your Workbook**

1. **Backup your existing workbook** (important!)
2. **Place your workbook** in the `excel_frontend` folder
3. **Rename it to** `MYBINIYOGEXCEL.xlsm`

### **Step 2: Run Setup Script**

```bash
cd screener
python setup_client_workbook.py
```

This will:
- Analyze your existing workbook structure
- Add the necessary sheets (Config_Tickers, Facts_Queries, Log)
- Preserve all your existing data

### **Step 3: Import VBA Module**

1. **Open your Excel workbook**
2. **Press Alt + F11** to open VBA editor
3. **Right-click on your workbook** in the Project Explorer
4. **Select Insert → Module**
5. **Copy and paste** the contents of `client_integration_vba.bas`
6. **Save the workbook** (Ctrl + S)

### **Step 4: Initialize Integration**

1. **Press Alt + F8** to open Macros dialog
2. **Run the macro:** `InitializeClientIntegration`
3. **Click OK** when you see the success message

### **Step 5: Start Python Listener**

```bash
cd screener
python Python/listen_excel.py
```

Keep this running in the background.

---

## 🎮 **How to Use**

### **Adding New Tickers:**

1. **Go to Config_Tickers sheet**
2. **Add ticker in Column B** (e.g., "SWIGGY")
3. **Press Enter**
4. **Confirm the popup** to fetch data
5. **Wait 10-15 seconds** for data to populate

### **What Happens Automatically:**

1. **Data is scraped** from Screener.in
2. **Facts_Queries sheet** gets populated with raw data
3. **Sector sheet** is created/updated (e.g., FMCG for SWIGGY)
4. **ALL SIGNALS sheet** gets updated with BUY/SELL sections
5. **YoY/QoQ percentages** are calculated
6. **Signals are generated** (BUY/SELL/HOLD)

---

## 📊 **Sheet Structure**

### **Config_Tickers Sheet:**
```
| Row | Ticker | Sector | Status | Last Updated |
|-----|--------|--------|--------|--------------|
| 1   | SWIGGY | FMCG   | Ready  | 2025-01-27   |
| 2   | TCS    | IT     | Ready  | 2025-01-27   |
```

### **Facts_Queries Sheet:**
```
| Ticker | Company | Sector | Quarter | Sales | EPS | Net_Profit | Timestamp |
|--------|---------|--------|---------|-------|-----|------------|-----------|
| SWIGGY | Swiggy  | FMCG   | Jun-24  | 15227 | 0   | -2350      | 2025-01-27|
```

### **Sector Sheets (e.g., FMCG, IT, Banking):**
```
| Company | Ticker | Quarter | Sales | YoY Sales % | QoQ Sales % | EPS | YoY EPS % | QoQ EPS % | Net Profit | Signal | Reason |
|---------|--------|---------|-------|-------------|-------------|-----|-----------|-----------|------------|--------|--------|
| Swiggy  | SWIGGY | Jun-24  | 15227 | 25.5%       | 12.3%       | 0   | N/A       | N/A       | -2350      | HOLD   | Growth |
```

### **ALL SIGNALS Sheet (Enhanced):**
Your existing BUY/SELL sections will be automatically populated:

**BUY Section:**
- Companies with strong growth signals
- Positive YoY/QoQ metrics

**SELL Section:**
- Companies with weak performance
- Negative growth indicators

---

## 🔧 **Customization**

### **Signal Logic:**
Edit the `GenerateSignal` function in VBA to customize BUY/SELL criteria:

```vba
Function GenerateSignal(ws As Worksheet, row As Long) As String
    Dim sales As Double
    Dim eps As Double
    
    sales = Val(ws.Cells(row, 5).Value) ' Sales
    eps = Val(ws.Cells(row, 6).Value)   ' EPS
    
    ' Your custom logic here
    If sales > 10000 And eps > 0 Then
        GenerateSignal = "BUY"
    ElseIf sales < 5000 Or eps < 0 Then
        GenerateSignal = "SELL"
    Else
        GenerateSignal = "HOLD"
    End If
End Function
```

### **Sector Mapping:**
Edit the `sector_mapping` in `client_workbook_handler.py`:

```python
self.sector_mapping = {
    'SWIGGY': 'FMCG', 
    'TCS': 'IT', 
    'RELIANCE': 'Energy',
    # Add your custom mappings
}
```

---

## 🐛 **Troubleshooting**

### **Common Issues:**

**1. "Workbook not found" error:**
- Ensure workbook is in `excel_frontend/MYBINIYOGEXCEL.xlsm`
- Check file name spelling

**2. "VBA error" when adding ticker:**
- Ensure VBA module is imported correctly
- Check if Python listener is running

**3. "No data populated" after adding ticker:**
- Check Log sheet for error messages
- Verify internet connection
- Ensure ticker symbol is correct

**4. "Permission denied" error:**
- Close Excel completely
- Restart Python listener
- Reopen Excel workbook

### **Debug Steps:**

1. **Check Log sheet** for detailed error messages
2. **Check Python console** for scraping errors
3. **Verify ticker exists** on Screener.in
4. **Test with known tickers** (SWIGGY, TCS, RELIANCE)

---

## 📞 **Support**

### **Log Files:**
- `logs/trigger_scraping.log` - Python scraping logs
- `Log` sheet in Excel - VBA activity logs

### **Test Tickers:**
- **SWIGGY** (FMCG) - Good for testing
- **TCS** (IT) - Reliable data
- **RELIANCE** (Energy) - Large company

---

## ✅ **Success Checklist**

- [ ] Workbook backed up
- [ ] Setup script run successfully
- [ ] VBA module imported
- [ ] InitializeClientIntegration macro run
- [ ] Python listener started
- [ ] Test ticker added successfully
- [ ] Data populated in all sheets
- [ ] BUY/SELL sections updated
- [ ] Signals generated correctly

---

**🎉 Your workbook is now enhanced with auto-scraping capabilities while preserving all your existing work!**
