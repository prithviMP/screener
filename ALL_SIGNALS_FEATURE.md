# ALL SIGNALS Feature - Comprehensive Signal Evaluation

## Overview

The ALL SIGNALS sheet provides automatic signal generation (BUY/SELL/HOLD/OTHER) for all companies in your database based on custom formulas and financial metrics.

---

## What It Does

### Automatic Signal Generation
- Evaluates every company in your database
- Uses custom formulas you define
- Shows results in one consolidated "ALL SIGNALS" sheet
- Updates automatically when you update sector sheets

### Signal Types
1. **BUY** - Strong performers matching your buy criteria
2. **SELL** - Poor performers or negative trends
3. **HOLD** - Moderate performance
4. **OTHER** - No criteria matched or insufficient data

---

## How It Works

### Step 1: Define Signal Formulas

**Location**: GUI → Custom Signals tab (or Settings → Formulas Management)

Example formulas:

**BUY Signal**:
```
Formula: sales_yoy_percent > 15 and eps_yoy_percent > 10
Description: Strong growth - Sales >15%, EPS >10%
```

**SELL Signal**:
```
Formula: sales_yoy_percent < 0 or eps_yoy_percent < 0
Description: Negative growth trend
```

**HOLD Signal**:
```
Formula: sales_yoy_percent > 0 and sales_yoy_percent < 15
Description: Moderate growth
```

### Step 2: Configure Evaluation Settings

**Location**: GUI → Settings → Signal Settings

- **Quarters to Evaluate**: Choose how many recent quarters to use (default: 2)
- System averages metrics across selected quarters
- Minimum 1 quarter, maximum 8 quarters

### Step 3: Update Sector Sheet

When you update any sector sheet (or add a company):
- Signal evaluation runs automatically
- ALL SIGNALS sheet is updated
- All companies re-evaluated with latest data

### Step 4: View Results

**Location**: Excel → ALL SIGNALS sheet

Columns:
- **Signal**: BUY/SELL/HOLD/OTHER
- **Company**: Company name
- **Ticker**: Stock symbol
- **Sector**: Which sector the company belongs to
- **Reason**: Why this signal was assigned
- **Sales Growth YoY%**: Latest sales growth
- **EPS Growth YoY%**: Latest EPS growth
- **Margin %**: OPM% or Financing Margin%

---

## Available Variables for Formulas

### Growth Metrics (Percentages)
- `sales_yoy_percent` - Sales Year-over-Year growth %
- `sales_qoq_percent` - Sales Quarter-over-Quarter growth %
- `eps_yoy_percent` - EPS Year-over-Year growth %
- `eps_qoq_percent` - EPS Quarter-over-Quarter growth %

### Profitability Metrics
- `opm_percent` - Operating Profit Margin %
- `financing_margin_percent` - Financing Margin % (for banks)

### Absolute Values
- `sales` - Sales value (in crores)
- `eps` - Earnings Per Share (in Rs)
- `net_profit` - Net Profit (in crores)
- `operating_profit` - Operating Profit (in crores)

### Banking Metrics
- `gross_npa_percent` - Gross NPA % (for banks)

---

## Formula Examples

### Example 1: Strong Growth Companies
```
Formula: sales_yoy_percent > 20 and eps_yoy_percent > 15 and opm_percent > 15
Signal: BUY
Meaning: Companies with >20% sales growth, >15% EPS growth, and >15% OPM
```

### Example 2: Declining Performance
```
Formula: sales_yoy_percent < 0 or eps_yoy_percent < -5
Signal: SELL
Meaning: Companies with negative sales growth or EPS decline >5%
```

### Example 3: Quality Banking Stocks
```
Formula: financing_margin_percent > 20 and gross_npa_percent < 3 and eps_yoy_percent > 10
Signal: BUY
Meaning: Banks with >20% margin, <3% NPA, and >10% EPS growth
```

### Example 4: Consistent Performers
```
Formula: sales_yoy_percent > 10 and sales_yoy_percent < 20 and eps_yoy_percent > 5
Signal: HOLD
Meaning: Steady companies with 10-20% sales growth and >5% EPS growth
```

### Example 5: High Profitability
```
Formula: opm_percent > 25 and net_profit > 1000
Signal: BUY
Meaning: Highly profitable companies (>25% OPM and >1000 crore profit)
```

