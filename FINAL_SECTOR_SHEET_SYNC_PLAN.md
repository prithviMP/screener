# Final Sector Sheet Database Sync Plan - Incremental Updates

## Critical Requirements Summary

✅ **Multiple Companies**: Add companies below each other in same sheet  
✅ **Monthly Updates**: Update from Screener.in seamlessly  
✅ **Incremental Updates**: Update existing data, never replace sheet  
✅ **New Quarters**: Add new quarter columns automatically  
✅ **Format Preservation**: Keep existing formatting intact  

## Key Insight: Why Not Pure Power Query?

**Power Query Limitation**: Power Query REPLACES entire table on refresh
- Would lose existing companies
- Would lose formatting
- Would lose manual adjustments
- Not suitable for incremental updates

**Solution**: VBA-based incremental updates + Database queries

## Architecture

```
Monthly Flow:
Screener.in → Python Scraper → Database (INSERT new data)
    ↓
VBA Function: UpdateSectorSheetFromDatabase(sector)
    ↓
1. Query database for latest data
2. For each company:
   - Update existing quarter columns
   - Add new quarter columns if needed
3. Add new companies below existing ones
4. Preserve all formatting
```

## Implementation Plan

### Phase 1: Database Query API (Python Bridge)

**File**: `screener/query_database_api.py`

**Purpose**: VBA calls Python script to query database, returns JSON

**Functions**:
- `get_sector_data(sector)` → JSON with all companies and their data
- `get_distinct_quarters(sector)` → List of all quarters
- `get_company_data(ticker)` → Single company data

**JSON Output Format**:
```json
{
  "sector": "IT",
  "companies": [
    {
      "ticker": "TCS",
      "company_name": "Tata Consultancy Services",
      "metrics": {
        "Sales": {"Sep-22": 55309.0, "Dec-22": 58329.0, "Mar-23": 59162.0},
        "Sales Growth(YoY) %": {"Sep-22": 0.0, "Dec-22": 5.45, "Mar-23": 6.97},
        ... (all 15 metrics)
      }
    }
  ],
  "quarters": ["Sep-22", "Dec-22", "Mar-23", "Jun-23"]
}
```

### Phase 2: VBA Database Query Module

**File**: `screener/VBA_Modules/DatabaseQueries.bas` (New)

**Functions**:
- `ExecutePythonQuery(command As String) As String`
- `ParseJSON(jsonString As String) As Object`
- `GetSectorDataFromDB(sector As String) As Object`

**Implementation**:
```vba
Function ExecutePythonQuery(command As String) As String
    Dim pythonScript As String
    pythonScript = ThisWorkbook.Path & "\query_database_api.py"
    
    Dim cmd As String
    cmd = "python """ & pythonScript & """ " & command
    
    ' Execute via Shell and capture output
    Dim output As String
    ' ... implementation ...
    
    ExecutePythonQuery = output
End Function
```

### Phase 3: VBA Incremental Update Module

**File**: `screener/VBA_Modules/PopulateSectorFromDatabase.bas` (New)

**Key Constants** (matching existing VBA):
```vba
Private Const QUARTER_HEADER_ROW As Long = 2
Private Const QUARTER_START_COL As Long = 2
Private Const COMPANY_START_ROW As Long = 3
Private Const METRICS_PER_COMPANY As Long = 16 ' 1 company name + 15 metrics
```

**Main Function**:
```vba
Public Sub UpdateSectorSheetFromDatabase(ByVal sectorName As String)
    ' 1. Query database for sector data
    Dim dbData As Object
    Set dbData = GetSectorDataFromDB(sectorName)
    
    ' 2. Get or create sector sheet
    Dim ws As Worksheet
    Set ws = EnsureSectorSheet(sectorName)
    
    ' 3. Ensure all quarter headers exist (add new ones if needed)
    Dim dbQuarters As Collection
    Set dbQuarters = GetQuartersFromDBData(dbData)
    EnsureAllQuarterHeaders ws, dbQuarters
    
    ' 4. For each company in database
    Dim companies As Collection
    Set companies = dbData("companies")
    
    Dim company As Object
    For Each company In companies
        Dim ticker As String
        ticker = company("ticker")
        
        ' Find existing company or create new one
        Dim startRow As Long
        startRow = GetOrCreateCompanyBlock(ws, ticker, company("company_name"))
        
        ' Update company data (existing quarters + new quarters)
        UpdateCompanyDataFromDB ws, startRow, company
    Next company
    
    MsgBox "Sector sheet updated successfully!", vbInformation
End Sub
```

