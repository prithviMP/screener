# Logging Guide - Modern GUI

## Overview

The Modern GUI now has comprehensive logging at every step. This helps you track exactly what is happening when you trigger actions from the GUI.

---

## Log Files

### Main Log File
**Location**: `logs/sector_updater_modern_gui.log`

This is the primary log file for all GUI operations.

### Other Log Files
- `logs/trigger_scraping.log` - Excel update operations
- `logs/enhanced_scraper.log` - Web scraping operations
- `logs/database_handler.log` - Database operations

---

## Viewing Logs

### Method 1: In-App Activity Log
The GUI has a built-in activity log viewer in the "Sector Updates" tab.

### Method 2: Log File
Open the log file directly:
```
logs/sector_updater_modern_gui.log
```

You can open it with:
- Notepad
- VS Code
- Any text editor

### Method 3: PowerShell (Real-time)
```powershell
cd D:\prithvi-work-22025\screener
Get-Content logs\sector_updater_modern_gui.log -Wait -Tail 50
```

This will show the last 50 lines and update in real-time as new logs are written.

---

## Add Company Logging

When you add a company (e.g., LT to Construction), you'll see:

```
============================================================
START_ADD_COMPANY - User initiated add company
Ticker requested: LT
Sector requested: Construction
Validation passed - proceeding with LT in Construction
User confirmed - starting background thread
Background thread started for add_company
============================================================
ADD_COMPANY THREAD - Started for LT in Construction
============================================================
STEP 1: Importing enhanced_screener_scraper module
Successfully imported EnhancedScreenerScraper
STEP 2: Initializing scraper instance
Scraper instance created successfully
STEP 3: Scraping data for ticker=LT, sector_override=Construction
Calling scraper.get_company_data('LT', sector_override='Construction')
Scraper returned: <class 'enhanced_screener_scraper.EnhancedQuarterlyData'>
Successfully scraped data for LT
Company name: Larsen & Toubro Ltd
Sector from scraper: Construction
Number of quarters: 13
STEP 4: Inserting data into database
Importing database_handler module
Database connection established
Calling db.insert_quarterly_data with 1 company data object
Successfully inserted 195 rows into database
Creating/updating database views
Database views updated successfully
STEP 5: Updating Excel sheet
Importing trigger_scraping module
Successfully imported update_sector_sheet_direct
Calling update_sector_sheet_direct(sector='Construction', ticker='LT')
update_sector_sheet_direct returned: True
STEP 6: Excel update successful for LT
============================================================
ADD_COMPANY COMPLETE - LT successfully added
============================================================
ADD_COMPANY thread cleanup - re-enabling button
ADD_COMPANY thread exiting
```

---

## Update Sector Logging

When you update a sector (e.g., refresh IT sector), you'll see:

```
============================================================
START_UPDATE - User initiated sector update
Sector requested: IT
Validation passed - proceeding with IT update
Starting background thread for sector update
Background thread started for update_sector_thread
============================================================
UPDATE_SECTOR_THREAD - Started for IT
============================================================
STEP 1: Importing trigger_scraping module
Successfully imported update_sector_sheet_direct
STEP 2: Calling update_sector_sheet_direct(sector='IT', ticker=None)
This will perform a full refresh of all companies in the sector
update_sector_sheet_direct returned: True
STEP 3: Sector update successful for IT
============================================================
UPDATE_SECTOR COMPLETE - IT successfully updated
============================================================
UPDATE_SECTOR thread cleanup - re-enabling button
UPDATE_SECTOR thread exiting
```

---

## Error Logging

If something goes wrong, you'll see detailed error information:

```
============================================================
ADD_COMPANY FAILED - Exception occurred
Ticker: XYZ
Sector: Construction
Error type: ConnectionError
Error message: Failed to connect to Screener.in
============================================================
Full traceback:
Traceback (most recent call last):
  File "sector_updater_modern_gui.py", line 1407, in add_company
    scraped_data = scraper.get_company_data(ticker, sector_override=sector)
  ... (full error details)
============================================================
```

---

## Log Levels

### INFO
Normal operations - everything is working

### WARNING
Non-critical issues - operation continues but something noteworthy happened

### ERROR
Critical issues - operation failed

---

## Reading Logs

### What to Look For

#### Success Indicators
```
Successfully imported
Successfully scraped data
Successfully inserted X rows
update_sector_sheet_direct returned: True
COMPLETE - successfully added/updated
```

#### Failure Indicators
```
FAILED - Exception occurred
returned: False
Error type:
Failed to import/connect/insert
```

