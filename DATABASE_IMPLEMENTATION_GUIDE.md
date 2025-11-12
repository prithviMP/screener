# Database Implementation Guide

Complete guide for implementing the database-backed architecture for Screener.in financial data.

## Architecture Overview

### Current Architecture (Direct Excel Writing)
```
Screener.in → Python Scraper → Excel Sheets (xlwings) → VBA → Sector Sheets
```

### New Architecture (Database-Backed)
```
Screener.in → Python Scraper → SQLite Database → Excel Sheets (Power Query) → Auto-refresh
```

## Benefits

1. **Single Source of Truth**: Database holds all data
2. **Easy Updates**: Modify database, refresh Excel to see changes
3. **Better Performance**: Database queries faster than Excel lookups
4. **Data Integrity**: Database constraints prevent duplicates
5. **Historical Tracking**: Keep all scrape timestamps
6. **Multiple Workbooks**: Connect multiple Excel files to same database
7. **Query Flexibility**: SQL queries for complex analysis
8. **Backup**: Easier to backup database file

## Implementation Steps

### Step 1: Database Setup

1. **Database Configuration**
   - File: `screener/python_backend/config.py`
   - Set `DATABASE_CONFIG['enabled'] = True`
   - Set database path: `'database': 'screener_data.db'`

2. **Database Handler**
   - File: `screener/database_handler.py` (already created)
   - Automatically creates database and tables on first use
   - Creates indexes for performance
   - Creates views for Excel queries

### Step 2: Scraping Integration

1. **Update Scraping Pipeline**
   - File: `screener/trigger_scraping.py`
   - Already modified to write to database
   - Dual-write mode: writes to both DB and Excel (safety)

2. **Workbook Handler**
   - File: `screener/enhanced_client_workbook_handler.py`
   - Already modified with database writing support
   - Can write to database, Excel, or both

### Step 3: Excel Connection Setup

1. **Install SQLite ODBC Driver**
   - Download from: https://www.ch-werner.de/sqliteodbc/
   - Install for your system (32-bit or 64-bit to match Excel)
   - Create System DSN pointing to `screener_data.db`

2. **Connect Facts_Queries Sheet**
   - Open Excel workbook
   - Data → Get Data → From Other Sources → From ODBC
   - Select your DSN
   - Choose `view_facts_queries` view
   - Load to Facts_Queries sheet

3. **Connect Sector Sheets**
   - For each sector (IT, Banking, etc.):
     - Create new sheet or use existing
     - Data → Get Data → From Other Sources → From ODBC
     - Use SQL query from `power_query_queries.sql`
     - Filter by sector: `WHERE sector = 'IT'`
     - Transform to match sheet format
     - Load to sector sheet

### Step 4: Auto-Refresh Configuration

1. **Set Refresh Properties**
   - Right-click table → Properties
   - Check "Refresh data when opening the file"
   - Optionally set refresh interval

2. **VBA Auto-Refresh**
   - File: `screener/VBA_Modules/auto_scrape_vba.bas`
   - Already includes `RefreshDatabaseConnections()` subroutine
   - Automatically called after scraping completes
   - Also called on workbook open

## Database Schema

```sql
CREATE TABLE quarterly_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT NOT NULL,
    company_name TEXT,
    sector TEXT,
    quarter TEXT NOT NULL,
    metric_name TEXT NOT NULL,
    metric_value REAL,
    scrape_timestamp DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(ticker, quarter, metric_name, scrape_timestamp)
);
```

### Indexes
- `idx_ticker_quarter`: For ticker/quarter lookups
- `idx_sector`: For sector filtering
- `idx_scrape_timestamp`: For timestamp queries
- `idx_ticker_sector`: For company-sector queries

### Views
- `view_facts_queries`: Matches Facts_Queries sheet format
- `view_sector_data`: Sector-specific aggregations
- `view_company_metrics`: Company metrics in row format

## Migration from Excel to Database

### Running Migration Script

```bash
cd screener
python migrate_excel_to_db.py excel_frontend/MYBINIYOGEXCEL.xlsm screener_data.db
```

The script will:
1. Read all data from Facts_Queries sheet
2. Parse quarter and metric information
3. Insert into database (handles duplicates)
4. Create views
5. Report migration statistics

### Post-Migration

1. Verify data in database (use SQLite browser)
2. Set up Excel connections to database
3. Verify data matches between Excel and database
4. Test refresh functionality

## Troubleshooting

### Database Connection Issues

**Problem:** "Driver not found"
- **Solution:** Install SQLite ODBC driver matching Excel bitness (32/64-bit)

**Problem:** "Database is locked"
- **Solution:** Close any other programs accessing database, ensure Python scraper finished

**Problem:** "DSN not found"
- **Solution:** Create System DSN in ODBC Data Sources (match Excel bitness)

### Data Not Refreshing

**Problem:** Excel sheets not updating
- **Solution:**
  1. Right-click table → Refresh
  2. Check connection properties for auto-refresh
  3. Verify database file path is correct
  4. Check VBA refresh function is called

**Problem:** Partial data showing
- **Solution:**
  1. Verify SQL query includes all needed data
  2. Check WHERE clause filters
  3. Verify database has complete data

### Performance Issues

**Problem:** Slow refresh
- **Solution:**
  1. Add WHERE clauses to limit data
  2. Use database views (pre-optimized)
  3. Limit to latest N quarters if needed

**Problem:** Database grows too large
- **Solution:**
  1. Implement data retention policy
  2. Archive old data
  3. Use WHERE clauses for date filtering

## Best Practices

1. **Dual-Write During Transition**: Keep Excel writing enabled initially
2. **Regular Backups**: Backup `screener_data.db` regularly
3. **Connection Testing**: Test Power Query connections before production use
4. **Performance Monitoring**: Monitor refresh times and optimize queries
5. **Error Logging**: Check logs for database errors

## Rollback Plan

If issues arise:

1. Set `DATABASE_CONFIG['enabled'] = False` in `config.py`
2. System will fall back to Excel-only writing
3. Existing Excel functionality continues to work
4. Database can be re-enabled after fixing issues

## Next Steps

1. Complete database setup (Step 1)
2. Test scraping with database (Step 2)
3. Set up Excel connections (Step 3)
4. Configure auto-refresh (Step 4)
5. Run migration for existing data
6. Test end-to-end flow
7. Monitor and optimize

## Support

- Check logs: `logs/trigger_scraping.log`
- Database file: `screener_data.db`
- SQLite browser: https://sqlitebrowser.org/
- Power Query documentation: https://docs.microsoft.com/en-us/power-query/

