# Banking & Financial Sector Metrics Support

## Overview

The system now supports **Banking and Financial Institution-specific metrics** alongside regular corporate metrics.

---

## Banking-Specific Metrics

### 1. Financing Profit
- **Purpose**: Equivalent to Operating Profit for banks
- **Calculation**: Revenue - Interest - Expenses
- **Use Case**: Banks and financial institutions

### 2. Financing Margin %
- **Purpose**: Equivalent to OPM (Operating Profit Margin) % for banks
- **Calculation**: (Financing Profit / Revenue) × 100
- **Use Case**: Banks and financial institutions

### 3. Gross NPA %
- **Purpose**: Gross Non-Performing Assets percentage
- **Calculation**: (Gross NPA / Gross Advances) × 100
- **Use Case**: Banks only
- **Importance**: Key indicator of asset quality

---

## Complete Metrics List (18 Total)

### General Metrics (15)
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

### Banking-Specific Metrics (3)
16. **Financing Profit**
17. **Financing Margin %**
18. **Gross NPA %**

---

## When to Use Banking Metrics

### For Banks
Enable:
- Financing Profit (instead of Operating Profit)
- Financing Margin % (instead of OPM %)
- Gross NPA %
- Standard metrics (Sales Growth, EPS, etc.)

### For Regular Companies
Enable:
- Operating Profit
- OPM %
- Standard metrics

---

## Example: Banking Sector Configuration

### Step 1: Open Visible Metrics Settings

1. GUI → Settings → Visible Metrics

### Step 2: Enable Banking Metrics

Check these for banks:
- ✅ Sales Growth(YoY) %
- ✅ Sales Growth(QoQ) %
- ✅ **Financing Profit**
- ✅ **Financing Margin %**
- ✅ EPS in Rs
- ✅ EPS Growth(YoY) %
- ✅ EPS Growth(QoQ) %
- ✅ **Gross NPA %**

Uncheck:
- ❌ Operating Profit
- ❌ OPM %

### Step 3: Save Configuration

Click **Save Metrics Configuration**

---

## Data Structure Example (Bank)

From your example (Banking sector):

```
Quarter: Sep 2022

Revenue: 40,930
Interest: 18,311
Expenses: 15,915
Financing Profit: 6,704
Financing Margin %: 16%
Other Income: 8,252
Depreciation: 0
Profit before tax: 14,956
Tax %: 25%
Net Profit: 11,163
EPS in Rs: 9.99
Gross NPA %: [To be scraped]
```

---

## How System Handles This

### 1. Scraping (enhanced_screener_scraper.py)
- Recognizes "Financing Profit" in scraper
- Recognizes "Financing Margin %" in scraper
- Recognizes "Gross NPA %" in scraper
- Stores all 18 metrics in database

### 2. Database (database_handler.py)
- Stores metrics with keys:
  - `financing_profit`
  - `financing_margin_percent`
  - `gross_npa_percent`

### 3. Excel Output (trigger_scraping.py)
- Only writes visible metrics
- If Financing Profit enabled → appears in sheet
- If OPM % disabled → doesn't appear in sheet

---

## Technical Implementation

### Files Modified

1. **settings_manager.py**
   - Added 3 new metrics to default configuration
   - Total metrics: 15 → 18

2. **database_handler.py**
   - Added metric_mapping for new fields
   - `"Financing Profit": ("financing_profit", "List[float]")`
   - `"Financing Margin %": ("financing_margin_percent", "List[float]")`
   - `"Gross NPA %": ("gross_npa_percent", "List[float]")`

3. **enhanced_screener_scraper.py**
   - Updated EnhancedQuarterlyData dataclass
   - Added 3 new fields
   - Added parsing logic for banking metrics
   - Falls back to 0.0 if not present

4. **sector_updater_modern_gui.py**
   - Updated reset defaults to include new metrics
   - GUI automatically shows all 18 metrics

---

## Usage Scenarios

### Scenario 1: Mixed Portfolio (Banks + Companies)

**Option A: Show Both**
- Enable both OPM % and Financing Margin %
- Excel shows both (one will be 0 for banks, other 0 for companies)

**Option B: Per-Sector Configuration** (Future)
- Different metrics for different sectors
- Not yet implemented

### Scenario 2: Banks Only

Enable:
- Sales Growth (YoY/QoQ)
- **Financing Profit**
- **Financing Margin %**
- EPS & EPS Growth
- **Gross NPA %**

Result: Bank-focused view with 8 metrics

### Scenario 3: Companies Only

Keep defaults:
- Sales Growth (YoY/QoQ)
- EPS in Rs
- EPS Growth (YoY/QoQ)

Result: 5 key metrics, no banking metrics

---

## Data Availability

### Financing Profit & Financing Margin %
- **Source**: Screener.in (if available)
- **Fallback**: 0.0 if not present
- **Calculation**: Can be calculated from Revenue, Interest, Expenses

### Gross NPA %
- **Source**: Screener.in (if available)
- **Fallback**: 0.0 if not present
- **Note**: Only available for banks

---

## Benefits

✅ **Sector-appropriate metrics** - Banks get banking metrics  
✅ **Flexible configuration** - Enable what you need  
✅ **Single system** - Handle both banks and companies  
✅ **Data completeness** - All 18 metrics available  

---

## Example Configuration Files

### For Banking Sector

```json
{
  "Sales": false,
  "Sales Growth(YoY) %": true,
  "Sales Growth(QoQ) %": true,
  "Expenses": false,
  "Operating Profit": false,
  "OPM %": false,
  "Financing Profit": true,
  "Financing Margin %": true,
  "Other Income": false,
  "Interest": true,
  "Depreciation": false,
  "Profit before tax": false,
  "Tax %": false,
  "Net Profit": false,
  "EPS in Rs": true,
  "EPS Growth(YoY) %": true,
  "EPS Growth(QoQ) %": true,
  "Gross NPA %": true
}
```

**Result**: 8 metrics focused on banking analysis

---

## Notes

1. **Mutual Exclusivity**: For banks, either use:
   - Operating Profit + OPM %, OR
   - Financing Profit + Financing Margin %
   
   Both can be enabled, but typically only one set will have data.

2. **Default Configuration**: All new metrics default to **disabled**
   - Financing Profit: ❌
   - Financing Margin %: ❌
   - Gross NPA %: ❌

3. **Backward Compatibility**: Existing configurations continue to work
   - New metrics added automatically
   - Set to disabled by default

---

## Version Information

**Feature Added**: Version 2.3.0  
**Date**: November 8, 2025  
**Total Metrics**: 18 (15 general + 3 banking)  
**Status**: Fully Functional  

---

## Summary

The system now supports **18 financial metrics** including 3 banking-specific metrics:

📊 **For Banks**:
- Financing Profit
- Financing Margin %
- Gross NPA %

📊 **For Companies**:
- Operating Profit
- OPM %
- All standard metrics

**Configure through**: Settings → Visible Metrics in Modern GUI