#### Progress Tracking
```
STEP 1: Importing...
STEP 2: Initializing...
STEP 3: Scraping...
STEP 4: Database...
STEP 5: Excel...
STEP 6: Complete
```

---

## Common Issues and Log Messages

### Issue 1: Scraping Failed
**Log Message**:
```
Scraper returned None/False for TICKER
Failed to scrape data for TICKER - company not found
```
**Solution**: Verify ticker symbol is correct on Screener.in

### Issue 2: Database Connection Failed
**Log Message**:
```
Failed to connect to database: (error details)
Database connection failed
```
**Solution**: Check if database file exists and isn't corrupted

### Issue 3: Excel Update Failed
**Log Message**:
```
update_sector_sheet_direct returned: False
Failed to import Excel update module
```
**Solution**: Check if Excel file exists and isn't open in exclusive mode

### Issue 4: Sheet Creation Failed
**Log Message**:
```
Sector sheet 'NAME' not found. Creating new sheet...
Error creating sheet: (error details)
```
**Solution**: Check Excel file permissions and disk space

---

## Tips for Debugging

### 1. Check Timestamps
Logs include timestamps. Compare with when you clicked the button.

### 2. Look for Exceptions
Search for "Exception occurred" or "FAILED" in the log.

### 3. Verify Each Step
Check that each STEP (1-6) completed successfully.

### 4. Check Return Values
Look for "returned: True" vs "returned: False"

### 5. Review Full Traceback
If there's an exception, the full traceback shows exactly where it failed.

---

## Log Rotation

### Current Behavior
Logs append to the same file. It can grow large over time.

### Manual Cleanup
To clear old logs:
```powershell
# Backup current log
Copy-Item logs\sector_updater_modern_gui.log logs\backup_$(Get-Date -Format 'yyyyMMdd').log

# Clear current log
Clear-Content logs\sector_updater_modern_gui.log
```

---

## Example: Debugging Failed Add

If adding a company fails:

1. **Open the log file**
```
logs/sector_updater_modern_gui.log
```

2. **Search for your ticker**
```
Press Ctrl+F, search for: "YOURTICKER"
```

3. **Find the ADD_COMPANY section**
```
Look for: "ADD_COMPANY THREAD - Started for YOURTICKER"
```

4. **Check each step**
```
STEP 1: Did import succeed?
STEP 2: Did scraper initialize?
STEP 3: Did scraping complete?
STEP 4: Did database insert succeed?
STEP 5: Did Excel update succeed?
```

5. **Look for the error**
```
Search for: "FAILED" or "Error type:"
```

6. **Read the error message**
```
The error message tells you exactly what went wrong
```

---

## Getting Help

When reporting issues, include:

1. **What you tried to do**
   - Example: "Added MARUTI to Automobiles"

2. **What happened**
   - Example: "Button grayed out, no success message"

3. **Relevant log section**
   - Copy the full ADD_COMPANY or UPDATE_SECTOR section from logs

4. **Error messages**
   - Copy any "FAILED" or "Exception occurred" sections

---

## Log Format

### Structure
```
TIMESTAMP - LEVEL - MESSAGE
```

### Example
```
2025-11-08 16:50:33,304 - INFO - Database initialized
```

### Components
- **2025-11-08 16:50:33,304** - When it happened
- **INFO** - Severity level
- **Database initialized** - What happened

---

## Advanced: Filtering Logs

### PowerShell Commands

#### Show only errors
```powershell
Get-Content logs\sector_updater_modern_gui.log | Select-String "ERROR"
```

#### Show specific ticker
```powershell
Get-Content logs\sector_updater_modern_gui.log | Select-String "MARUTI"
```

#### Show last 100 lines
```powershell
Get-Content logs\sector_updater_modern_gui.log -Tail 100
```

#### Show today's activity
```powershell
$today = Get-Date -Format "yyyy-MM-dd"
Get-Content logs\sector_updater_modern_gui.log | Select-String $today
```

---

## Summary

**Log File**: `logs/sector_updater_modern_gui.log`  
**View In-App**: Activity Log in GUI  
**Real-time**: `Get-Content -Wait -Tail 50`  
**Search**: Ctrl+F in text editor  
**Debug**: Look for STEP progress and FAILED messages

With comprehensive logging, you can now see exactly what happens at each step when using the GUI!

---

**Version**: 2.1.2  
**Status**: Comprehensive logging active  
**No emojis**: All logs use plain text for compatibility

