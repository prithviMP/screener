# Database User Guide

User guide for using the database-backed Screener.in financial data system.

## Overview

Your Excel workbook now connects to a SQLite database that stores all financial data. This allows:
- Automatic updates when new data is scraped
- Easy data refresh in Excel
- Better performance and data integrity

## How It Works

1. **You add a ticker** in Config_Tickers sheet
2. **Python scrapes** data from Screener.in
3. **Data is saved** to database (`screener_data.db`)
4. **Excel sheets refresh** automatically from database
5. **You see updated data** in Facts_Queries and sector sheets

## Using the System

### Adding New Tickers

1. Go to **Config_Tickers** sheet
2. Add ticker in **Column B** (e.g., "WIPRO")
3. Press **Enter**
4. Confirm the popup to fetch data
5. Wait 10-15 seconds
6. Data automatically appears in sheets after refresh

### Refreshing Data

**Automatic Refresh:**
- Sheets refresh automatically when workbook opens
- Sheets refresh automatically after scraping completes

**Manual Refresh:**
- Right-click on any table → **Refresh**
- Or go to **Data** tab → **Refresh All**

### Viewing Data

**Facts_Queries Sheet:**
- Shows all scraped data in long format
- One row per metric per quarter
- Automatically connected to database

**Sector Sheets (IT, Banking, etc.):**
- Shows data filtered by sector
- Row-based format (company names in Column A, metrics below)
- Quarters as columns (B, C, D, etc.)
- Automatically filtered from database

## Database Location

The database file is located at:
```
screener/screener_data.db
```

You can:
- View it with SQLite Browser: https://sqlitebrowser.org/
- Query it directly with SQL
- Backup by copying the file

## Common Tasks

### Check if Data Exists for a Ticker

1. Open SQLite Browser
2. Open `screener_data.db`
3. Run query:
   ```sql
   SELECT DISTINCT ticker FROM quarterly_data;
   ```

### Update Data Manually

1. Open SQLite Browser
2. Connect to `screener_data.db`
3. Edit data directly
4. Refresh Excel sheets to see changes

### Backup Database

1. Close Excel workbook
2. Copy `screener_data.db` file
3. Save backup with date: `screener_data_backup_2025-01-29.db`

### Restore from Backup

1. Close Excel workbook
2. Replace `screener_data.db` with backup file
3. Reopen Excel workbook
4. Refresh all connections

## Troubleshooting

### Data Not Showing in Excel

1. **Check if data exists in database:**
   - Open SQLite Browser
   - Verify data exists in `quarterly_data` table

2. **Refresh Excel connections:**
   - Right-click table → **Refresh**
   - Or **Data** → **Refresh All**

3. **Check connection settings:**
   - Right-click table → **Properties**
   - Verify connection path is correct

### Wrong Sector Data Showing

1. Check sector filter in Power Query
2. Verify sector assignment in database:
   ```sql
   SELECT DISTINCT sector, ticker FROM quarterly_data;
   ```

### Slow Refresh

1. Limit data with WHERE clauses in queries
2. Use latest quarters only
3. Check database size (may need cleanup)

## Advanced Usage

### Querying Database Directly

You can query the database directly using SQL:

```sql
-- Get all data for a company
SELECT * FROM quarterly_data WHERE ticker = 'TCS';

-- Get latest quarters only
SELECT * FROM quarterly_data 
WHERE quarter IN (
    SELECT DISTINCT quarter 
    FROM quarterly_data 
    ORDER BY quarter DESC 
    LIMIT 4
);

-- Get specific metric
SELECT ticker, quarter, metric_value 
FROM quarterly_data 
WHERE metric_name = 'Sales' 
ORDER BY ticker, quarter;
```

### Custom Excel Queries

You can modify Power Query connections to:
- Add filters
- Calculate derived metrics
- Join with other data sources
- Create custom views

### Exporting Data

**To CSV:**
1. Right-click table in Excel
2. Copy → Paste to new workbook
3. Save as CSV

**To SQL:**
1. Use SQLite Browser
2. Export → CSV or SQL

## Tips

1. **Refresh Before Analysis**: Always refresh before doing analysis
2. **Check Timestamps**: Verify `scrape_timestamp` to ensure data freshness
3. **Use Views**: Database views are pre-optimized for common queries
4. **Backup Regularly**: Database contains all historical data
5. **Monitor Size**: Large database may slow down queries

## Getting Help

- Check logs: `logs/trigger_scraping.log`
- Review connection guide: `EXCEL_DATABASE_CONNECTION_GUIDE.md`
- Check implementation guide: `DATABASE_IMPLEMENTATION_GUIDE.md`

## Quick Reference

| Task | Action |
|------|--------|
| Add ticker | Config_Tickers → Column B → Enter |
| Refresh data | Right-click table → Refresh |
| Check database | Open `screener_data.db` with SQLite Browser |
| Backup database | Copy `screener_data.db` file |
| View all tickers | SQL: `SELECT DISTINCT ticker FROM quarterly_data;` |
| View all sectors | SQL: `SELECT DISTINCT sector FROM quarterly_data;` |

