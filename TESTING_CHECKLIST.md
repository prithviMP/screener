# Database Implementation Testing Checklist

This checklist covers all testing procedures for the database-backed architecture implementation.

## Pre-Testing Setup

- [ ] Database file created: `screener_data.db`
- [ ] Database configuration enabled in `config.py`
- [ ] Excel workbook has Power Query connections configured
- [ ] SQLite ODBC driver installed (if using ODBC method)

## Phase 1: Database Operations Testing

### Test 1.1: Database Initialization
- [ ] Run scraping for a test ticker (e.g., "TCS")
- [ ] Verify `screener_data.db` file is created
- [ ] Open database with SQLite browser
- [ ] Verify `quarterly_data` table exists
- [ ] Verify indexes are created

**Expected Result:** Database file created with proper schema

### Test 1.2: Data Insertion
- [ ] Scrape data for ticker "TCS"
- [ ] Check database for inserted rows
- [ ] Verify all 15 metrics are inserted per quarter
- [ ] Verify timestamps are correct

**Expected Result:** Data inserted correctly with proper structure

### Test 1.3: Duplicate Handling
- [ ] Scrape same ticker twice
- [ ] Verify only one set of data exists (no duplicates)
- [ ] Check UNIQUE constraint works

**Expected Result:** No duplicate entries

### Test 1.4: Database Views
- [ ] Verify `view_facts_queries` view exists
- [ ] Verify `view_sector_data` view exists
- [ ] Verify `view_company_metrics` view exists
- [ ] Query views and verify data format

**Expected Result:** All views created and return correct data

## Phase 2: Scraping Integration Testing

### Test 2.1: New Ticker Scraping
1. Add new ticker "WIPRO" to Config_Tickers
2. Confirm popup and trigger scraping
3. Verify data written to database
4. Verify data written to Excel (dual-write)
5. Check database has all metrics for WIPRO

**Expected Result:** Data appears in both database and Excel

### Test 2.2: Multiple Tickers Scraping
1. Add 3 tickers simultaneously
2. Trigger scraping
3. Verify all 3 tickers have data in database
4. Verify no data corruption

**Expected Result:** All tickers scraped and stored correctly

### Test 2.3: Existing Ticker Update
1. Scrape ticker that already exists
2. Verify new data is appended (new scrape_timestamp)
3. Verify old data remains

**Expected Result:** Historical data preserved, new data added

## Phase 3: Excel Connection Testing

### Test 3.1: Facts_Queries Sheet Connection
1. Set up Power Query connection to database
2. Load data into Facts_Queries sheet
3. Verify data matches database
4. Test manual refresh (right-click → Refresh)
5. Verify auto-refresh on workbook open

**Expected Result:** Facts_Queries shows database data, refreshes correctly

### Test 3.2: Sector Sheet Connection - IT
1. Set up Power Query connection for IT sector
2. Use SQL query from `power_query_queries.sql`
3. Load data into IT sector sheet
4. Verify format matches expected (row-based with quarters as columns)
5. Verify data is filtered correctly (only IT sector companies)

**Expected Result:** IT sheet shows only IT sector data in correct format

### Test 3.3: Sector Sheet Connection - Banking
1. Repeat Test 3.2 for Banking sector
2. Verify Banking-specific data appears
3. Verify format consistency

**Expected Result:** Banking sheet works correctly

### Test 3.4: Multiple Sector Sheets
1. Set up connections for all sector sheets
2. Verify each sheet shows correct sector data
3. Verify no cross-contamination between sectors

**Expected Result:** All sector sheets populated correctly

## Phase 4: Auto-Refresh Testing

### Test 4.1: VBA Refresh Function
1. Scrape new ticker
2. Verify `RefreshDatabaseConnections()` is called
3. Check Excel sheets update automatically
4. Verify status bar shows refresh message

**Expected Result:** Sheets refresh automatically after scraping

### Test 4.2: Workbook Open Refresh
1. Close Excel workbook
2. Add new data to database manually (for testing)
3. Reopen Excel workbook
4. Verify `Workbook_Open()` event triggers refresh
5. Verify sheets show latest data

**Expected Result:** Data refreshes automatically on workbook open

