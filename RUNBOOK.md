# 📚 Quarterly Data Automation - Complete Runbook

## 🎯 **System Overview**

The Quarterly Data Automation system automatically scrapes financial data from Screener.in, processes it, and updates an Excel workbook with quarterly Sales, EPS, and Net Profit data. It generates BUY/SELL/OTHER signals and organizes data by sector.

### **Key Features**
- ✅ **Automated Data Scraping**: Fetches data from Screener.in
- ✅ **Direct Excel Integration**: Updates workbook automatically
- ✅ **Sector Organization**: Companies organized by industry
- ✅ **Signal Generation**: BUY/SELL/OTHER based on QoQ growth
- ✅ **Password Protection**: Two-layer security system
- ✅ **VBA Navigation**: Click-to-navigate functionality
- ✅ **Comprehensive Logging**: All activities tracked

---

## 🚀 **Quick Start Guide**

### **1. Initial Setup**
```bash
# Clone/navigate to project directory
cd scrapper-screener

# Install dependencies
pip3 install -r python_backend/requirements.txt

# Create Excel workbook
python3 excel_frontend/create_workbook.py

# Run the automation
python3 update_excel.py
```

### **2. Daily Usage**
```bash
# Update with fresh data
python3 update_excel.py

# Open Excel workbook
open excel_frontend/QuarterlyDataAutomation.xlsm
```

---

## 📁 **File Structure**

```
scrapper-screener/
├── update_excel.py                    # 🚀 MAIN SCRIPT - Run this!
├── enhanced_auto_update.py            # Enhanced automation engine
├── my_companies.py                    # 📝 Edit this to modify companies
├── test_suite.py                      # 🧪 Comprehensive testing
├── RUNBOOK.md                         # 📚 This documentation
├── python_backend/
│   ├── screener_scraper.py            # Web scraping engine
│   ├── enhanced_excel_integration.py  # Excel writing engine
│   ├── scheduler.py                   # Automated scheduling
│   └── requirements.txt               # Python dependencies
├── excel_frontend/
│   ├── QuarterlyDataAutomation.xlsm   # 📊 Main Excel workbook
│   ├── create_workbook.py             # Workbook creation script
│   ├── integrate_vba.py               # VBA integration tool
│   ├── vba_modules.bas                # VBA navigation & security
│   └── dashboard_module.bas           # VBA dashboard functionality
├── data/                              # CSV backups
├── logs/                              # System logs
└── backup/                            # Excel backups
```

---

## ⚙️ **Configuration**

### **Adding/Removing Companies**

Edit `my_companies.py`:
```python
MY_COMPANIES = [
    'RELIANCE',    # Oil & Gas
    'TCS',         # IT
    'HDFCBANK',    # Banking
    # Add more companies here...
]
```

### **Available Company Sectors**
- **Banking**: HDFCBANK, ICICIBANK, KOTAKBANK, SBIN, AXISBANK
- **IT**: TCS, INFY, WIPRO, HCLTECH, TECHM
- **Oil & Gas**: RELIANCE, ONGC, IOC, BPCL, HPCL
- **FMCG**: HINDUNILVR, ITC, NESTLEIND, DABUR, MARICO
- **Auto**: MARUTI, TATAMOTORS, M&M, BAJAJ-AUTO, HEROMOTOCO
- **Pharma**: SUNPHARMA, DRREDDY, CIPLA, DIVISLAB, BIOCON
- **Others**: BHARTIARTL, ASIANPAINT, TITAN, ULTRACEMCO, POWERGRID

### **Changing Passwords**

Edit `excel_frontend/vba_modules.bas`:
```vba
Private Const VIEWER_PASSWORD As String = "YourViewerPassword"
Private Const EDITOR_PASSWORD As String = "YourEditorPassword"
```

---

## 🔧 **Detailed Operations**

### **1. Data Scraping Process**

#### **Manual Scraping**
```bash
# Test with specific companies
python3 quick_test.py

# Scrape your configured companies
python3 scrape_my_companies.py

# Run enhanced automation
python3 enhanced_auto_update.py
```

#### **Automated Scraping**
```bash
# Schedule daily updates at 06:00 IST
python3 python_backend/scheduler.py
```

### **2. Excel Workbook Operations**