**Helper Functions**:

1. `GetOrCreateCompanyBlock(ws, ticker, companyName)`
   - Searches sheet for existing company
   - If found: Returns start row
   - If not found: Creates new block below last company, returns start row

2. `EnsureAllQuarterHeaders(ws, quarters)`
   - Checks which quarters exist in Row 2
   - Creates missing quarter columns
   - Adds headers in Row 2

3. `UpdateCompanyDataFromDB(ws, startRow, companyData)`
   - Updates all 16 rows (company name + 15 metrics)
   - For each metric:
     - Updates existing quarter columns
     - Adds values to new quarter columns

4. `FindCompanyStartRow(ws, ticker)`
   - Searches Column A starting from Row 3
   - Returns row number where company name found
   - Returns 0 if not found

5. `GetQuarterColumn(ws, quarter)`
   - Searches Row 2 for quarter header
   - Returns column number
   - Returns 0 if not found

6. `FindLastCompanyEndRow(ws)`
   - Finds last company block in sheet
   - Returns end row (where next company should start)

### Phase 4: Update Logic Details

#### Scenario 1: Existing Company, Existing Quarter

**Example**: TCS, "Sep-22" already in sheet, new scrape updates value

**Process**:
1. Find TCS start row (e.g., Row 3)
2. Find "Sep-22" column (e.g., Column B)
3. Update all metric rows with new values
4. No new rows/columns created

#### Scenario 2: Existing Company, New Quarter

**Example**: TCS exists, "Mar-24" is new quarter

**Process**:
1. Find TCS start row
2. "Mar-24" not found in Row 2
3. Create new column after last quarter
4. Add "Mar-24" header in Row 2
5. Populate all metric rows with "Mar-24" data

#### Scenario 3: New Company, Existing Quarters

**Example**: "MINDTREE" is new company, quarters already exist

**Process**:
1. TCS exists at Row 3 (ends at Row 18)
2. MINDTREE not found
3. Create new block starting at Row 19
4. Populate all quarters for MINDTREE
5. Apply formatting

#### Scenario 4: New Company, New Quarter

**Example**: "MINDTREE" is new, "Mar-24" is new quarter

**Process**:
1. First, ensure "Mar-24" column exists (add to Row 2)
2. Then, create MINDTREE block
3. Populate all quarters including new one

## Database Query for Latest Data

### Query: Get Latest Data Per Company/Quarter/Metric

```sql
SELECT 
    ticker,
    company_name,
    sector,
    quarter,
    metric_name,
    metric_value
FROM quarterly_data q1
WHERE sector = 'IT'
AND scrape_timestamp = (
    SELECT MAX(scrape_timestamp)
    FROM quarterly_data q2
    WHERE q2.ticker = q1.ticker
    AND q2.quarter = q1.quarter
    AND q2.metric_name = q1.metric_name
)
ORDER BY ticker,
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
    END,
    quarter
```

**Why**: Gets only latest scrape for each combination, handles multiple scrapes gracefully

## Integration with Scraping Process

### Modify trigger_scraping.py

**After database update**:
```python
# After db.insert_quarterly_data()
if scraped_data:
    # Get sectors for scraped tickers
    sectors = set()
    for data in scraped_data:
        sectors.add(data.sector or get_sector(data.ticker))
    
    # Trigger VBA update for each sector
    try:
        excel = win32.Dispatch("Excel.Application")
        wb = get_workbook(excel)
        for sector in sectors:
            excel.Run("PopulateSectorFromDatabase.UpdateSectorSheetFromDatabase", sector)
            logger.info(f"Triggered sector sheet update for {sector}")
    except Exception as e:
        logger.warning(f"Could not trigger VBA update: {e}")
```

## Monthly Update Workflow

### Complete Flow

1. **New Month Arrives** (e.g., March 2024 results released on Screener.in)

2. **User Adds Ticker** (or automated)
   - User adds/updates ticker in Config_Tickers
   - Or system automatically checks for new quarters

