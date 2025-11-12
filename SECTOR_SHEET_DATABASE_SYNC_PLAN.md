# Sector Sheet Database Sync - Comprehensive Implementation Plan

## Executive Summary

This plan outlines how to sync sector sheets with database while maintaining the exact current sheet format. The goal is to create database views/tables that match the sector sheet structure perfectly, enabling easy Power Query connections.

## Current Sector Sheet Structure Analysis

### Sheet Layout (As Currently Used)

```
Row 1: [Company] [Sector Name Stocks] (merged across columns)
Row 2: [Empty] [Dec-21] [Mar-22] [Jun-22] [Sep-22] [Dec-22] ... (Quarter headers starting from B2)
Row 3: [Company Name] [Sales Q1] [Sales Q2] [Sales Q3] [Sales Q4] ... (Data row 1)
Row 4: [Sales Growth(YoY) %] [YoY% Q1] [YoY% Q2] [YoY% Q3] [YoY% Q4] ... (Data row 2)
Row 5: [Sales Growth(QoQ) %] [QoQ% Q1] [QoQ% Q2] [QoQ% Q3] [QoQ% Q4] ... (Data row 3)
Row 6: [Expenses] [Exp Q1] [Exp Q2] [Exp Q3] [Exp Q4] ... (Data row 4)
Row 7: [Operating Profit] [OP Q1] [OP Q2] [OP Q3] [OP Q4] ... (Data row 5)
Row 8: [OPM %] [OPM% Q1] [OPM% Q2] [OPM% Q3] [OPM% Q4] ... (Data row 6)
Row 9: [Other Income] [OI Q1] [OI Q2] [OI Q3] [OI Q4] ... (Data row 7)
Row 10: [Interest] [Int Q1] [Int Q2] [Int Q3] [Int Q4] ... (Data row 8)
Row 11: [Depreciation] [Dep Q1] [Dep Q2] [Dep Q3] [Dep Q4] ... (Data row 9)
Row 12: [Profit before tax] [PBT Q1] [PBT Q2] [PBT Q3] [PBT Q4] ... (Data row 10)
Row 13: [Tax %] [Tax% Q1] [Tax% Q2] [Tax% Q3] [Tax% Q4] ... (Data row 11)
Row 14: [Net Profit] [NP Q1] [NP Q2] [NP Q3] [NP Q4] ... (Data row 12)
Row 15: [EPS in Rs] [EPS Q1] [EPS Q2] [EPS Q3] [EPS Q4] ... (Data row 13)
Row 16: [EPS Growth(YoY) %] [EPS YoY% Q1] [EPS YoY% Q2] [EPS YoY% Q3] [EPS YoY% Q4] ... (Data row 14)
Row 17: [EPS Growth(QoQ) %] [EPS QoQ% Q1] [EPS QoQ% Q2] [EPS QoQ% Q3] [EPS QoQ% Q4] ... (Data row 15)
```

### Key Characteristics

1. **Row-Based Metrics**: Each metric is a row (not column)
2. **Column-Based Quarters**: Each quarter is a column (B, C, D, etc.)
3. **Company Block**: 15 rows per company (1 company name + 14 metric rows)
4. **Quarter Headers**: In Row 2, starting from Column B
5. **Column A**: Contains company name and all metric names
6. **Columns B+**: Contains quarter values

## Database Design Strategy

### Current Database Schema (Long Format)
```sql
quarterly_data:
- ticker, company_name, sector, quarter, metric_name, metric_value, scrape_timestamp
```

**Problem**: Long format is normalized, but sheets need pivoted format (metrics as rows, quarters as columns).

### Solution: Create Pivoted Views for Sector Sheets

We'll create database views that pivot the data to match the exact sheet structure.

## Proposed Database Views

### View 1: `view_sector_company_pivoted`

**Purpose**: Pivot data for a single company in sector sheet format

**Structure**:
```
Columns: ticker, company_name, sector, metric_row, quarter_1, quarter_2, quarter_3, ..., quarter_N
Where metric_row = 0 (Company name), 1 (Sales), 2 (Sales Growth YoY %), etc.
```