#### **Opening the Workbook**
1. Navigate to `excel_frontend/QuarterlyDataAutomation.xlsm`
2. Open in Excel
3. Enable macros when prompted

#### **Dashboard Navigation**
- **Company Names**: Click to open sector sheets (requires Viewer password)
- **Refresh Data**: Updates all data from Screener.in
- **Reset View**: Returns to Dashboard, hides all sheets
- **Unlock Edit**: Temporarily unlock for editing (requires Editor password)
- **Lock Down**: Re-protect all sheets

#### **Sector Sheets**
Each sector sheet contains:
- **Company Summaries**: Latest data with YoY/QoQ calculations
- **Detailed Quarterly Tables**: Complete historical data
- **Color-coded Signals**: Green=BUY, Red=SELL, Yellow=OTHER
- **Professional Formatting**: Headers, borders, auto-sizing

### **3. VBA Integration**

#### **Manual VBA Setup**
1. Open Excel workbook
2. Press `Alt + F11` to open VBA Editor
3. Import VBA modules:
   - `vba_modules.bas` (Navigation & Security)
   - `dashboard_module.bas` (Dashboard functionality)
4. Save and test functionality

#### **VBA Functions Available**
- `OpenStock(sector, ticker)` - Navigate to specific stock
- `ResetWorkbook()` - Return to Dashboard
- `RefreshData()` - Update all data
- `UnlockForEdit()` - Temporary unlock
- `LockDown()` - Re-protect sheets
- `ShowHelp()` - Display help

---

## 🧪 **Testing & Validation**

### **Run Test Suite**
```bash
python3 test_suite.py
```

### **Test Categories**
- **Python Backend Tests**: Scraping, data processing
- **Excel Integration Tests**: Workbook operations
- **Data Quality Tests**: Validation, consistency
- **Signal Generation Tests**: Logic verification
- **Sector Organization Tests**: Mapping accuracy
- **Error Handling Tests**: Recovery mechanisms
- **Performance Tests**: Speed, memory usage
- **End-to-End Tests**: Complete workflow

### **Manual Testing Checklist**
- [ ] Dashboard loads properly
- [ ] Buttons work correctly
- [ ] Company names are clickable
- [ ] Password prompts work
- [ ] Sector sheets open with data
- [ ] Auto-hide works after 10 minutes
- [ ] Lock/Unlock functions work
- [ ] Data refreshes correctly

---

## 🔒 **Security Features**

### **Two-Layer Password Protection**

#### **Layer 1: Viewer Password**
- **Purpose**: Access sector sheets
- **Default**: `Viewer123`
- **Function**: Allows viewing of individual sector data
- **Auto-hide**: Sheets hide after 10 minutes of inactivity

#### **Layer 2: Editor Password**
- **Purpose**: Edit formulas and logic
- **Default**: `Editor456`
- **Function**: Temporarily unlocks workbook for editing
- **Protection**: Re-locks automatically

### **Sheet Protection**
- **Formulas Hidden**: All calculation formulas are protected
- **Cells Locked**: Data cells cannot be modified
- **Structure Protected**: Sheet structure cannot be changed
- **Right-click Disabled**: Context menus disabled on protected sheets

---

## 📊 **Data Management**

### **Data Sources**
- **Primary**: Screener.in (automated scraping)
- **Fallback**: CSV exports (manual process)
- **Format**: Normalized quarterly data

### **Data Structure**
```
Ticker | Company_Name | Sector | Quarter | Sales | EPS | Net_Profit | Scrape_Timestamp
```

### **Data Quality**
- **Validation**: Automatic data type checking
- **Consistency**: Length validation across fields
- **Completeness**: Required field validation
- **Accuracy**: Cross-reference with source

### **Backup System**
- **Daily Snapshots**: Automatic Excel backups
- **CSV Exports**: Raw data backups
- **Log Files**: Activity tracking
- **Version Control**: Data versioning

---

## 🚨 **Troubleshooting**

### **Common Issues**

#### **1. "Excel workbook not found"**
```bash
# Solution: Create workbook first
python3 excel_frontend/create_workbook.py
```

#### **2. "No data scraped"**
- Check internet connection
- Verify company tickers are correct
- Check Screener.in accessibility
- Review logs in `logs/` directory