3. **Python Scrapes Data**
   ```python
   scraper.get_company_data("TCS")  # Gets latest quarters including "Mar-24"
   ```

4. **Database Updated**
   ```python
   db.insert_quarterly_data(scraped_data)  # New "Mar-24" data inserted
   ```

5. **VBA Triggered Automatically**
   ```vba
   ' Called from Python after scraping
   UpdateSectorSheetFromDatabase("IT")
   ```

6. **VBA Queries Database**
   ```vba
   ' Calls Python script
   jsonData = ExecutePythonQuery("--sector IT")
   ' Parses JSON
   dbData = ParseJSON(jsonData)
   ```

7. **Incremental Updates**
   - For TCS (existing):
     - Updates "Sep-22", "Dec-22", "Mar-23" values (if changed)
     - Adds "Mar-24" column (new quarter)
     - Populates "Mar-24" data
   - For WIPRO (existing):
     - Same process
   - For MINDTREE (new company):
     - Finds last company end row
     - Creates new 16-row block
     - Populates all quarters

8. **Sheet Updated, Format Preserved**
   - All companies updated
   - New quarters added
   - Formatting intact
   - No disruption

## Advantages

1. ✅ **True Incremental**: Only updates changed cells
2. ✅ **Multiple Companies**: Handles any number of companies
3. ✅ **New Quarters**: Automatically adds columns
4. ✅ **New Companies**: Automatically adds below existing
5. ✅ **Format Preservation**: Never touches formatting
6. ✅ **Fast Updates**: Only updates what changed
7. ✅ **No Replacement**: Sheet structure never replaced
8. ✅ **Seamless**: Works like a sync, not a rebuild

## Implementation Checklist

### Step 1: Create Python Query API
- [ ] Create `query_database_api.py`
- [ ] Implement `get_sector_data(sector)` → JSON
- [ ] Implement `get_quarters(sector)` → List
- [ ] Test JSON output format

### Step 2: Create VBA Database Module
- [ ] Create `DatabaseQueries.bas`
- [ ] Implement `ExecutePythonQuery()`
- [ ] Implement `ParseJSON()` (or use library)
- [ ] Test query execution

### Step 3: Create VBA Update Module
- [ ] Create `PopulateSectorFromDatabase.bas`
- [ ] Implement `UpdateSectorSheetFromDatabase()`
- [ ] Implement `GetOrCreateCompanyBlock()`
- [ ] Implement `EnsureAllQuarterHeaders()`
- [ ] Implement `UpdateCompanyDataFromDB()`
- [ ] Test with one company

### Step 4: Integration
- [ ] Modify `trigger_scraping.py` to call VBA update
- [ ] Test end-to-end flow
- [ ] Test with multiple companies
- [ ] Test with new quarters
- [ ] Test with new companies

### Step 5: Testing
- [ ] Test existing company update
- [ ] Test new company addition
- [ ] Test new quarter addition
- [ ] Test multiple companies update
- [ ] Verify formatting preserved

## File Structure

```
screener/
├── query_database_api.py (NEW)
├── VBA_Modules/
│   ├── DatabaseQueries.bas (NEW)
│   ├── PopulateSectorFromDatabase.bas (NEW)
│   └── PopulateSectorFromFacts.bas (Keep for Facts_Queries)
└── database_handler.py (Already has query methods)
```

## Next Steps

1. **Review this plan** - Ensure it meets requirements
2. **Implement Python Query API** - Create `query_database_api.py`
3. **Implement VBA Database Module** - Create `DatabaseQueries.bas`
4. **Implement VBA Update Module** - Create `PopulateSectorFromDatabase.bas`
5. **Integrate with Scraping** - Modify `trigger_scraping.py`
6. **Test End-to-End** - Verify all scenarios work

## Success Criteria

- ✅ Multiple companies in same sheet (TCS at row 3, WIPRO at row 19, etc.)
- ✅ Monthly updates update existing data seamlessly
- ✅ New quarters automatically add new columns
- ✅ New companies automatically add below existing
- ✅ Formatting preserved throughout
- ✅ No sheet replacement, only incremental updates
- ✅ Fast updates (only changed cells)

This approach provides true incremental updates, perfect for monthly Screener.in data refreshes while maintaining the exact sheet format you want.