**SQL Approach**:
```sql
CREATE VIEW view_sector_company_pivoted AS
SELECT 
    ticker,
    company_name,
    sector,
    CASE metric_name
        WHEN 'Sales' THEN 1
        WHEN 'Sales Growth(YoY) %' THEN 2
        WHEN 'Sales Growth(QoQ) %' THEN 3
        WHEN 'Expenses' THEN 4
        WHEN 'Operating Profit' THEN 5
        WHEN 'OPM %' THEN 6
        WHEN 'Other Income' THEN 7
        WHEN 'Interest' THEN 8
        WHEN 'Depreciation' THEN 9
        WHEN 'Profit before tax' THEN 10
        WHEN 'Tax %' THEN 11
        WHEN 'Net Profit' THEN 12
        WHEN 'EPS in Rs' THEN 13
        WHEN 'EPS Growth(YoY) %' THEN 14
        WHEN 'EPS Growth(QoQ) %' THEN 15
    END AS metric_row,
    metric_name,
    quarter,
    metric_value
FROM quarterly_data
ORDER BY ticker, metric_row, quarter
```

### View 2: `view_sector_pivoted_matrix` (Better Approach)

**Purpose**: Dynamic pivot that creates one row per metric, with quarters as columns

**Challenge**: SQLite doesn't support dynamic pivots easily. We'll use a different approach:

**Option A: Static Pivot (Limited Quarters)**
```sql
-- This works for known quarters but not dynamic
SELECT 
    ticker,
    company_name,
    metric_name,
    MAX(CASE WHEN quarter = 'Sep-22' THEN metric_value END) AS 'Sep-22',
    MAX(CASE WHEN quarter = 'Dec-22' THEN metric_value END) AS 'Dec-22',
    MAX(CASE WHEN quarter = 'Mar-23' THEN metric_value END) AS 'Mar-23',
    ...
FROM quarterly_data
GROUP BY ticker, metric_name
```

**Option B: Power Query Pivot (Recommended)**
- Use Power Query's Pivot feature in Excel
- Query long format from database
- Pivot in Power Query (dynamic, handles any number of quarters)

**Option C: Hybrid Approach**
- Create view that provides data in "unpivoted" format
- Power Query handles the pivot transformation
- Most flexible and maintainable

## Recommended Approach: Power Query with Pivot Transformation

### Why This Approach?

1. **Maintains Sheet Format**: Power Query can transform data to exact sheet layout
2. **Dynamic Quarters**: Automatically handles new quarters
3. **Easy Updates**: Just refresh Power Query
4. **No Schema Changes**: Database stays in normalized format

### Data Flow

```
Database (Normalized) 
    ↓
Power Query (Get Data)
    ↓
Power Query Transform (Filter by Sector, Pivot Quarters)
    ↓
Excel Sheet (Matches Current Format)
```

## Detailed Implementation Plan

### Phase 1: Database View for Sector Data

#### Task 1.1: Create Sector-Specific Query View

**File**: `database_handler.py` - Extend `create_views()` method

**View**: `view_sector_data_unpivoted`
```sql
CREATE VIEW view_sector_data_unpivoted AS
SELECT 
    ticker,
    company_name,
    sector,
    quarter,
    metric_name,
    metric_value,
    scrape_timestamp,
    CASE metric_name
        WHEN 'Sales' THEN 1
        WHEN 'Sales Growth(YoY) %' THEN 2
        WHEN 'Sales Growth(QoQ) %' THEN 3
        WHEN 'Expenses' THEN 4
        WHEN 'Operating Profit' THEN 5
        WHEN 'OPM %' THEN 6
        WHEN 'Other Income' THEN 7
        WHEN 'Interest' THEN 8
        WHEN 'Depreciation' THEN 9
        WHEN 'Profit before tax' THEN 10
        WHEN 'Tax %' THEN 11
        WHEN 'Net Profit' THEN 12
        WHEN 'EPS in Rs' THEN 13
        WHEN 'EPS Growth(YoY) %' THEN 14
        WHEN 'EPS Growth(QoQ) %' THEN 15
        ELSE 99
    END AS metric_row_order
FROM quarterly_data
WHERE sector IS NOT NULL
ORDER BY ticker, metric_row_order, quarter
```

