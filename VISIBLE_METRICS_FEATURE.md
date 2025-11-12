# Visible Metrics Configuration Feature

## Overview

This feature allows you to customize which financial metrics appear in your Excel sector sheets. By default, only 5 key metrics are shown, but you can enable/disable any of the 15 available metrics through the GUI.

---

## Default Metrics (5 Key Metrics)

By default, only these metrics are visible:

1. **Sales Growth(YoY) %** - Year-over-Year sales growth
2. **Sales Growth(QoQ) %** - Quarter-over-Quarter sales growth
3. **EPS in Rs** - Earnings Per Share
4. **EPS Growth(YoY) %** - Year-over-Year EPS growth
5. **EPS Growth(QoQ) %** - Quarter-over-Quarter EPS growth

---

## All Available Metrics (15 Total)

You can choose to show/hide any of these:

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

## How to Configure Visible Metrics

### Step 1: Open Modern GUI

```powershell
cd D:\prithvi-work-22025\screener
.\Launch_Modern_GUI.bat
```

### Step 2: Navigate to Settings

1. Click the **Settings** tab
2. Click the **Visible Metrics** sub-tab

### Step 3: Select Metrics

- Check the box next to each metric you want to show
- Uncheck metrics you want to hide
- Use the buttons for quick actions:
  - **Select All** - Show all 15 metrics
  - **Deselect All** - Hide all metrics
  - **Reset to Defaults** - Show only the 5 key metrics

### Step 4: Save Configuration

Click **Save Metrics Configuration** to apply your changes.

---

## How It Works

### 1. Configuration Storage

Metrics configuration is stored in:
```
config/visible_metrics.json
```

Example content:
```json
{
  "Sales": false,
  "Sales Growth(YoY) %": true,
  "Sales Growth(QoQ) %": true,
  "Expenses": false,
  "Operating Profit": false,
  "OPM %": false,
  "Other Income": false,
  "Interest": false,
  "Depreciation": false,
  "Profit before tax": false,
  "Tax %": false,
  "Net Profit": false,
  "EPS in Rs": true,
  "EPS Growth(YoY) %": true,
  "EPS Growth(QoQ) %": true
}
```

### 2. Excel Sheet Updates

When you:
- **Add a company** - Only visible metrics are written
- **Update a sector** - Only visible metrics are written
- **Create a new sector sheet** - Only visible metrics are included

### 3. Dynamic Row Spacing

The system automatically adjusts:
- Company block spacing in Excel
- Row calculations when finding next available row
- Total metrics count in logs

---

## Benefits

### 1. Cleaner Sheets
Only show the metrics you care about

### 2. Faster Loading
Fewer rows = faster Excel performance

### 3. Focused Analysis
Remove noise, focus on key indicators

### 4. Customizable
Different sectors may need different metrics

---

## Use Cases

### Scenario 1: Focus on Growth Only
Enable only:
- Sales Growth(YoY) %
- Sales Growth(QoQ) %
- EPS Growth(YoY) %
- EPS Growth(QoQ) %

**Result**: 4 metrics per company

### Scenario 2: Complete Financial Picture
Enable all 15 metrics

**Result**: Full financial data

### Scenario 3: Profitability Analysis
Enable:
- Operating Profit
- OPM %
- Net Profit
- EPS in Rs

**Result**: Profitability-focused view

---

## Technical Implementation

### Files Modified

1. **settings_manager.py**
   - Added `visible_metrics_file` configuration
   - Added `load_visible_metrics()` method
   - Added `save_visible_metrics()` method
   - Added `get_visible_metrics()` method
   - Added `get_all_metrics()` method
   - Added `set_metric_visibility()` method
   - Added `is_metric_visible()` method

2. **sector_updater_modern_gui.py**
   - Added `setup_visible_metrics_section()` method
   - Added `save_metrics_configuration()` method
   - Added `select_all_metrics()` method
   - Added `deselect_all_metrics()` method
   - Added `reset_metrics_to_default()` method
   - Added new "Visible Metrics" tab in Settings

3. **trigger_scraping.py**
   - Modified `update_sector_sheet_direct()` to use visible metrics
   - Updated company block size calculation
   - Dynamic row spacing based on visible metrics count
   - Logs showing metrics count