---

## Evaluation Process

### 1. Data Collection
- System collects all companies from database
- For each company, extracts latest N quarters of data (configurable)
- Calculates averages of growth metrics

### 2. Formula Evaluation
- Evaluates each signal formula in priority order
- First matching formula determines the signal
- Uses safe evaluation (no code execution risks)

### 3. Signal Assignment
- **BUY**: First priority - strong positive criteria
- **SELL**: Second priority - negative criteria
- **HOLD**: Third priority - moderate criteria
- **OTHER**: Default - no criteria matched

### 4. Sheet Update
- Creates/updates ALL SIGNALS sheet
- Sorts by signal type (BUY, SELL, HOLD, OTHER)
- Shows key metrics and reason for each signal

---

## Configuration Options

### Quarters to Evaluate

**Default**: 2 quarters

**Options**:
- **1 quarter**: Most recent data only (more volatile)
- **2 quarters**: Recent trend (recommended)
- **3-4 quarters**: Medium-term trend
- **5-8 quarters**: Long-term trend (more stable)

**How to Change**:
1. GUI → Settings → Signal Settings
2. Set "Quarters to Evaluate"
3. Save Settings
4. Update any sector to apply

### Formula Priority

Signals are evaluated in the order they appear in your formulas list.

**To Change Priority**:
1. GUI → Custom Signals tab
2. Set priority numbers (1 = highest)
3. Lower numbers evaluated first
4. First match wins

---

## Usage Scenarios

### Scenario 1: Quick Scan for Opportunities

**Setup**:
- Define aggressive BUY formula (high growth thresholds)
- Update all sectors
- Check ALL SIGNALS sheet for BUY signals

**Result**: List of high-growth companies to research

### Scenario 2: Risk Management

**Setup**:
- Define conservative SELL formula (negative trends)
- Review SELL signals regularly
- Consider reducing positions

**Result**: Early warning system for declining stocks

### Scenario 3: Banking Sector Focus

**Setup**:
- Create banking-specific BUY formula
- Use financing_margin_percent and gross_npa_percent
- Filter ALL SIGNALS by Banking sector

**Result**: Quality banks meeting your criteria

### Scenario 4: Quarterly Review

**Setup**:
- Set quarters_to_evaluate = 4
- Define HOLD criteria for steady performers
- Review after earnings season

**Result**: Medium-term performance view

---

## Excel Sheet Format

### ALL SIGNALS Sheet Structure

```
Column A: Signal (BUY/SELL/HOLD/OTHER)
Column B: Company (Company name)
Column C: Ticker (Stock symbol)
Column D: Sector (Sector name)
Column E: Reason (Why this signal)
Column F: Sales Growth YoY%
Column G: EPS Growth YoY%
Column H: Margin %
```

### Formatting
- **Header Row**: Bold, light blue background
- **Frozen Panes**: Header row stays visible when scrolling
- **Sorted by**: Signal type (BUY first, then SELL, HOLD, OTHER)

---

## Technical Details

### Files Modified

1. **trigger_scraping.py**
   - `_extract_metric_values()` - Extract latest N quarters
   - `_evaluate_company_signals()` - Evaluate formulas for a company
   - `_update_all_signals_sheet()` - Update Excel sheet

2. **settings_manager.py**
   - `signal_settings_file` configuration
   - `load_signal_settings()` / `save_signal_settings()`
   - `get_quarters_to_evaluate()` / `set_quarters_to_evaluate()`

3. **sector_updater_modern_gui.py**
   - `setup_signal_settings_section()` - GUI configuration
   - `save_signal_settings()` - Save settings from GUI
   - `reset_signal_settings()` - Reset to defaults

4. **signal_evaluator.py**
   - `FormulaEvaluator` class - Safe formula evaluation
   - AST-based parsing (no eval() risks)
   - Supports math, logic, and comparison operators

### Configuration File

**Location**: `config/signal_settings.json`

**Example**:
```json
{
  "quarters_to_evaluate": 2,
  "min_quarters_required": 2,
  "evaluation_mode": "latest",
  "include_growth_metrics": true,
  "show_reason": true,
  "show_metrics": true
}
```

### Signal Evaluation Flow