**Purpose**: Provides data in format easy for Power Query to pivot

### Phase 2: Power Query Connection Setup

#### Task 2.1: Create Power Query Template for Sector Sheets

**Steps for Each Sector Sheet:**

1. **Connect to Database**:
   - Data → Get Data → From Other Sources → From ODBC
   - Select DSN: `ScreenerData`
   - Or use SQL query directly

2. **SQL Query for Sector Sheet**:
```sql
SELECT 
    ticker,
    company_name,
    quarter,
    metric_name,
    metric_value,
    CASE metric_name
        WHEN 'Sales' THEN 1
        WHEN 'Sales Growth(YoY) %' THEN 2
        WHEN 'Sales Growth(QoQ) %' THEN 3
        WHEN 'Expenses' THEN 4
        WHEN 'Operating Profit' THEN 5
        WHEN 'OPM %' THEN 6
        WHEN 'Other Income' THEN 7
        WHEN 'Interest' THEN 8
        WHEN 'Depreciation' THEN 9
        WHEN 'Profit before tax' THEN 10
        WHEN 'Tax %' THEN 11
        WHEN 'Net Profit' THEN 12
        WHEN 'EPS in Rs' THEN 13
        WHEN 'EPS Growth(YoY) %' THEN 14
        WHEN 'EPS Growth(QoQ) %' THEN 15
        ELSE 99
    END AS row_order
FROM quarterly_data
WHERE sector = 'IT'  -- Replace with actual sector
ORDER BY ticker, row_order, quarter
```

3. **Power Query Transformations**:
   - **Step 1**: Filter by sector
   - **Step 2**: Group by ticker, company_name, metric_name
   - **Step 3**: Pivot "quarter" column (values = metric_value)
   - **Step 4**: Sort by ticker, row_order
   - **Step 5**: Add calculated column for "Company Name Row" (row_order = 0)
   - **Step 6**: Merge company name with metrics

4. **Load to Sheet**:
   - Configure to match exact sheet format
   - Column A: Metric names + Company name
   - Columns B+: Quarter values

### Phase 3: Alternative - Materialized Pivot Table

If Power Query pivot is too complex, create a materialized pivot table in database:

#### Task 3.1: Create Sector Pivot Table

**Table**: `sector_data_pivoted`

**Structure**:
```sql
CREATE TABLE sector_data_pivoted (
    id INTEGER PRIMARY KEY,
    ticker TEXT,
    company_name TEXT,
    sector TEXT,
    metric_row INTEGER,  -- 0=company, 1=Sales, 2=Sales Growth YoY%, etc.
    metric_name TEXT,
    quarter_values TEXT,  -- JSON string: {"Sep-22": 1000, "Dec-22": 1100, ...}
    updated_at DATETIME
)
```

**Pros**: Pre-pivoted, faster queries
**Cons**: Need to update when new quarters arrive, more complex maintenance

### Phase 4: Scraper Storage Optimization

#### Task 4.1: Ensure Scraper Stores Data Optimally

**Current**: Scraper already stores in normalized format ✅

**Enhancement**: Ensure quarter format is consistent:
- Normalize to "Mon-YY" format (e.g., "Sep-22")
- Store exactly as sheet expects

**File**: `enhanced_screener_scraper.py`
- Already normalizes quarters ✅

### Phase 5: Power Query M Code Templates

#### Task 5.1: Create Reusable Power Query Templates

**Power Query M Code** for sector sheet:

```m
let
    Source = Sql.Database("localhost", "screener_data.db"),
    quarterly_data = Source{[Schema="",Item="quarterly_data"]}[Data],
    
    // Filter by sector
    filtered = Table.SelectRows(quarterly_data, each [sector] = "IT"),
    
    // Add row order
    addedRowOrder = Table.AddColumn(filtered, "row_order", each 
        if [metric_name] = "Sales" then 1
        else if [metric_name] = "Sales Growth(YoY) %" then 2
        else if [metric_name] = "Sales Growth(QoQ) %" then 3
        // ... continue for all metrics
        else 99),
    
    // Group by ticker and metric
    grouped = Table.Group(addedRowOrder, {"ticker", "company_name", "metric_name", "row_order"}, 
        {{"QuarterData", each Table.SelectColumns(_, {"quarter", "metric_value"})}}),
    
    // Pivot quarters
    pivoted = Table.TransformColumns(grouped, {{"QuarterData", each Table.ToColumns(_)}}),
    
    // Sort and format
    sorted = Table.Sort(pivoted, {{"ticker", Order.Ascending}, {"row_order", Order.Ascending}})
in
    sorted
```

**Note**: This is complex. Simpler approach below.

### Recommended Simplified Approach

## Final Recommended Solution

### Database Side:

1. **Keep Current Schema**: Normalized format works fine ✅
2. **Create Helper View**: `view_sector_data_unpivoted` (with row_order)
3. **Add Quarter List View**: `view_distinct_quarters` for dynamic column creation

### Power Query Side:

**Simple Query + Transform Approach**:

1. **Query**: Get all data for sector (simple SELECT)
2. **Transform in Power Query**:
   - Filter by sector (parameterized)
   - Pivot "quarter" column → columns
   - Group by ticker + metric_name → rows
   - Sort by ticker, then by metric order

3. **Load**:
   - Column A: Combined ticker/metric (or separate columns)
   - Columns B+: Quarter values

### Excel Sheet Setup:

1. **Row 1**: Keep as-is (Company header + Sector name)
2. **Row 2**: Power Query will populate quarter headers dynamically
3. **Row 3+**: Power Query will populate company blocks

**Key**: Power Query can create the exact row structure needed!

## Implementation Tasks

### Task 1: Extend Database Views

**File**: `database_handler.py`

Add new methods:
- `create_sector_views()`: Creates sector-specific views
- `view_sector_data_unpivoted`: Unpivoted data with row order
- `view_distinct_quarters`: List of all quarters (for header generation)

### Task 2: Create Power Query M Template

**File**: `excel_frontend/power_query_sector_template.m`

Create Power Query M code template that:
- Connects to database
- Filters by sector (parameterized)
- Transforms to match sheet format
- Can be copied/pasted for each sector sheet

### Task 3: Create Setup Guide

**File**: `SECTOR_SHEET_POWER_QUERY_SETUP.md`

Step-by-step guide:
1. How to create Power Query connection
2. How to use the M template
3. How to configure for each sector
4. How to set up auto-refresh

### Task 4: Test End-to-End

1. Scrape data → Database
2. Create Power Query connection
3. Verify sheet populates correctly
4. Test refresh functionality

## Data Mapping

### Metric Row Order (Matches VBA)

```python
METRIC_ROW_MAPPING = {
    "Company Name": 0,  # Special row
    "Sales": 1,
    "Sales Growth(YoY) %": 2,
    "Sales Growth(QoQ) %": 3,
    "Expenses": 4,
    "Operating Profit": 5,
    "OPM %": 6,
    "Other Income": 7,
    "Interest": 8,
    "Depreciation": 9,
    "Profit before tax": 10,
    "Tax %": 11,
    "Net Profit": 12,
    "EPS in Rs": 13,
    "EPS Growth(YoY) %": 14,
    "EPS Growth(QoQ) %": 15
}
```

### Quarter Format Mapping

**Database stores**: "Sep-22", "Dec-22", etc. (normalized)
**Sheet expects**: "Sep-22", "Dec-22", etc. (same format) ✅

**Note**: Ensure scraper normalizes quarters correctly (already done ✅)

## Power Query Transformation Steps