### Code Flow

```
User selects metrics in GUI
        ↓
Saved to config/visible_metrics.json
        ↓
trigger_scraping.py reads config
        ↓
Only writes visible metrics to Excel
        ↓
Row spacing automatically adjusts
```

---

## Examples

### Example 1: Enable All Metrics

```
Steps:
1. Settings → Visible Metrics
2. Click "Select All"
3. Click "Save Metrics Configuration"

Result:
- All 15 metrics shown in Excel
- Company blocks are 17 rows (15 metrics + 2 blank)
```

### Example 2: Default Configuration

```
Steps:
1. Settings → Visible Metrics
2. Click "Reset to Defaults"

Result:
- Only 5 key metrics shown
- Company blocks are 7 rows (5 metrics + 2 blank)
- Cleaner, more focused sheets
```

### Example 3: Custom Selection

```
Steps:
1. Settings → Visible Metrics
2. Enable: Sales, Operating Profit, OPM %, Net Profit, EPS in Rs
3. Click "Save Metrics Configuration"

Result:
- 5 custom metrics shown
- Focused on absolute values and profitability
```

---

## Logs

When updating sheets, you'll see logs like:

```
2025-11-08 17:XX:XX - INFO - Using 5 visible metrics from settings
2025-11-08 17:XX:XX - INFO - Wrote 5 metrics for Company Name
2025-11-08 17:XX:XX - INFO - Successfully updated IT sector sheet
```

### Log Messages

- **"Using X visible metrics from settings"** - Confirms metrics loaded
- **"Wrote X metrics for Company"** - Shows metrics written
- **"Failed to load visible metrics, using defaults"** - Fallback to 5 key metrics

---

## Troubleshooting

### Issue 1: Changes not reflected in Excel

**Solution**: 
1. Close Excel file
2. Update sector from GUI
3. Reopen Excel

### Issue 2: Configuration not saving

**Solution**:
1. Check `config/` directory exists
2. Check file permissions
3. Check logs for errors

### Issue 3: Old sheets still show all metrics

**Solution**:
- Configuration only affects NEW updates
- Update the sector sheet to apply new configuration
- Or manually delete old data and re-update

---

## Default vs Custom

| Aspect | Default (5 Metrics) | All Metrics (15) |
|--------|-------------------|------------------|
| Rows per company | 7 | 17 |
| Excel performance | Fast | Slower |
| Data completeness | Key indicators only | Complete picture |
| Recommended for | Most users | Detailed analysis |

---

## API Reference

### SettingsManager Methods

```python
# Get list of visible metric names
visible_metrics = settings.get_visible_metrics()
# Returns: ['Sales Growth(YoY) %', 'Sales Growth(QoQ) %', ...]

# Get all available metrics
all_metrics = settings.get_all_metrics()
# Returns: ['Sales', 'Sales Growth(YoY) %', ...]

# Check if specific metric is visible
is_visible = settings.is_metric_visible("Sales")
# Returns: True or False

# Set metric visibility
settings.set_metric_visibility("Sales", True)
# Returns: True if successful

# Load raw configuration
metrics_dict = settings.load_visible_metrics()
# Returns: {'Sales': False, 'Sales Growth(YoY) %': True, ...}

# Save configuration
settings.save_visible_metrics(metrics_dict)
# Returns: True if successful
```

---

## Future Enhancements

Possible future features:

1. **Per-Sector Metrics** - Different metrics for different sectors
2. **Metric Ordering** - Customize the order of metrics
3. **Custom Metrics** - Define calculated metrics
4. **Preset Configurations** - Save/load metric presets
5. **Import/Export** - Share configurations with others

---

## Version Information

**Feature Added**: Version 2.2.0  
**Date**: November 8, 2025  
**Status**: Fully Functional  
**Default Behavior**: 5 key metrics enabled  

---

## Summary

This feature gives you complete control over which financial metrics appear in your Excel sector sheets:

✅ Choose from 15 available metrics  
✅ Save configurations through GUI  
✅ Automatic Excel updates  
✅ Dynamic row spacing  
✅ Defaults to 5 key metrics  

**Access**: Settings → Visible Metrics tab in Modern GUI