#### **3. "Failed to save workbook"**
- Ensure Excel file is not open
- Check file permissions
- Verify sufficient disk space
- Close Excel and try again

#### **4. "VBA macros not working"**
- Enable macros in Excel
- Check VBA modules are imported
- Verify syntax errors in VBA Editor
- Ensure workbook is saved as .xlsm

#### **5. "Navigation doesn't work"**
- Check sector sheets exist
- Verify ticker names match exactly
- Test password functionality
- Check VBA error messages

### **Error Logs**
- **Python Logs**: `logs/auto_update.log`
- **VBA Logs**: Check VBA Editor immediate window
- **Excel Logs**: `Log` sheet in workbook

### **Debug Mode**
```bash
# Run with verbose logging
python3 enhanced_auto_update.py --debug

# Test specific components
python3 test_suite.py --verbose
```

---

## 📈 **Performance Optimization**

### **Scraping Performance**
- **Rate Limiting**: 2-second delays between requests
- **Batch Processing**: Process multiple companies efficiently
- **Error Recovery**: Automatic retry for failed requests
- **Memory Management**: Efficient data structures

### **Excel Performance**
- **Direct Writing**: No CSV intermediate files
- **Formula Optimization**: Efficient calculation formulas
- **Memory Usage**: Optimized data structures
- **Auto-sizing**: Dynamic column widths

### **System Requirements**
- **Python**: 3.8+
- **Excel**: Microsoft 365 (for modern functions)
- **Memory**: 4GB+ RAM recommended
- **Storage**: 1GB+ free space

---

## 🔄 **Maintenance & Updates**

### **Daily Maintenance**
1. **Check Logs**: Review `logs/` directory
2. **Verify Data**: Check Facts_Queries sheet
3. **Test Signals**: Validate signal generation
4. **Backup Check**: Ensure backups are created

### **Weekly Maintenance**
1. **Update Companies**: Add/remove companies as needed
2. **Password Rotation**: Change passwords regularly
3. **Performance Review**: Check scraping speed
4. **Error Analysis**: Review failed companies

### **Monthly Maintenance**
1. **Full Testing**: Run complete test suite
2. **Data Cleanup**: Remove old backup files
3. **Security Review**: Audit password security
4. **Performance Optimization**: Review and optimize

### **Updating the System**
1. **Backup Current**: Save current workbook
2. **Update Code**: Pull latest changes
3. **Test Changes**: Run test suite
4. **Deploy**: Update production system

---

## 📞 **Support & Contact**

### **Documentation**
- **This Runbook**: Complete operational guide
- **Code Comments**: Inline documentation
- **Test Suite**: Comprehensive testing
- **VBA Help**: Built-in help function

### **Getting Help**
1. **Check Logs**: Review error messages
2. **Run Tests**: Use test suite for diagnosis
3. **Review Documentation**: Check this runbook
4. **VBA Help**: Use `ShowHelp()` function

### **Emergency Procedures**
1. **Data Recovery**: Use latest backup
2. **System Reset**: Recreate workbook
3. **Manual Override**: Use CSV fallback
4. **Contact Support**: Escalate if needed

---

## 🎯 **Success Metrics**

### **Operational Metrics**
- **Uptime**: 99%+ system availability
- **Data Accuracy**: 95%+ successful scraping
- **Refresh Time**: <10 minutes for full update
- **Error Rate**: <5% failed operations

### **Business Metrics**
- **Signal Accuracy**: Track signal performance
- **Data Coverage**: Monitor company coverage
- **User Adoption**: Track usage patterns
- **System Reliability**: Monitor stability

---

## 🚀 **Future Enhancements**

### **Planned Features**
- **Advanced Analytics**: Additional signal types
- **API Integration**: Direct data connections
- **Cloud Storage**: Online backup system
- **Mobile Access**: Mobile-friendly interface

### **Potential Improvements**
- **Machine Learning**: AI-powered signal generation
- **Real-time Updates**: Live data feeds
- **Advanced Security**: Enhanced protection
- **User Interface**: Improved dashboard

---

**🎉 Congratulations! You now have a complete, automated quarterly data system that updates itself with fresh financial data and generates trading signals. The system is production-ready and fully documented.**

**Last Updated**: 2025-10-25  
**Version**: 3.0  
**Status**: Production Ready ✅
