# Excel Database Connection Guide

This guide explains how to connect Excel sheets to the SQLite database for automatic data refresh.

## Overview

With the database-backed architecture, Excel sheets connect to the SQLite database via Power Query. This allows:
- Automatic data refresh when database is updated
- Real-time synchronization between database and Excel
- Easy updates by modifying database (refresh Excel to see changes)

## Prerequisites

1. **SQLite ODBC Driver** (for Power Query connection)
   - Download from: https://www.ch-werner.de/sqliteodbc/
   - Or use alternative methods below

2. **Power Query** (built into Excel 2016+, Office 365)

## Method 1: Power Query with SQLite (Recommended)

### Step 1: Install SQLite ODBC Driver

1. Download SQLite ODBC driver for Windows
2. Install the driver
3. Create a System DSN (Data Source Name):
   - Open "ODBC Data Sources" (64-bit) from Windows
   - Go to "System DSN" tab
   - Click "Add"
   - Select "SQLite3 ODBC Driver"
   - Name it: `ScreenerData`
   - Database: Browse to `screener_data.db` file
   - Click OK

### Step 2: Connect Facts_Queries Sheet to Database

1. Open your Excel workbook
2. Go to **Data** tab → **Get Data** → **From Other Sources** → **From ODBC**
3. Select your DSN: `ScreenerData`
4. Click **OK**
5. In the Power Query editor:
   - Select `view_facts_queries` view (or `quarterly_data` table)
   - Transform data as needed
   - Click **Close & Load**

### Step 3: Connect Sector Sheets to Database

For each sector sheet (IT, Banking, etc.):

1. Create new sheet or go to existing sector sheet
2. Go to **Data** tab → **Get Data** → **From Other Sources** → **From ODBC**
3. Select DSN: `ScreenerData`
4. In Power Query editor, use this SQL:
   ```sql
   SELECT * FROM quarterly_data 
   WHERE sector = 'IT'
   ORDER BY ticker, quarter, metric_name
   ```
   (Replace 'IT' with your sector name)
5. Transform to match your sheet format
6. Click **Close & Load**

## Method 2: Power Query with Direct File Path

If ODBC is not available, use direct file connection:

### Step 1: Connect to SQLite File

1. Go to **Data** tab → **Get Data** → **From Database** → **From SQL Server Database**
2. Or use **Get Data** → **From File** → **From Database** → **From SQL Server Database**
3. Use this connection string in Power Query Advanced Editor:
   ```m
   let
       Source = Odbc.DataSource("Driver={SQLite3 ODBC Driver};Database=D:\path\to\screener_data.db;"),
       quarterly_data = Source{[Schema="",Item="quarterly_data"]}[Data]
   in
       quarterly_data
   ```

## Method 3: Alternative - Use SQL Query Directly

For more control, use native SQL queries:

1. **Get Data** → **From Other Sources** → **From ODBC**
2. Select your DSN
3. Click **Advanced options**
4. Enter SQL query:
   ```sql
   SELECT 
       ticker,
       company_name,
       sector,
       quarter || ' ' || metric_name AS quarter_metric,
       metric_value AS value,
       scrape_timestamp
   FROM quarterly_data
   ORDER BY ticker, quarter, metric_name
   ```

## Setting Up Auto-Refresh

### Automatic Refresh on Workbook Open

1. Right-click on your query connection
2. Select **Properties**
3. Check **Refresh data when opening the file**
4. Optionally set refresh interval

### Manual Refresh

- Right-click on table → **Refresh**
- Or **Data** tab → **Refresh All**

### Programmatic Refresh (VBA)

The `RefreshDatabaseConnections()` subroutine in `auto_scrape_vba.bas` automatically refreshes all connections after scraping completes.

## Sector Sheet Setup

Each sector sheet needs a filtered query:

### Example: IT Sector Sheet

```sql
SELECT 
    ticker,
    company_name,
    quarter,
    metric_name,
    metric_value
FROM quarterly_data
WHERE sector = 'IT'
ORDER BY ticker, quarter,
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
    END
```

## Troubleshooting

### Connection Error: "Driver not found"
- Ensure SQLite ODBC driver is installed
- Check if using 32-bit vs 64-bit Excel (driver must match)

### "Database is locked" Error
- Close any other programs accessing the database
- Ensure Python scraper has finished writing

### Data Not Refreshing
- Right-click table → **Refresh**
- Check connection properties for auto-refresh settings
- Verify database file path is correct

### Query Takes Too Long
- Add indexes to database (already included in schema)
- Limit data with WHERE clauses
- Use database views for optimized queries

## Next Steps

1. Connect Facts_Queries sheet to `view_facts_queries` view
2. Connect each sector sheet with filtered queries
3. Set up auto-refresh settings
4. Test by scraping new data and refreshing Excel

## Notes

- Database file location: `screener/screener_data.db` (project root)
- Views are automatically created when data is inserted
- Sector sheets should use filtered queries, not full table
- Keep Excel writing enabled during transition (dual-write mode)

