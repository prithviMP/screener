# Sector Sheet Database Sync Plan V2 - Incremental Updates

## Critical Requirements

1. **Multiple Companies**: Companies added below each other (TCS at row 3, WIPRO at row 19, etc.)
2. **Monthly Updates**: New quarter data from Screener.in each month
3. **Incremental Updates**: Update existing data, don't replace entire sheet
4. **New Quarters**: Add new quarter columns when new quarters appear
5. **Seamless Sync**: No hassle, automatic updates

## Current Sheet Structure (Multiple Companies)

```
Row 1: [Company] [Sector Name Stocks]
Row 2: [Empty] [Dec-21] [Mar-22] [Jun-22] [Sep-22] [Dec-22] [Mar-23] ... (Quarter headers)
Row 3: [TCS] [Sales Q1] [Sales Q2] [Sales Q3] [Sales Q4] ... (Company 1 - Row 1)
Row 4: [Sales] [Q1 Value] [Q2 Value] [Q3 Value] [Q4 Value] ... (Company 1 - Row 2)
Row 5: [Sales Growth(YoY) %] [Q1 Value] [Q2 Value] ... (Company 1 - Row 3)
...
Row 18: [EPS Growth(QoQ) %] [Q1 Value] ... (Company 1 - Row 16, last metric)
Row 19: [WIPRO] [Sales Q1] [Sales Q2] ... (Company 2 - Row 1)
Row 20: [Sales] [Q1 Value] [Q2 Value] ... (Company 2 - Row 2)
...
Row 34: [EPS Growth(QoQ) %] [Q1 Value] ... (Company 2 - Row 16)
Row 35: [INFY] [Sales Q1] ... (Company 3 - Row 1)
...
```

**Key Pattern**: Each company uses 16 rows (1 company name + 15 metrics)

## Problem with Simple Power Query Approach

**Power Query Limitation**: 
- Power Query typically REPLACES entire table on refresh
- Cannot easily do incremental updates
- Would overwrite existing companies
- Would lose manual formatting

## Solution: Hybrid Approach - Power Query + Smart Update Logic

### Strategy: Two-Tier System

1. **Power Query for Initial Load** (Optional, for new sheets)
2. **VBA/Database Query for Incremental Updates** (Primary method)

## Recommended Approach: VBA Database Query with Incremental Updates

### Why VBA Instead of Pure Power Query?

1. **Incremental Updates**: VBA can update specific cells, not replace entire range
2. **Preserve Formatting**: Existing formatting stays intact
3. **Dynamic Columns**: Can add new quarter columns dynamically
4. **Multiple Companies**: Can append new companies below existing ones
5. **Smart Merging**: Can merge new data with existing data

## Implementation Architecture

### Data Flow

```
Screener.in Scraping → Database (INSERT/UPDATE)
    ↓
Monthly Update Trigger
    ↓
VBA Function: UpdateSectorSheetFromDatabase()
    ↓
1. Query database for sector data
2. Find existing companies in sheet
3. For each company:
   - Update existing quarter columns
   - Add new quarter columns if needed
   - Update metric values
4. Add new companies below existing ones
```

## Detailed Implementation Plan

### Phase 1: Database Structure (No Changes Needed)

Current database structure is perfect:
- Normalized format: `(ticker, quarter, metric_name, metric_value)`
- Supports incremental updates ✅
- Historical tracking with `scrape_timestamp` ✅

### Phase 2: Database Query Functions for VBA

#### Task 2.1: Create Helper Queries

**File**: `database_handler.py` - Add new methods

**Method 1**: `get_sector_companies_pivoted(sector)`
- Returns data structured for easy sheet update
- One row per metric per company
- Quarters as JSON or separate columns

**Method 2**: `get_company_latest_data(ticker)`
- Gets latest data for a company
- Sorted by quarter
- Includes all metrics

**Method 3**: `get_sector_quarters(sector)`
- Returns distinct quarters for a sector
- For checking if new quarters need columns

### Phase 3: VBA Database Connection Module

#### Task 3.1: Create VBA Database Query Module

**File**: `screener/VBA_Modules/DatabaseQueries.bas` (New)

**Purpose**: Connect to SQLite database from VBA and query data

**Options**:
- **Option A**: ADO/DAO connection (requires SQLite ODBC driver)
- **Option B**: CSV export approach (database → CSV → VBA reads)
- **Option C**: Python script bridge (VBA calls Python, Python queries DB, returns JSON)

**Recommended: Option C (Python Bridge)**

Why:
- Works without ODBC driver setup
- More flexible
- Can use existing Python code
- JSON is easy to parse in VBA