### Step 1: Get Data
```sql
SELECT * FROM view_sector_data_unpivoted 
WHERE sector = 'IT'
ORDER BY ticker, metric_row_order, quarter
```

### Step 2: Group by Company
- Group rows by `ticker`, `company_name`, `metric_name`
- This creates one row per metric per company

### Step 3: Pivot Quarters
- Pivot the `quarter` column
- Values: `metric_value`
- Creates dynamic columns for each quarter

### Step 4: Format Output
- Column A: Create combined column with company name (row 0) and metrics (rows 1-15)
- Sort by ticker, then by metric_row_order

### Step 5: Load to Sheet
- Load starting from Row 3 (Row 1 = header, Row 2 = quarter headers)
- Match exact format

## Challenges and Solutions

### Challenge 1: Dynamic Quarter Columns

**Problem**: New quarters appear, need new columns

**Solution**: 
- Power Query automatically creates columns when pivoting
- Quarter headers in Row 2 will be auto-populated
- Sheet format maintained

### Challenge 2: Company Name in Row 0

**Problem**: Company name needs to be in same column as metrics

**Solution**:
- Create special row in query with company name
- metric_row_order = 0 for company name
- Power Query includes it in output

### Challenge 3: Multiple Companies in Same Sheet

**Problem**: One sheet has multiple companies

**Solution**:
- Power Query groups by ticker
- Each company gets 15 rows (1 company + 14 metrics)
- All companies for sector in one query result

### Challenge 4: Quarter Header Row (Row 2)

**Problem**: Quarter headers need to be in Row 2

**Solution**:
- Create separate Power Query for quarter headers only
- Or use Excel formula to extract from pivoted table
- Or manually set once (quarters don't change often)

## Alternative: Simpler Two-Query Approach

### Query 1: Quarter Headers
```sql
SELECT DISTINCT quarter 
FROM quarterly_data 
WHERE sector = 'IT'
ORDER BY quarter
```
Load to Row 2, starting from Column B

### Query 2: Company Data (Pivoted)
Use Power Query pivot transformation
Load to Row 3+, Column A = metric names, Columns B+ = quarter values

## Testing Strategy

### Test 1: Database View Creation
- Verify `view_sector_data_unpivoted` created
- Query view and verify structure
- Check row_order values correct

### Test 2: Power Query Connection
- Connect to database
- Filter by sector
- Verify data retrieved

### Test 3: Power Query Pivot
- Perform pivot transformation
- Verify quarters become columns
- Verify metrics remain rows

### Test 4: Sheet Format Match
- Load to Excel sheet
- Verify format matches current structure
- Verify all companies appear
- Verify all metrics appear

### Test 5: Auto-Refresh
- Update database
- Refresh Power Query
- Verify sheet updates

## Success Criteria

1. ✅ Sheet format matches exactly (Row 1 header, Row 2 quarters, Row 3+ data)
2. ✅ Column A contains company names and metrics
3. ✅ Columns B+ contain quarter values
4. ✅ All 15 metrics per company
5. ✅ Multiple companies in same sheet
6. ✅ Auto-refresh works
7. ✅ New quarters automatically create new columns

## Implementation Order

1. **First**: Extend database views (create `view_sector_data_unpivoted`)
2. **Second**: Test database query returns correct structure
3. **Third**: Create Power Query M template
4. **Fourth**: Test Power Query transformation
5. **Fifth**: Connect to actual sector sheet
6. **Sixth**: Verify format matches exactly
7. **Seventh**: Set up auto-refresh
8. **Eighth**: Test end-to-end flow

## Risk Mitigation

- **Power Query Pivot Complexity**: Have fallback to static pivot view
- **Quarter Format Mismatch**: Ensure normalization is consistent
- **Performance**: Index database properly (already done ✅)
- **Format Drift**: Document exact format requirements

## Next Steps

1. Review and approve this plan
2. Implement database view extensions
3. Create Power Query template
4. Test with one sector sheet
5. Roll out to all sector sheets

