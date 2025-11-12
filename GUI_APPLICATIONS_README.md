# GUI Applications for Screener.in Data Management

This directory contains user-friendly GUI applications for managing Screener.in data in Excel, including updating existing sector sheets and adding new companies with automatic scraping, eliminating the need to use Excel VBA directly.

## 🎯 Available Applications

### 1. Desktop GUI (`sector_updater_desktop_gui.py`)
A native Windows desktop application built with Tkinter.

**Features:**
- ✅ Native Windows application (no browser required)
- ✅ **Update existing sectors** - select from database sectors
- ✅ **Add new companies** - scrape from Screener.in with sector selection
- ✅ Real-time progress bar and status updates
- ✅ Activity log showing detailed operations
- ✅ Company count display for each sector
- ✅ Confirmation dialogs before operations
- ✅ Automatic sector sheet updates after adding companies
- ✅ Success/failure notifications

**How to Run:**
```bash
# Double-click this file:
run_desktop_gui.bat

# Or run directly:
venv\Scripts\python.exe sector_updater_desktop_gui.py
```

### 2. Web GUI (`sector_updater_gui.py`)
A modern web-based interface built with Streamlit.

**Features:**
- ✅ Modern web interface with responsive design
- ✅ Multi-select companies within sectors
- ✅ Advanced filtering and selection options
- ✅ Real-time progress updates
- ✅ Visual progress indicators
- ✅ Runs in any web browser

**How to Run:**
```bash
# Double-click this file:
run_web_gui.bat

# Or run directly:
venv\Scripts\streamlit.exe run sector_updater_gui.py
```

## 🚀 Quick Start

1. **Prerequisites:**
   - Python virtual environment activated
   - Database populated with company data (optional for adding new companies)
   - Excel file (MYBINIYOGEXCEL.xlsm) in `excel_frontend/` folder

2. **Choose Your Interface:**
   - **Desktop GUI**: Better for Windows users who prefer native apps
   - **Web GUI**: Better for advanced features and multi-company selection

3. **Usage Options:**

   **Option A: Update Existing Sectors**
   - Launch the GUI
   - Go to "📊 Update Sectors" tab
   - Select a sector from the dropdown (shows company count)
   - Click "🚀 Update Sector Sheet"
   - Wait for the progress bar to complete

   **Option B: Add New Companies**
   - Launch the GUI
   - Go to "➕ Add Companies" tab
   - Select sector from dropdown
   - Enter company ticker (e.g., "TCS", "RELIANCE")
   - Click "➕ Scrape & Add Company"
   - The system will scrape from Screener.in, save to database, and update the sector sheet

4. **Check Results:**
   - Open your Excel file (MYBINIYOGEXCEL.xlsm)
   - Navigate to the appropriate sector sheet
   - View the updated quarterly data

## 📊 What Gets Updated

Each GUI updates the corresponding sector sheet in your Excel file with:

- **15 Financial Metrics** per company:
  - Sales, Sales Growth (YoY & QoQ)
  - Expenses, Operating Profit, OPM %
  - Other Income, Interest, Depreciation
  - Profit before tax, Tax %, Net Profit
  - EPS in Rs, EPS Growth (YoY & QoQ)

- **Quarterly Data** across all available periods
- **Company Names** in Column A
- **Metric Names** in Column B
- **Quarter Values** in Columns C onwards

## 🛠️ Technical Details

### Database Integration
Both GUIs connect directly to the SQLite database (`screener_data.db`) and use the existing `update_sector_sheet_direct()` function from `trigger_scraping.py`.

### Excel Integration
- Uses `xlwings` library for seamless Excel integration
- Updates sheets without opening Excel manually
- Maintains existing formatting and headers

### Error Handling
- Comprehensive error logging
- User-friendly error messages
- Graceful failure recovery

## 📁 File Structure

```
screener/
├── sector_updater_desktop_gui.py    # Desktop GUI (Tkinter)
├── sector_updater_gui.py            # Web GUI (Streamlit)
├── run_desktop_gui.bat              # Desktop GUI launcher
├── run_web_gui.bat                  # Web GUI launcher
├── GUI_APPLICATIONS_README.md       # This file
└── logs/
    ├── sector_updater_desktop_gui.log
    └── sector_updater_gui.log
```

## 🔧 Troubleshooting

### Common Issues

1. **"No sectors found in database"**
   - Run data scraping first to populate the database
   - Check that `screener_data.db` exists and has data

2. **"Excel file not found"**
   - Ensure `excel_frontend/MYBINIYOGEXCEL.xlsm` exists
   - Check file path and permissions

3. **"Update failed"**
   - Check the activity log for specific error messages
   - Verify database connection
   - Ensure Excel file is not open/locked

### Logs Location
- Desktop GUI: `logs/sector_updater_desktop_gui.log`
- Web GUI: `logs/sector_updater_gui.log`

## 🎨 Interface Comparison

| Feature | Desktop GUI | Web GUI |
|---------|-------------|---------|
| **Platform** | Windows Native | Cross-platform |
| **Dependencies** | Python + Tkinter | Python + Streamlit |
| **Company Selection** | All companies in sector | Selective (multi-select) |
| **Add New Companies** | ✅ Yes (with sector selection) | ❌ No |
| **Progress Display** | Progress bar + status text | Visual progress + animations |
| **Setup** | Double-click batch file | Run streamlit command |
| **Best For** | Simple updates + adding companies | Advanced users, filtering |

## 📞 Support

If you encounter issues:

1. Check the log files in the `logs/` directory
2. Verify your database has data: `venv\Scripts\python.exe -c "from database_handler import ScreenerDatabase; db=ScreenerDatabase(); print('Companies:', db.conn.execute('SELECT COUNT(*) FROM quarterly_data').fetchone()[0])"`
3. Ensure Excel file exists and is accessible
4. Try running with administrator privileges if permission errors occur

---

**Choose the GUI that best fits your workflow and enjoy hassle-free Excel updates!** 🎉