### Phase 4: VBA Incremental Update Function

#### Task 4.1: Core Update Function

**File**: `screener/VBA_Modules/PopulateSectorFromDatabase.bas` (New)

**Function**: `UpdateSectorSheetFromDatabase(sector As String)`

**Logic**:
```
1. Query database for all companies in sector
2. Get distinct quarters from database
3. For each company:
   a. Find company's start row in sheet (or create if new)
   b. For each quarter:
      - Find quarter column in sheet (or create if new)
      - Update metric values in correct cells
4. Ensure all quarter headers exist in Row 2
5. Preserve existing formatting
```

#### Task 4.2: Helper Functions

**Function**: `GetCompanyStartRow(ws, ticker)`
- Searches sheet for company name
- Returns row number where company block starts
- Returns 0 if not found (new company)

**Function**: `GetQuarterColumn(ws, quarter)`
- Searches Row 2 for quarter header
- Returns column number
- Returns 0 if not found (new quarter)

**Function**: `EnsureQuarterHeader(ws, quarter)`
- Checks if quarter column exists
- Creates new column if needed
- Inserts header in Row 2

**Function**: `UpdateCompanyBlock(ws, startRow, ticker, companyData)`
- Updates all 16 rows for a company
- Updates existing quarters
- Adds new quarter columns if needed

### Phase 5: Python Bridge for Database Queries

#### Task 5.1: Create Query API Script

**File**: `screener/query_database_api.py` (New)

**Purpose**: Command-line interface for VBA to query database

**Commands**:
```bash
python query_database_api.py --sector IT --format json
python query_database_api.py --ticker TCS --format json
python query_database_api.py --quarters IT --format json
```

**Output**: JSON format that VBA can parse

**JSON Structure**:
```json
{
  "sector": "IT",
  "companies": [
    {
      "ticker": "TCS",
      "company_name": "Tata Consultancy Services",
      "quarters": ["Sep-22", "Dec-22", "Mar-23"],
      "metrics": {
        "Sales": {"Sep-22": 55309.0, "Dec-22": 58329.0, "Mar-23": 59162.0},
        "Sales Growth(YoY) %": {"Sep-22": 0.0, "Dec-22": 5.45, "Mar-23": 6.97},
        ...
      }
    },
    {
      "ticker": "WIPRO",
      ...
    }
  ],
  "all_quarters": ["Sep-22", "Dec-22", "Mar-23", "Jun-23"]
}
```

### Phase 6: Update Process Flow

#### Monthly Update Scenario

**Step 1**: User adds/updates ticker in Config_Tickers
**Step 2**: Python scrapes new data from Screener.in
**Step 3**: Data saved to database (INSERT with new timestamp)
**Step 4**: VBA function triggered: `UpdateSectorSheetFromDatabase(sector)`
**Step 5**: VBA queries database via Python bridge
**Step 6**: VBA compares with existing sheet:
   - Existing companies: Update their data
   - New companies: Add below existing ones
   - Existing quarters: Update values
   - New quarters: Add new columns
**Step 7**: Sheet updated incrementally, formatting preserved

## Database Query Structure for Updates

### Query 1: Get Latest Data for Sector

```sql
SELECT 
    ticker,
    company_name,
    quarter,
    metric_name,
    metric_value
FROM quarterly_data
WHERE sector = 'IT'
AND scrape_timestamp = (
    SELECT MAX(scrape_timestamp) 
    FROM quarterly_data q2 
    WHERE q2.ticker = quarterly_data.ticker 
    AND q2.quarter = quarterly_data.quarter
    AND q2.metric_name = quarterly_data.metric_name
)
ORDER BY ticker, 
    CASE metric_name
        WHEN 'Sales' THEN 1
        WHEN 'Sales Growth(YoY) %' THEN 2
        ...
    END,
    quarter
```

**Purpose**: Get only latest scrape for each ticker/quarter/metric combination

### Query 2: Get Distinct Quarters for Sector

```sql
SELECT DISTINCT quarter
FROM quarterly_data
WHERE sector = 'IT'
ORDER BY quarter
```

**Purpose**: Check if new quarters need to be added as columns

## VBA Implementation Details

### UpdateSectorSheetFromDatabase Function

