# Visible Metrics Configuration - Quick Summary

## What Was Implemented

You can now **choose which metrics appear in your Excel sector sheets** through the GUI!

---

## Default Configuration

**By default, only 5 key metrics are shown:**

1. Sales Growth(YoY) %
2. Sales Growth(QoQ) %
3. EPS in Rs
4. EPS Growth(YoY) %
5. EPS Growth(QoQ) %

---

## How to Configure

### Step 1: Open Modern GUI

```powershell
cd D:\prithvi-work-22025\screener
.\Launch_Modern_GUI.bat
```

### Step 2: Navigate to Settings

1. Click **⚙️ Settings** tab
2. Click **Visible Metrics** sub-tab

### Step 3: Select Your Metrics

- ✅ Check metrics you want to show
- ❌ Uncheck metrics you want to hide

Quick actions:
- **Select All** - Show all 15 metrics
- **Deselect All** - Hide all
- **Reset to Defaults** - Back to 5 key metrics

### Step 4: Save

Click **Save Metrics Configuration**

---

## What Happens Next

When you add or update companies:
- ✅ Only selected metrics are written to Excel
- ✅ Row spacing automatically adjusts
- ✅ Cleaner, more focused sheets

---

## All 15 Available Metrics

You can choose from:

1. Sales
2. Sales Growth(YoY) %
3. Sales Growth(QoQ) %
4. Expenses
5. Operating Profit
6. OPM %
7. Other Income
8. Interest
9. Depreciation
10. Profit before tax
11. Tax %
12. Net Profit
13. EPS in Rs
14. EPS Growth(YoY) %
15. EPS Growth(QoQ) %

---

## Configuration File

Saved in: `config/visible_metrics.json`

---

## Changes Made

### Files Modified:

1. **settings_manager.py**
   - Added methods to load/save/get visible metrics
   - Default: 5 key metrics enabled

2. **sector_updater_modern_gui.py**
   - Added "Visible Metrics" section in Settings tab
   - Interface with checkboxes for all metrics
   - Save/Select All/Deselect All/Reset buttons

3. **trigger_scraping.py**
   - Reads visible metrics from configuration
   - Only writes selected metrics to Excel
   - Dynamic row spacing based on metrics count

---

## Example: Show Only Growth Metrics

1. Settings → Visible Metrics
2. Select only:
   - Sales Growth(YoY) %
   - Sales Growth(QoQ) %
   - EPS Growth(YoY) %
   - EPS Growth(QoQ) %
3. Save

**Result**: Excel sheets show only 4 growth metrics per company

---

## Benefits

✅ **Cleaner sheets** - Remove unused metrics  
✅ **Faster Excel** - Fewer rows = better performance  
✅ **Focused analysis** - See only what matters  
✅ **Customizable** - Different needs, different metrics  

---

## Note

- Configuration applies to **NEW updates only**
- To apply to existing sheets: Update the sector from GUI
- Changes are logged in detail

---

**Complete Documentation**: See `VISIBLE_METRICS_FEATURE.md` for full details

**Status**: ✅ Fully Implemented and Ready to Use!

