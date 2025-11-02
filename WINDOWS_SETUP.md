# Windows Setup Guide - Quarterly Data Automation System

This guide will help you set up and run the Quarterly Data Automation System on Windows.

## Prerequisites

- **Python 3.8+** (Check with `py --version`)
- **Microsoft Excel** (Microsoft 365 or Excel 2016+)
- **Internet connection** (for Screener.in scraping)

## Quick Setup

### 1. Navigate to Project Directory

Open PowerShell or Command Prompt and navigate to the project:

```powershell
cd D:\prithvi-work-22025\screener
```

### 2. Activate Virtual Environment

The virtual environment has already been created. Activate it:

```powershell
.\venv\Scripts\activate
```

You should see `(venv)` at the start of your command prompt.

### 3. Verify Installation

Test that all dependencies are installed:

```powershell
python -c "import requests, pandas, openpyxl, xlwings; print('All dependencies OK!')"
```

## Running the Application

### Method 1: Using the Batch Script (Easiest)

Simply double-click `start_windows.bat` or run:

```powershell
.\start_windows.bat
```

This will:
1. Activate the virtual environment
2. Run the data update script
3. Open the Excel workbook automatically

### Method 2: Manual Command Line

```powershell
# Activate environment
.\venv\Scripts\activate

# Run the update script
python update_excel.py

# Open Excel workbook
start excel_frontend\QuarterlyDataAutomation.xlsm
```

### Method 3: Quick Test

```powershell
# Run a quick test with a few companies
python quick_test.py
```

## Directory Structure

```
screener/
├── venv/                     # Virtual environment (created)
├── logs/                     # Log files (created automatically)
├── data/                     # CSV data files
├── backup/                   # Excel backup files
├── python_backend/          # Python scraping modules
├── excel_frontend/          # Excel workbook and VBA
├── start_windows.bat        # Windows startup script
└── update_excel.py          # Main automation script
```

## Installation Complete!

All dependencies are installed:

✅ **Core Packages**: requests, beautifulsoup4, pandas, lxml, numpy, openpyxl  
✅ **Excel Integration**: xlwings, pywin32  
✅ **Logging**: loguru  
✅ **Advanced Scraping**: selenium, webdriver-manager  
✅ **Testing**: pytest, black, flake8  
✅ **Scheduling**: schedule  
✅ **Configuration**: python-dotenv, pyyaml

## Common Commands

### Update Data

```powershell
python update_excel.py
```

### Test Scraping

```powershell
python quick_test.py
```

### Run Full Test Suite

```powershell
python test_suite.py
```

### Check Company List

```powershell
python my_companies.py
```

## Troubleshooting

### Problem: Virtual environment not activating

**Solution**: Make sure you're in the correct directory and run:
```powershell
.\venv\Scripts\activate
```

### Problem: "python" command not found

**Solution**: Use `py` instead of `python`:
```powershell
py update_excel.py
```

### Problem: Excel file not found

**Solution**: Create the workbook first:
```powershell
python excel_frontend\create_workbook.py
```

### Problem: Permission denied

**Solution**: Run PowerShell as Administrator or check file permissions.

### Problem: Import errors

**Solution**: Reinstall dependencies:
```powershell
pip install -r python_backend\requirements.txt
pip install xlwings
```

## Next Steps

1. **Edit Company List**: Modify `my_companies.py` to add/remove stocks
2. **Customize Scraping**: Edit `python_backend/screener_scraper.py`
3. **Setup VBA**: Follow `excel_frontend/VBA_INTEGRATION_INSTRUCTIONS.md`
4. **Schedule Updates**: Use `python python_backend/scheduler.py`

## Documentation

- **Quick Start**: `README.md`
- **Complete Guide**: `RUNBOOK.md`
- **Testing**: `TESTING_GUIDE.md`
- **Auto-Scrape**: `AUTO_SCRAPE_IMPLEMENTATION.md`
- **VBA Setup**: `excel_frontend/VBA_INTEGRATION_INSTRUCTIONS.md`

## Support

For issues and questions, check the logs in the `logs/` directory.

---

**Setup completed successfully!** You can now run `start_windows.bat` or use `python update_excel.py` to get started.