```vba
Public Sub UpdateSectorSheetFromDatabase(ByVal sectorName As String)
    ' 1. Call Python script to query database
    Dim jsonData As String
    jsonData = ExecutePythonQuery("--sector " & sectorName)
    
    ' 2. Parse JSON to get companies and data
    Dim companies As Collection
    Set companies = ParseJSON(jsonData)
    
    ' 3. Get or create sector sheet
    Dim ws As Worksheet
    Set ws = EnsureSectorSheet(sectorName)
    
    ' 4. Get all quarters from database
    Dim dbQuarters As Collection
    Set dbQuarters = GetDistinctQuartersFromDB(sectorName)
    
    ' 5. Ensure all quarter headers exist (create missing ones)
    EnsureQuarterHeaders ws, dbQuarters
    
    ' 6. For each company in database
    Dim company As Object
    For Each company In companies
        Dim ticker As String
        ticker = company("ticker")
        
        ' Find or create company block
        Dim startRow As Long
        startRow = GetOrCreateCompanyBlock(ws, ticker, company("company_name"))
        
        ' Update all metrics and quarters
        UpdateCompanyData ws, startRow, company
    Next company
    
    ' 7. Refresh formatting
    ApplyCompanyFormatting ws
    
    MsgBox "Sector sheet updated successfully!", vbInformation
End Sub
```

### UpdateCompanyData Function

```vba
Private Sub UpdateCompanyData(ws As Worksheet, startRow As Long, companyData As Object)
    Dim metrics As Variant
    metrics = Array("Sales", "Sales Growth(YoY) %", "Sales Growth(QoQ) %", ...)
    
    ' Row 0: Company name (already set in GetOrCreateCompanyBlock)
    
    ' Rows 1-15: Metrics
    Dim i As Long, metric As Variant
    For i = 0 To UBound(metrics)
        metric = metrics(i)
        Dim metricData As Object
        Set metricData = companyData("metrics")(metric)
        
        ' Update each quarter value
        Dim quarter As Variant
        For Each quarter In metricData.Keys
            Dim col As Long
            col = GetQuarterColumn(ws, quarter)
            If col > 0 Then
                Dim value As Variant
                value = metricData(quarter)
                ws.Cells(startRow + i + 1, col).Value = value
            End If
        Next quarter
    Next i
End Sub
```

## Alternative: Simpler Update-Only Approach

### Option: Update Only Changed Quarters

**Strategy**: Only update quarters that are newer than last update timestamp

**Query**: Get quarters with scrape_timestamp > last_sheet_update_timestamp

**Benefit**: Faster updates, only touch cells that changed

## Handling New Quarters

### Scenario: New Quarter Appears (e.g., "Mar-24")

**Process**:
1. Database has "Mar-24" data
2. VBA queries database, finds "Mar-24" in quarters list
3. Checks if "Mar-24" column exists in sheet
4. If not exists:
   - Find last quarter column
   - Insert new column after last quarter
   - Add "Mar-24" header in Row 2
   - Update all companies with "Mar-24" data
5. If exists:
   - Just update values

**VBA Code**:
```vba
Private Function EnsureQuarterColumn(ws As Worksheet, quarter As String) As Long
    ' Check if quarter column exists
    Dim col As Long
    col = GetQuarterColumn(ws, quarter)
    
    If col > 0 Then
        EnsureQuarterColumn = col
        Exit Function
    End If
    
    ' Quarter doesn't exist, create it
    Dim lastCol As Long
    lastCol = FindLastUsedColumn(ws)
    
    ' Insert new column after last quarter
    Dim newCol As Long
    newCol = lastCol + 1
    
    ' Add header
    ws.Cells(QUARTER_HEADER_ROW, newCol).Value = quarter
    
    ' Set column width
    ws.Columns(newCol).ColumnWidth = 12
    
    EnsureQuarterColumn = newCol
End Function
```

## Handling New Companies

### Scenario: New Company Added to Sector

**Process**:
1. Database has new ticker (e.g., "MINDTREE")
2. VBA queries database, finds "MINDTREE" in companies list
3. Checks if "MINDTREE" exists in sheet
4. If not exists:
   - Find last company's end row
   - Start new company block at lastRow + 1
   - Create 16 rows (company name + 15 metrics)
   - Populate all data
5. If exists:
   - Update existing block

**VBA Code**:
```vba
Private Function GetOrCreateCompanyBlock(ws As Worksheet, ticker As String, companyName As String) As Long
    ' Try to find existing company
    Dim startRow As Long
    startRow = FindCompanyStartRow(ws, ticker)
    
    If startRow > 0 Then
        ' Company exists, return start row
        GetOrCreateCompanyBlock = startRow
        Exit Function
    End If
    
    ' Company doesn't exist, create it
    Dim lastRow As Long
    lastRow = FindLastCompanyEndRow(ws)
    
    ' Start new company at next available row
    startRow = lastRow + 1
    
    ' Create company block structure
    CreateCompanyBlock ws, startRow, ticker, companyName
    
    GetOrCreateCompanyBlock = startRow
End Function
```