### Test 4.3: Manual Refresh
1. Update database directly (outside Excel)
2. Right-click table in Excel → Refresh
3. Verify data updates

**Expected Result:** Manual refresh works correctly

## Phase 5: Data Consistency Testing

### Test 5.1: Database vs Excel Comparison
1. Scrape ticker "TCS"
2. Export database data to CSV
3. Export Excel Facts_Queries to CSV
4. Compare row counts
5. Compare sample values

**Expected Result:** Data matches between database and Excel (within dual-write period)

### Test 5.2: Sector Sheet Data Accuracy
1. Query database directly for IT sector ticker
2. Compare with IT sector sheet in Excel
3. Verify all metrics match
4. Verify quarter order matches

**Expected Result:** Sector sheet data matches database queries

### Test 5.3: Quarter Format Consistency
1. Verify quarter formats in database (e.g., "Sep-22")
2. Verify quarter formats in Excel sheets
3. Verify normalization works correctly

**Expected Result:** Quarter formats consistent across system

## Phase 6: Migration Testing

### Test 6.1: Excel to Database Migration
1. Ensure Excel Facts_Queries has existing data
2. Run migration script: `python migrate_excel_to_db.py`
3. Verify all data migrated to database
4. Verify no data loss
5. Verify duplicates handled correctly

**Expected Result:** All Excel data successfully migrated

### Test 6.2: Migration Validation
1. Count rows in Excel Facts_Queries
2. Count rows in database
3. Compare counts (accounting for duplicates)
4. Sample compare a few rows

**Expected Result:** Migration preserves all data correctly

## Phase 7: Error Handling Testing

### Test 7.1: Database Locked
1. Open database in SQLite browser (lock it)
2. Try to scrape new ticker
3. Verify error handling
4. Verify Excel writing still works

**Expected Result:** Graceful error handling, Excel writing continues

### Test 7.2: Missing Database File
1. Temporarily rename database file
2. Trigger scraping
3. Verify database creation
4. Verify data insertion works

**Expected Result:** Database created automatically if missing

### Test 7.3: Invalid Ticker
1. Add invalid ticker to Config_Tickers
2. Trigger scraping
3. Verify no crash
4. Verify error logged

**Expected Result:** Invalid tickers handled gracefully

## Phase 8: Performance Testing

### Test 8.1: Large Dataset
1. Scrape 20+ tickers
2. Measure database insertion time
3. Measure Excel refresh time
4. Verify performance is acceptable

**Expected Result:** Performance remains acceptable with large datasets

### Test 8.2: Refresh Performance
1. Set up multiple sector sheet connections
2. Measure refresh time for all sheets
3. Verify acceptable performance

**Expected Result:** Refresh completes within reasonable time

## Phase 9: Integration Testing

### Test 9.1: End-to-End Flow
1. Add ticker "RELIANCE" to Config_Tickers
2. Confirm popup → trigger scraping
3. Verify data in database
4. Verify Excel Facts_Queries updated
5. Verify Energy sector sheet updated (if connected)
6. Verify dashboard updated (if applicable)

**Expected Result:** Complete flow works end-to-end

### Test 9.2: Multiple Users (if applicable)
1. Test database access from multiple Excel workbooks
2. Verify concurrent writes handled
3. Verify refresh works independently

**Expected Result:** Multiple workbooks can connect to same database

## Phase 10: Rollback Testing

### Test 10.1: Disable Database (Rollback)
1. Set `DATABASE_CONFIG['enabled'] = False`
2. Verify Excel writing still works
3. Verify no errors from database code

**Expected Result:** System works without database (backward compatibility)

## Success Criteria Summary

- ✅ Database created and initialized correctly
- ✅ Data inserted correctly with proper structure
- ✅ Excel sheets connect to database via Power Query
- ✅ Auto-refresh works on workbook open and after scraping
- ✅ Sector sheets populate from database correctly
- ✅ Migration script successfully moves existing data
- ✅ Error handling works gracefully
- ✅ Performance is acceptable
- ✅ End-to-end flow works completely
- ✅ Rollback to Excel-only mode works

## Notes

- All tests should be performed in development environment first
- Document any issues found during testing
- Update this checklist with additional test scenarios as needed
- Keep dual-write mode enabled during initial testing period

