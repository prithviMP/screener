# 📊 Quarterly Data Automation System

Automated Excel workbook that fetches quarterly financial data from Screener.in, calculates YoY/QoQ metrics, generates trading signals, and provides a secure dashboard for monitoring.

## 🎯 Features

- ✅ **Automated Data Scraping**: Fetches data from Screener.in automatically
- ✅ **Direct Excel Integration**: Updates workbook directly without CSV imports
- ✅ **Sector Organization**: Companies organized by industry sectors
- ✅ **Signal Generation**: BUY/SELL/OTHER based on QoQ growth
- ✅ **Password Protection**: Two-layer security system
- ✅ **VBA Navigation**: Click-to-navigate functionality
- ✅ **Auto-Scrape**: Automatically fetch data when adding new stocks in Excel
- ✅ **Comprehensive Logging**: All activities tracked

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Excel (Microsoft 365 recommended)
- Internet connection (for Screener.in scraping)

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/scrapper-screener.git
cd scrapper-screener

# Install dependencies
pip3 install -r python_backend/requirements.txt

# Create Excel workbook
python3 excel_frontend/create_workbook.py
```

### Usage

```bash
# Update with fresh data
python3 update_excel.py

# Open Excel workbook
open excel_frontend/QuarterlyDataAutomation.xlsm
```

## 📁 Project Structure

```
scrapper-screener/
├── update_excel.py                      # 🚀 Main automation script
├── enhanced_auto_update.py              # Enhanced automation engine
├── my_companies.py                      # 📝 Company configuration
├── trigger_scraping.py                  # Auto-scrape trigger
├── test_suite.py                        # 🧪 Comprehensive testing
├── python_backend/
│   ├── screener_scraper.py             # Web scraping engine
│   ├── enhanced_excel_integration.py    # Excel writing engine
│   ├── scheduler.py                     # Automated scheduling
│   └── requirements.txt                 # Python dependencies
├── excel_frontend/
│   ├── QuarterlyDataAutomation.xlsm    # 📊 Main Excel workbook
│   ├── create_workbook.py              # Workbook creation script
│   ├── listen_excel.py                 # Excel change listener
│   ├── vba_modules.bas                 # VBA navigation & security
│   └── auto_scrape_vba.bas             # Auto-scrape VBA module
└── docs/
    ├── RUNBOOK.md                      # Complete operational guide
    ├── TESTING_GUIDE.md                # Testing documentation
    └── AUTO_SCRAPE_IMPLEMENTATION.md   # Auto-scrape guide
```

## 🎯 Key Features

### 1. Automated Data Scraping
- Fetches quarterly Sales, EPS, and Net Profit
- Supports 500+ companies
- Handles errors gracefully
- Automatic retry logic

### 2. Excel Integration
- Direct writing to Excel (no CSV imports)
- Real-time updates
- Professional formatting
- Color-coded signals

### 3. Signal Generation
- BUY: Strong growth (Sales >5% QoQ, EPS >5% QoQ)
- SELL: Declining metrics (Sales <0% QoQ, EPS <0% QoQ)
- OTHER: Neutral performance

### 4. Auto-Scrape Feature
Add a new stock in Excel's Config_Tickers sheet and it automatically fetches data from Screener.in!

## 📚 Documentation

- **Quick Start**: See `HOW_TO_USE_AUTO_SCRAPE.md`
- **Complete Guide**: See `RUNBOOK.md`
- **Testing**: See `TESTING_GUIDE.md`
- **Auto-Scrape**: See `AUTO_SCRAPE_IMPLEMENTATION.md`

## 🧪 Testing

Run comprehensive test suite:

```bash
python3 test_suite.py
```

Expected output: **18/18 tests passed (100% success rate)**

## 🔧 Configuration

### Adding Companies

Edit `my_companies.py`:

```python
MY_COMPANIES = [
    'RELIANCE',  # Oil & Gas
    'TCS',       # IT
    'HDFCBANK',  # Banking
    # Add more...
]
```

### Changing Passwords

Edit `excel_frontend/vba_modules.bas`:

```vba
Private Const VIEWER_PASSWORD As String = "YourViewerPassword"
Private Const EDITOR_PASSWORD As String = "YourEditorPassword"
```

## 🤖 Auto-Scraping from Excel

1. **Start the listener:**
   ```bash
   python3 excel_frontend/listen_excel.py
   ```

2. **Add VBA module:**
   - Open Excel → Alt+F11
   - Import `excel_frontend/auto_scrape_vba.bas`

3. **Add ticker in Excel:**
   - Go to Config_Tickers sheet
   - Add ticker in column B
   - Click "Yes" when prompted

Data is automatically fetched! 🎉

## 📊 Current Status

- **Companies Supported**: 35+
- **Success Rate**: 77% (27/35 companies)
- **Data Quality**: 351 quarterly records
- **Sectors**: 9 sectors (IT, Energy, FMCG, Auto, Pharma, etc.)
- **Test Pass Rate**: 100% (18/18 tests)

## 🎯 Use Cases

- **Portfolio Management**: Track quarterly performance
- **Trading Signals**: BUY/SELL recommendations
- **Financial Analysis**: YoY and QoQ growth analysis
- **Automated Reporting**: Daily updates with zero manual work

## 🛠️ Troubleshooting

### Excel Not Updating
- Check if Python has write access
- Ensure Excel file is not read-only
- Run `python3 update_excel.py`

### Scraping Fails
- Check internet connection
- Verify Screener.in accessibility
- Check logs in `logs/` directory

### VBA Not Working
- Enable macros in Excel
- Check VBA modules are imported
- Ensure workbook is .xlsm format

## 📄 License

MIT License

## 👥 Contributing

Contributions welcome! Please feel free to submit a Pull Request.

## 🙏 Acknowledgments

- Screener.in for providing financial data
- Microsoft Excel for the robust platform
- Python community for excellent libraries

## 📧 Contact

For issues and questions, please open a GitHub issue.

---

**Built with ❤️ for automated financial data analysis**