## Update Optimization

### Smart Update Strategy

1. **Check Last Update Time**: Store last update timestamp per sheet
2. **Query Only New Data**: Get data scraped after last update
3. **Selective Updates**: Only update cells that have new data
4. **Format Preservation**: Don't touch cells that haven't changed

**Benefit**: Faster updates, less disruption

## Monthly Update Workflow

### Step-by-Step Process

1. **New Quarter Available** (e.g., March 2024 results released)
2. **User Action**: Add/update ticker in Config_Tickers (optional, can be automated)
3. **Python Scrapes**: Fetches latest data from Screener.in
4. **Database Updated**: New quarter data inserted with current timestamp
5. **VBA Triggered**: Either manual or automatic
   ```vba
   ' Manual trigger
   Call UpdateSectorSheetFromDatabase("IT")
   
   ' Or auto-trigger after scraping
   ' In trigger_scraping.py, after DB update:
   ' excel.Run("PopulateSectorFromDatabase.UpdateSectorSheetFromDatabase", "IT")
   ```
6. **VBA Queries Database**: Gets latest data via Python bridge
7. **Incremental Update**:
   - Updates existing companies
   - Adds new companies
   - Updates existing quarters
   - Adds new quarter columns
8. **Sheet Refreshed**: All data current, formatting preserved

## Testing Strategy

### Test Case 1: New Company Addition
- Add new ticker to Config_Tickers
- Scrape data
- Verify company appears below existing companies
- Verify all 16 rows created correctly

### Test Case 2: New Quarter Addition
- New quarter data available (e.g., "Mar-24")
- Update sector sheet
- Verify new column added after last quarter
- Verify all companies updated with new quarter data

### Test Case 3: Existing Data Update
- Update existing quarter data in database
- Update sector sheet
- Verify values updated in correct cells
- Verify formatting preserved

### Test Case 4: Multiple Companies Update
- Update multiple companies simultaneously
- Verify each company updated correctly
- Verify no data mixing between companies

## Implementation Tasks

### Task 1: Create Python Query API
- File: `query_database_api.py`
- Function: Query database by sector/ticker
- Output: JSON format
- Handle errors gracefully

### Task 2: Create VBA Database Query Module
- File: `DatabaseQueries.bas`
- Function: `ExecutePythonQuery(command)`
- Function: `ParseJSON(jsonString)`
- Function: `GetSectorDataFromDB(sector)`

### Task 3: Create VBA Incremental Update Module
- File: `PopulateSectorFromDatabase.bas`
- Function: `UpdateSectorSheetFromDatabase(sector)`
- Function: `GetOrCreateCompanyBlock()`
- Function: `EnsureQuarterColumn()`
- Function: `UpdateCompanyData()`

### Task 4: Integrate with Scraping Process
- Modify `trigger_scraping.py`
- After database update, trigger VBA update
- Pass sector name to VBA function

### Task 5: Add Update Tracking
- Track last update timestamp per sheet
- Store in sheet or separate tracking table
- Use for optimizing queries

## Advantages of This Approach

1. ✅ **Incremental Updates**: Only updates changed cells
2. ✅ **Format Preservation**: Existing formatting stays
3. ✅ **Multiple Companies**: Handles multiple companies seamlessly
4. ✅ **New Quarters**: Automatically adds new columns
5. ✅ **New Companies**: Automatically adds below existing
6. ✅ **No Replacement**: Never replaces entire sheet
7. ✅ **Smart Merging**: Merges new data with existing
8. ✅ **Fast Updates**: Only touches changed data

## Risk Mitigation

- **Python Bridge Fails**: Fallback to CSV export/import
- **VBA Parse Error**: Robust JSON parsing with error handling
- **Quarter Format Mismatch**: Normalization in database query
- **Company Not Found**: Graceful creation of new company block
- **Data Conflicts**: Use latest scrape_timestamp

## Next Steps

1. ✅ Review and approve this plan
2. Create Python query API script
3. Create VBA database query module
4. Create VBA incremental update module
5. Test with one sector sheet
6. Integrate with scraping process
7. Roll out to all sectors

## Summary

This approach provides:
- **Seamless Updates**: Incremental, not replacement
- **Multiple Companies**: Handles growing company lists
- **Monthly Refresh**: Easy quarterly data updates
- **Format Preservation**: No disruption to existing sheet
- **Automatic Growth**: New companies and quarters added automatically

The key is using VBA for incremental updates rather than Power Query replacement, combined with a Python bridge for database queries.

