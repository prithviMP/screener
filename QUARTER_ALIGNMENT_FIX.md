# Quarter Alignment Fix

## ✅ Issue Fixed

**Problem**: Data was misaligned in Excel sheets - under "Dec-21" column, metric names or wrong data appeared instead of actual values.

**Root Cause**: The code was writing data sequentially starting from column C without matching quarter headers. If the first quarter in data was "Mar-22" but the Excel header was "Dec-21", data would be written to the wrong column.

---

## Solution Implemented

### 1. Quarter Normalization
- Added `_normalize_quarter_label()` function to normalize quarter formats
- Handles various formats: "Dec-21", "Dec 2021", "Dec 21", etc.
- Converts all to standard format: "Dec-21"

### 2. Quarter Column Mapping
- Added `_get_quarter_column_mapping()` function
- Reads quarter headers from row 2 of Excel sheet
- Creates mapping: normalized quarter → Excel column letter
- Example: `{'Dec-21': 'C', 'Mar-22': 'D', 'Jun-22': 'E'}`

### 3. Column Utilities
- Added `_col_num_to_letter()` - converts column number to letter (supports AA, AB, etc.)
- Added `_col_letter_to_num()` - converts column letter to number

### 4. Smart Data Writing
- Before writing data, reads existing quarter headers
- Normalizes both Excel headers and data quarters
- Matches quarters and writes to correct columns
- Creates missing headers if needed

---

## How It Works

### Before (Broken)
```
Excel Headers: Dec-21 | Mar-22 | Jun-22 | ...
Data Quarters: [Mar-22, Jun-22, Sep-22]

Code writes:
- Mar-22 data → Column C (labeled Dec-21) ❌ WRONG!
- Jun-22 data → Column D (labeled Mar-22) ❌ WRONG!
```

### After (Fixed)
```
Excel Headers: Dec-21 | Mar-22 | Jun-22 | ...
Data Quarters: [Mar-22, Jun-22, Sep-22]

Code:
1. Reads headers: {'Dec-21': 'C', 'Mar-22': 'D', 'Jun-22': 'E'}
2. Normalizes data quarters: ['Mar-22', 'Jun-22', 'Sep-22']
3. Matches and writes:
   - Mar-22 data → Column D (labeled Mar-22) ✅ CORRECT!
   - Jun-22 data → Column E (labeled Jun-22) ✅ CORRECT!
   - Sep-22 data → Creates new header in Column F ✅ CORRECT!
```

---

## Technical Details

### Quarter Normalization
```python
"Dec-21" → "Dec-21"
"Dec 2021" → "Dec-21"
"Dec 21" → "Dec-21"
"December 2021" → "Dec-21"
```

### Column Mapping Example
```python
# Excel Sheet Row 2:
# C2: "Dec-21", D2: "Mar-22", E2: "Jun-22"

quarter_column_map = {
    'Dec-21': 'C',
    'Mar-22': 'D',
    'Jun-22': 'E'
}
```

### Data Writing Logic
```python
for quarter in quarters:
    normalized = _normalize_quarter_label(quarter)  # "Mar-22"
    col_letter = quarter_column_map.get(normalized)  # "D"
    if col_letter:
        ws.range(f'{col_letter}{row}').value = value  # Write to column D
```

---

## Benefits

✅ **Correct Alignment**: Data always goes to the correct column  
✅ **Flexible Formats**: Handles various quarter label formats  
✅ **Auto-Creates Headers**: Adds missing quarter headers automatically  
✅ **Backward Compatible**: Works with existing sheets  
✅ **Supports Many Columns**: Handles columns beyond Z (AA, AB, etc.)  

---

## Testing

To verify the fix:

1. **Update a sector sheet:**
   ```python
   from trigger_scraping import update_sector_sheet_direct
   update_sector_sheet_direct("Cigarettes & Tobacco")
   ```

2. **Check Excel sheet:**
   - Verify data appears under correct quarter columns
   - Verify "Dec-21" column has actual data (not metric names)
   - Verify all quarters are aligned correctly

---

## Files Modified

- `screener/trigger_scraping.py`
  - Added `_normalize_quarter_label()`
  - Added `_col_num_to_letter()`
  - Added `_col_letter_to_num()`
  - Added `_get_quarter_column_mapping()`
  - Updated `update_sector_sheet_direct()` to use column mapping

---

**Status**: ✅ Fixed  
**Date**: January 2025

