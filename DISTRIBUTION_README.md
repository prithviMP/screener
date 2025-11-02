# Quarterly Data Automation - Plug & Play Package

**Version 3.0 | Windows Package | Ready to Use**

---

## 🎯 What's Included

This is a **complete plug-and-play package** that automatically fetches quarterly financial data from Screener.in and updates your Excel workbook in real-time.

### ✨ Key Features:
- ✅ One-click setup and start
- ✅ Automatic data fetching from Screener.in
- ✅ Real-time updates while Excel is open
- ✅ YoY/QoQ calculations automatic
- ✅ Signal generation (BUY/SELL/HOLD)
- ✅ Dashboard with all current signals
- ✅ Sector-wise organization
- ✅ Duplicate prevention

---

## 🚀 Quick Start (3 Steps)

### Step 1: Setup (One-Time)
Double-click `setup_windows.bat` and wait for completion.

### Step 2: Import VBA (One-Time)
See [Excel/VBA_IMPORT_GUIDE.md](Excel/VBA_IMPORT_GUIDE.md) for detailed instructions.

### Step 3: Start
Double-click `start_automation.bat` - Done!

Now add tickers in Excel and watch the magic happen!

---

## 📁 Package Structure

```
QuarterlyDataAutomation/
├── README.md                    # Main documentation
├── QUICK_START.md              # Quick start guide
├── SETUP_GUIDE.md              # Detailed setup
├── setup_windows.bat           # ⭐ Automated setup
├── start_automation.bat        # ⭐ One-click start
├── stop_automation.bat         # Stop automation
├── check_setup.bat             # Verify installation
│
├── Excel/                      # Excel files
│   ├── QuarterlyDataAutomation.xlsm
│   └── VBA_IMPORT_GUIDE.md
│
├── VBA_Modules/                # VBA code
│   ├── auto_scrape_vba.bas    # ⭐ Required
│   └── refresh_sheets_vba.bas  # Optional
│
└── Python/                     # Python scripts
    ├── requirements.txt
    ├── trigger_scraping.py
    ├── listen_excel.py
    └── python_backend/
```

---

## 📖 Documentation Files

- **[README.md](README.md)** - Complete feature overview
- **[QUICK_START.md](QUICK_START.md)** - 3-step getting started guide  
- **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Detailed setup & troubleshooting
- **[Excel/VBA_IMPORT_GUIDE.md](Excel/VBA_IMPORT_GUIDE.md)** - How to import VBA modules

---

## 💡 How to Use

1. **Run setup** → `setup_windows.bat`
2. **Import VBA** → Follow Excel/VBA_IMPORT_GUIDE.md
3. **Start** → `start_automation.bat`
4. **Add ticker** in Config_Tickers sheet
5. **Watch data appear** automatically!

---

## ✅ Ready to Use!

**Everything is pre-configured and ready to go!**

---

## 📞 Need Help?

See [SETUP_GUIDE.md](SETUP_GUIDE.md) for troubleshooting.

---

**Version 3.0 | Production Ready ✅**