```
1. User updates sector → trigger_scraping.py called
         ↓
2. After sector update → _update_all_signals_sheet() called
         ↓
3. Load all companies from database
         ↓
4. For each company:
   a. Extract metrics (last N quarters)
   b. Average growth percentages
   c. Evaluate formulas in priority order
   d. Assign first matching signal
         ↓
5. Write results to ALL SIGNALS sheet
         ↓
6. Format and save workbook
```

---

## Benefits

✅ **Automatic Analysis** - No manual review needed  
✅ **Consistent Criteria** - Same rules applied to all companies  
✅ **Customizable** - Define your own formulas  
✅ **Comprehensive** - All companies in one view  
✅ **Real-time** - Updates with latest data  
✅ **Actionable** - Clear BUY/SELL/HOLD signals  

---

## Best Practices

### 1. Start Simple
- Begin with basic formulas (sales/EPS growth)
- Test with a few companies
- Refine based on results

### 2. Use Realistic Thresholds
- Don't set criteria too high (few matches)
- Don't set too low (too many matches)
- Balance sensitivity vs. selectivity

### 3. Consider Multiple Quarters
- 1-2 quarters: Recent trends
- 3-4 quarters: Medium-term patterns
- 5-8 quarters: Long-term stability

### 4. Review Regularly
- Check after earnings seasons
- Update formulas as market changes
- Validate signals against actual performance

### 5. Combine with Manual Analysis
- Signals are starting points
- Do additional research on BUY signals
- Understand reasons for SELL signals

---

## Troubleshooting

### Issue 1: No Signals Generated

**Possible Causes**:
- No formulas defined
- Formulas too restrictive
- Insufficient data in database

**Solution**:
1. Check formulas in Custom Signals tab
2. Verify companies have data (update sectors)
3. Lower thresholds temporarily to test

### Issue 2: All Companies Show OTHER

**Possible Causes**:
- Formulas don't match any companies
- Data missing for required metrics

**Solution**:
1. Check formula variables match available metrics
2. Review sample company data
3. Adjust formulas to match data patterns

### Issue 3: Signals Not Updating

**Possible Causes**:
- Excel file not saved
- Sector not updated after formula changes

**Solution**:
1. Update at least one sector sheet
2. Check logs for errors
3. Verify Excel file saved successfully

---

## Example Workflow

### Step-by-Step: Setting Up Signals

**Step 1: Define BUY Signal**
```
1. Open GUI
2. Go to Custom Signals tab
3. Click "New Signal"
4. Name: "Strong Growth"
5. Formula: sales_yoy_percent > 15 and eps_yoy_percent > 10
6. Description: "High growth companies"
7. Enabled: ✅
8. Priority: 1
9. Save
```

**Step 2: Define SELL Signal**
```
1. Click "New Signal"
2. Name: "Declining"
3. Formula: sales_yoy_percent < 0 or eps_yoy_percent < -5
4. Description: "Negative trends"
5. Enabled: ✅
6. Priority: 2
7. Save
```

**Step 3: Configure Settings**
```
1. Go to Settings → Signal Settings
2. Set Quarters to Evaluate: 2
3. Save Settings
```

**Step 4: Generate Signals**
```
1. Go to Sector Updates tab
2. Select any sector
3. Click "Update Sector"
4. Wait for completion
```

**Step 5: View Results**
```
1. Open MYBINIYOGEXCEL.xlsm
2. Navigate to ALL SIGNALS sheet
3. Review companies by signal type
4. Filter/sort as needed
```

---

## Version Information

**Feature Added**: Version 2.4.0  
**Date**: November 8, 2025  
**Status**: Fully Functional  
**Dependencies**: signal_evaluator.py, settings_manager.py  

---

## Summary

The ALL SIGNALS feature provides:

📊 **Automatic signal generation** for all companies  
🎯 **Custom formula-based** evaluation  
⚙️ **Configurable** quarters and criteria  
📈 **Actionable insights** with BUY/SELL/HOLD signals  
📋 **Comprehensive view** in one Excel sheet  

**Access**: Automatically updated when you update any sector sheet  
**Configuration**: GUI → Settings → Signal Settings  
**Formulas**: GUI → Custom Signals tab  
**Results**: Excel → ALL SIGNALS sheet  

---

**Your personal stock screening system, powered by custom formulas!**

