# Sector Sheet Updater Web GUI

A modern web-based GUI application to update Excel sector sheets from the database without needing to open Excel.

## Features

- **Web-based Interface** - Modern, responsive web application
- **Real-time Progress** - Live progress updates and detailed logging
- **Sector Selection** - Choose from available sectors (IT, Banking, Energy, etc.)
- **Company Selection** - Flexible multi-select companies to include
- **Direct Excel Updates** - Updates Excel files directly using xlwings
- **No Excel Required** - Works with Excel closed, no interference

## How to Launch

### Method 1: Run the Batch File (Easiest)

1. Double-click `run_streamlit_gui.bat` in the screener folder
2. Your default web browser will automatically open with the application

### Method 2: Manual Command Line

1. Open Command Prompt or PowerShell
2. Navigate to the screener folder:
   ```cmd
   cd D:\prithvi-work-22025\screener
   ```
3. Run the application:
   ```cmd
   venv\Scripts\streamlit run sector_updater_gui.py
   ```

### Method 3: Python Direct Execution

```cmd
venv\Scripts\python.exe sector_updater_gui.py
```

## GUI Interface

The application opens in your web browser with a clean, modern interface:

### Sidebar Controls

- **Sector Selection**: Dropdown to choose sector (IT, Banking, Energy, FMCG, etc.)
- **Company Count**: Shows total companies in selected sector
- **Select All/None**: Quick buttons to select/deselect all companies
- **Company Multi-select**: Choose specific companies to include in update
- **Update Button**: 🚀 Update Sector Sheet (primary action button)

### Main Content Area

- **Sector Header**: Shows currently selected sector
- **Selected Companies**: List of chosen companies (shows first 10 + count)
- **Progress Bar**: Real-time progress indicator during updates
- **Status Messages**: Current operation status
- **Log Area**: Detailed progress logs (last 10 messages)

## How It Works

1. **Database Connection**: Connects to SQLite database on startup
2. **Sector Loading**: Loads all available sectors from database
3. **Company Loading**: Loads companies for selected sector
4. **Data Retrieval**: Gets comprehensive company data including all metrics
5. **Excel Integration**: Opens Excel file in background using xlwings
6. **Data Writing**: Writes company metrics row-by-row to Excel
7. **Save & Close**: Saves changes and closes Excel file

## Data Structure Written to Excel

- **Column A**: Company names (one per 17-row block)
- **Column B**: Metric names (Sales, EPS, OPM, etc.)
- **Columns C-Z**: Quarterly data for each metric

**Layout per Company:**
```
Row N:     [Company Name] [Sales] [Q1] [Q2] [Q3] [Q4]
Row N+1:   [Empty]       [Sales YoY] [Q1] [Q2] [Q3] [Q4]
Row N+2:   [Empty]       [Sales QoQ] [Q1] [Q2] [Q3] [Q4]
... (15 metrics total)
Row N+17:  [Empty]       [Empty]    [Empty] ...
Row N+18:  [Empty]       [Empty]    [Empty] ...
```

## Requirements

- ✅ Python virtual environment set up
- ✅ Streamlit installed (`pip install streamlit`)
- ✅ Database populated with company data (`screener_data.db`)
- ✅ Excel file `MYBINIYOGEXCEL.xlsm` in `excel_frontend` folder
- ✅ xlwings for Excel integration

## Installation Check

Run this to verify all components:
```cmd
venv\Scripts\python.exe -c "import streamlit, xlwings; print('All dependencies installed')"
```

## Troubleshooting

### "Failed to connect to database"
- Check if `screener_data.db` exists in the screener folder
- Ensure database has quarterly data tables

### "Excel file not found"
- Verify `MYBINIYOGEXCEL.xlsm` exists in `excel_frontend` folder
- Check file path and permissions

### "Sector sheet not found"
- Ensure the sector sheet exists in the Excel file (IT, Banking, etc.)
- Sector names are case-sensitive

### "No companies found for sector"
- Check if database has data for that sector
- Run scraping to populate database first

### Update fails with xlwings error
- Ensure Excel is not open (xlwings works with closed files)
- Check xlwings installation: `pip install xlwings`
- Verify Excel file is not corrupted

### Streamlit won't start
- Install streamlit: `venv\Scripts\pip install streamlit`
- Check if port 8501 is available (default Streamlit port)
- Try different port: `streamlit run app.py --server.port 8502`

## Technical Details

- **Framework**: Streamlit (web-based Python app framework)
- **Database**: SQLite with custom Python database handler
- **Excel Integration**: xlwings for seamless Excel manipulation
- **Caching**: Streamlit caching for database connections
- **Progress**: Real-time progress callbacks and logging

## Comparison with Other Approaches

| Feature | Streamlit Web GUI | VBA Function | Manual Python |
|---------|------------------|--------------|---------------|
| **User Interface** | Modern web app | Excel dialog boxes | Command line |
| **Excel Required** | ❌ No | ✅ Yes | ❌ No |
| **Progress Feedback** | ✅ Live progress bar + logs | ⚠️ Status bar only | ✅ Console logs |
| **Company Selection** | ✅ Multi-select with preview | ❌ All or nothing | ❌ Code changes |
| **Ease of Use** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ |
| **Setup Complexity** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Portability** | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐⭐ |

## Advantages of Streamlit GUI

- **No Excel Dependency**: Works without opening Excel
- **Modern Interface**: Web-based, responsive, professional look
- **Flexible Selection**: Choose exactly which companies to update
- **Real-time Feedback**: Live progress and detailed logging
- **Cross-platform**: Works on Windows, Mac, Linux
- **Future-proof**: Easy to extend with new features

## Future Enhancements

- Add data validation and error recovery
- Implement batch processing for multiple sectors
- Add data visualization and charts
- Include backup/restore functionality
- Add user authentication and permissions

---

**Built with Streamlit • Direct Excel Integration • Modern Web UI**

The GUI application provides a more user-friendly experience while maintaining the same core functionality.
