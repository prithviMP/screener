# Banking Metrics Support - Quick Summary

## ✅ What's New

The system now supports **Banking & Financial Institution-specific metrics**!

---

## 3 New Banking Metrics Added

### 1. Financing Profit
- Equivalent to "Operating Profit" for banks
- Formula: Revenue - Interest - Expenses

### 2. Financing Margin %  
- Equivalent to "OPM %" for banks
- Formula: (Financing Profit / Revenue) × 100

### 3. Gross NPA %
- Gross Non-Performing Assets percentage
- Key indicator for banking sector health

---

## Total Metrics Now: 18

**General Metrics (15)**:
- Sales, Sales Growth (YoY/QoQ)
- Expenses
- Operating Profit, OPM %
- Other Income, Interest, Depreciation
- Profit before tax, Tax %
- Net Profit
- EPS, EPS Growth (YoY/QoQ)

**Banking Metrics (3)**:
- Financing Profit
- Financing Margin %
- Gross NPA %

---

## How to Use

### Step 1: Open GUI

```powershell
cd D:\prithvi-work-22025\screener
.\Launch_Modern_GUI.bat
```

### Step 2: Configure Metrics

1. Go to **Settings** tab
2. Click **Visible Metrics** sub-tab
3. You'll now see 18 metrics (including 3 banking metrics)

### Step 3: Enable Banking Metrics

For banks, enable:
- ✅ Sales Growth (YoY/QoQ)
- ✅ **Financing Profit**
- ✅ **Financing Margin %**
- ✅ EPS & EPS Growth
- ✅ **Gross NPA %**

Disable:
- ❌ Operating Profit
- ❌ OPM %

### Step 4: Save

Click **Save Metrics Configuration**

---

## Example: Banking Sector

Your data will now show:

```
Sep 2022  Dec 2022  Mar 2023  ...

Revenue: 40,930   45,002    47,548
Interest: 18,311  20,505    22,606
Expenses: 15,915  16,682    17,770
Financing Profit: 6,704    7,815     7,172
Financing Margin %: 16%    17%       15%
...
Gross NPA %: [data]
```

---

## Key Points

### For Banks:
Use **Financing Profit** & **Financing Margin %**  
(Not Operating Profit & OPM %)

### For Regular Companies:
Use **Operating Profit** & **OPM %**  
(Not Financing metrics)

### Mixed Portfolio:
You can enable both sets if needed  
(One will be 0 for banks, other 0 for companies)

---

## Changes Made

### 1. settings_manager.py
- Added 3 new metrics to configuration
- Default: All disabled (user chooses what to enable)

### 2. database_handler.py
- Added database mapping for new metrics
- Stores: `financing_profit`, `financing_margin_percent`, `gross_npa_percent`

### 3. enhanced_screener_scraper.py
- Updated dataclass with 3 new fields
- Added scraping logic for banking metrics
- Falls back to 0.0 if not present on Screener.in

### 4. sector_updater_modern_gui.py
- GUI now shows all 18 metrics
- Banking metrics appear in Visible Metrics tab

---

## Benefits

✅ **Sector-appropriate** - Banks get banking metrics  
✅ **Flexible** - Enable only what you need  
✅ **Complete** - All 18 metrics available  
✅ **Easy to configure** - Just checkboxes in GUI  

---

## Example Configurations

### Banking Focus (8 metrics)
- Sales Growth (YoY/QoQ)
- Financing Profit
- Financing Margin %
- Interest
- EPS & EPS Growth
- Gross NPA %

### Company Focus (5 metrics - default)
- Sales Growth (YoY/QoQ)
- EPS in Rs
- EPS Growth (YoY/QoQ)

### Complete View (18 metrics)
- Enable all metrics
- Comprehensive financial picture

---

## Where Are These Metrics?

**In GUI**: Settings → Visible Metrics → Scroll down to see:
- Financing Profit
- Financing Margin %
- Gross NPA %

**In Excel**: After enabling and saving, these appear in sector sheets when you add/update banks

---

## Documentation

Complete guide: `BANKING_METRICS_SUPPORT.md`

---

**Status**: ✅ Fully Implemented  
**Version**: 2.3.0  
**Total Metrics**: 18  

**The Modern GUI is now launching with banking metrics support!**

