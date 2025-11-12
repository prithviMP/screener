# ALL SIGNALS Feature - Quick Summary

## ✅ What's New

Automatic signal generation (BUY/SELL/HOLD/OTHER) for all companies based on your custom formulas!

---

## How It Works

### 1. Define Formulas
**Location**: GUI → Custom Signals tab

Example:
```
BUY: sales_yoy_percent > 15 and eps_yoy_percent > 10
SELL: sales_yoy_percent < 0 or eps_yoy_percent < 0
HOLD: sales_yoy_percent > 0 and sales_yoy_percent < 15
```

### 2. Configure Settings
**Location**: GUI → Settings → Signal Settings

- Set "Quarters to Evaluate" (default: 2)
- Determines how many recent quarters to analyze

### 3. Update Sector
**Any sector update triggers signal evaluation**

- Go to Sector Updates tab
- Select and update any sector
- Signals generated automatically

### 4. View Results
**Location**: Excel → ALL SIGNALS sheet

Shows:
- Signal (BUY/SELL/HOLD/OTHER)
- Company & Ticker
- Sector
- Reason
- Key metrics (Sales Growth, EPS Growth, Margin %)

---

## Example Signal Formulas

### Strong Growth (BUY)
```
sales_yoy_percent > 20 and eps_yoy_percent > 15
```

### Negative Trend (SELL)
```
sales_yoy_percent < 0 or eps_yoy_percent < -5
```

### Banking Quality (BUY)
```
financing_margin_percent > 20 and gross_npa_percent < 3
```

### Steady Performer (HOLD)
```
sales_yoy_percent > 10 and sales_yoy_percent < 20
```

---

## Available Variables

**Growth Metrics**:
- `sales_yoy_percent`, `sales_qoq_percent`
- `eps_yoy_percent`, `eps_qoq_percent`

**Profitability**:
- `opm_percent`, `financing_margin_percent`

**Absolute Values**:
- `sales`, `eps`, `net_profit`, `operating_profit`

**Banking**:
- `gross_npa_percent`

---

## Configuration

### Quarters to Evaluate

**Location**: Settings → Signal Settings

- **1 quarter**: Most recent only
- **2 quarters**: Recent trend (default, recommended)
- **3-4 quarters**: Medium-term trend
- **5-8 quarters**: Long-term stability

### Formula Priority

**Location**: Custom Signals tab

- Set priority number (1 = highest)
- Lower numbers evaluated first
- First match wins

---

## What Was Implemented

### Files Modified:

1. **trigger_scraping.py**
   - `_extract_metric_values()` - Extract N quarters data
   - `_evaluate_company_signals()` - Evaluate formulas
   - `_update_all_signals_sheet()` - Update Excel sheet

2. **settings_manager.py**
   - Added `signal_settings.json` configuration
   - Added `get_quarters_to_evaluate()` method
   - Added `set_quarters_to_evaluate()` method

3. **sector_updater_modern_gui.py**
   - Added "Signal Settings" tab in Settings
   - Configuration interface for quarters
   - Examples and help text

4. **signal_evaluator.py**
   - Safe formula evaluation (already existed)
   - Now fully integrated

---

## How to Use

### Quick Start:

**Step 1**: Open GUI
```powershell
cd D:\prithvi-work-22025\screener
.\Launch_Modern_GUI.bat
```

**Step 2**: Define a BUY formula
1. Custom Signals tab
2. Add signal with formula: `sales_yoy_percent > 15 and eps_yoy_percent > 10`
3. Save

**Step 3**: Update a sector
1. Sector Updates tab
2. Select any sector
3. Click "Update Sector"

**Step 4**: View signals
1. Open MYBINIYOGEXCEL.xlsm
2. Check ALL SIGNALS sheet
3. See all companies with signals!

---

## Example Output

ALL SIGNALS sheet will show:

```
Signal | Company           | Ticker | Sector | Reason        | Sales Growth | EPS Growth | Margin
-------|-------------------|--------|--------|---------------|--------------|------------|-------
BUY    | Infosys Ltd       | INFY   | IT     | Strong growth | 18.5%        | 12.3%      | 22.1%
BUY    | TCS Ltd           | TCS    | IT     | Strong growth | 16.2%        | 11.8%      | 24.5%
SELL   | Company ABC       | ABC    | Auto   | Negative      | -2.1%        | -5.3%      | 8.2%
HOLD   | Company XYZ       | XYZ    | Pharma | Moderate      | 8.5%         | 7.2%       | 15.3%
```

---

## Benefits

✅ **Automatic screening** - No manual work  
✅ **Custom criteria** - Your own formulas  
✅ **All companies** - One consolidated view  
✅ **Real-time** - Updates with latest data  
✅ **Actionable** - Clear BUY/SELL/HOLD signals  

---

## Use Cases

### 1. Quick Opportunities Scan
- Define aggressive BUY criteria
- Check for new opportunities weekly

### 2. Risk Management
- Define SELL criteria
- Monitor for declining stocks

### 3. Portfolio Review
- Set HOLD criteria
- Review existing positions

### 4. Sector Rotation
- Compare signals across sectors
- Identify strong sectors

---

## Configuration Files

### Signal Settings
**File**: `config/signal_settings.json`

```json
{
  "quarters_to_evaluate": 2,
  "min_quarters_required": 2,
  "evaluation_mode": "latest"
}
```

### Signal Formulas
**File**: `config/formulas.json`

(Managed through GUI - Custom Signals tab)

---

## Notes

1. **Signals update automatically** when you update any sector
2. **Formula order matters** - First match determines signal
3. **Test formulas** in Custom Signals tab before using
4. **Start simple** - Basic formulas first, refine later
5. **Review regularly** - Update after earnings seasons

---

## Troubleshooting

**No signals showing?**
- Check formulas are enabled
- Update at least one sector
- Verify data exists for companies

**All showing OTHER?**
- Formulas might be too restrictive
- Check if metrics are available
- Lower thresholds to test

**Signals not updating?**
- Update a sector sheet
- Check logs for errors
- Verify Excel file saved

---

## Documentation

Complete guide: `ALL_SIGNALS_FEATURE.md`

---

**Status**: ✅ Fully Implemented  
**Version**: 2.4.0  
**ALL TODOs**: Completed!  

**Your comprehensive stock signal system is ready to use!**

