# Quick Start Guide - Bulk Sector Scraper

## What This Does

Automatically scrapes financial data from screener.in for **all 1237 companies** across **128 sectors** listed in your markdown file and stores it in your database.

## Setup (One Time)

### Step 1: Verify Requirements

```bash
# Check Python version (should be 3.10+)
py --version

# Install required packages (if not already installed)
py -m pip install pandas openpyxl tabulate requests beautifulsoup4
```

### Step 2: Migrate Database (if you have existing data)

```bash
py migrate_database_schema.py
```

**Expected Output:**
```
Migrating database: screener_data.db
Existing columns: id, ticker, company_name, sector, quarter, metric_name, metric_value, scrape_timestamp, created_at
  Adding column: screener_sector
  Adding column: custom_sector
  Migrating existing data...
✅ Migration successful!
```

### Step 3: Run System Test

```bash
py test_bulk_scraper.py
```

**Or use the batch file:**
```bash
test_bulk_system.bat
```

**Expected Output:**
```
============================================================
TEST 1: Markdown Parser
============================================================
✅ SUCCESS: Parsed 128 sectors
Statistics:
  Total Sectors: 128
  Total Companies: 1237
  Avg Companies/Sector: 9.7
  
============================================================
SUMMARY
============================================================
  ✅ PASS - Markdown Parser
  ✅ PASS - Ticker Mapper
  ✅ PASS - Database Connection
  ✅ PASS - Scraper Initialization

Total: 4/4 tests passed

🎉 All tests passed! System is ready to use.
```

## Usage

### Option 1: Test Run (Recommended First!)

Scrape only 5 companies to test:

```bash
py bulk_sector_scraper.py --max-companies 5
```

**Or double-click:**
```
run_bulk_scraper_test.bat
```

**Time:** ~1 minute  
**Output:** 5 companies scraped

### Option 2: Scrape Specific Sectors

```bash
py bulk_sector_scraper.py --sectors "IT-Software" "Bank - Private"
```

**Time:** ~5-10 minutes  
**Output:** All companies in specified sectors

### Option 3: Full Scrape (All Companies)

```bash
py bulk_sector_scraper.py
```

**Or double-click:**
```
run_bulk_scraper.bat
```

**Time:** ~2.5 hours (first run)  
**Output:** All 1237 companies across 128 sectors

### Option 4: Update (Re-scrape Existing)

```bash
py bulk_sector_scraper.py --no-skip-existing
```

**Time:** ~2.5 hours  
**Output:** Updates all companies with latest data

## What You'll See

### Real-time Progress

```
================================================================================
Processing Sector: IT-Software
Companies in sector: 33
================================================================================

[1/33] Processing: Tata Consultancy Services
  Ticker: TCS
  Company Name: Tata Consultancy Services Ltd
  Inserted 270 rows into database
  ✅ Successfully scraped and stored

[2/33] Processing: Infosys
  Ticker: INFY
  Company Name: Infosys Ltd
  Inserted 265 rows into database
  ✅ Successfully scraped and stored

============================================================
Progress Update:
  Processed: 10 / 1237
  ✅ Successful: 9
  ❌ Failed: 1
  ⏭️  Skipped: 0
============================================================
```

### Final Summary

```
================================================================================
BULK SECTOR SCRAPER - FINAL SUMMARY
================================================================================
Duration: 2:15:30
Total Sectors: 128
Total Companies: 1237
✅ Successfully Scraped: 1150
❌ Failed Scrapes: 37
⏭️  Skipped (Already in DB): 50

Success Rate: 96.9%
================================================================================
```

## Checking Results

### Option 1: Query Database (SQL)

```sql
-- View all companies
SELECT DISTINCT ticker, company_name, custom_sector 
FROM quarterly_data 
ORDER BY custom_sector, ticker;

-- View data for specific company
SELECT * FROM quarterly_data 
WHERE ticker = 'TCS' 
ORDER BY quarter DESC, metric_name;

-- View sectors
SELECT DISTINCT custom_sector, COUNT(DISTINCT ticker) as companies
FROM quarterly_data 
GROUP BY custom_sector
ORDER BY custom_sector;
```

### Option 2: Python Script

```python
from database_handler import ScreenerDatabase

db = ScreenerDatabase()

# Get companies in a sector
companies = db.get_sector_all_companies("IT-Software")
print(f"IT-Software companies: {companies}")

# Get company data
data = db.get_company_data("TCS")
print(f"TCS has {len(data)} data points")

# Get specific metric
sales = db.get_quarter_value("TCS", "Sep-22", "Sales")
print(f"TCS Sales (Sep-22): {sales}")
```

### Option 3: Use Your Existing Tools

After scraping, use your existing GUI to view/update Excel:

```bash
py sector_updater_modern_gui.py
```

## Common Commands

```bash
# Test system
py test_bulk_scraper.py

# Test scrape (5 companies)
py bulk_sector_scraper.py --max-companies 5

# Scrape IT sector
py bulk_sector_scraper.py --sectors "IT-Software"

# Scrape banking
py bulk_sector_scraper.py --sectors "Bank - Private" "Bank - Public"

# Full scrape (all companies)
py bulk_sector_scraper.py

# Re-scrape everything
py bulk_sector_scraper.py --no-skip-existing

# Check logs
type logs\bulk_scraper_*.log
```

## Troubleshooting

### Issue: "No data parsed"
**Cause:** Markdown file not found  
**Fix:** Check that `Excel\Sector-wise_Companies.md` exists

### Issue: "Failed to scrape [Company]"
**Cause:** Wrong ticker or company not on screener.in  
**Fix:** Add correct mapping to `company_ticker_mappings.json`

```json
{
  "mappings": {
    "Company Name from Markdown": "CORRECT_TICKER"
  }
}
```

### Issue: "Database locked"
**Cause:** Another program using the database  
**Fix:** Close Excel, GUI tools, or other database connections

### Issue: Too many failures
**Cause:** Rate limiting from screener.in  
**Fix:** Increase delay in `bulk_sector_scraper.py`:

```python
# Find this line:
self.scraper = EnhancedScreenerScraper(delay_range=(3, 6))

# Change to:
self.scraper = EnhancedScreenerScraper(delay_range=(5, 10))
```

## Files Created

```
screener/
├── screener_data.db                 ← Database with all company data
├── logs/
│   └── bulk_scraper_*.log          ← Detailed logs
└── Excel/
    └── Sector-wise_Companies.md    ← Your input file (no changes)
```

## Next Steps

After scraping completes:

1. **View Data:** Use DB Browser for SQLite to explore `screener_data.db`
2. **Update Excel:** Run `py sector_updater_modern_gui.py`
3. **Custom Queries:** Write SQL or Python scripts to analyze data
4. **Automated Updates:** Schedule script to run weekly/monthly

## Performance Expectations

| Scope | Time | Database Size |
|-------|------|---------------|
| 5 companies (test) | 1 min | < 1 MB |
| 50 companies | 10 min | ~5 MB |
| 1 sector (avg) | 2-3 min | ~1 MB |
| 10 sectors | 20-30 min | ~10 MB |
| All 1237 companies | 2-3 hours | 60-80 MB |

## Best Practices

1. ✅ **Start Small:** Test with 5 companies first
2. ✅ **Test Sectors:** Pick 1-2 important sectors
3. ✅ **Monitor Logs:** Watch for errors
4. ✅ **Add Mappings:** Fix failed companies by adding tickers
5. ✅ **Run Off-Hours:** Less likely to hit rate limits
6. ✅ **Incremental:** Default behavior skips existing data

## Support

### Documentation
- `BULK_SCRAPER_GUIDE.md` - Detailed usage guide
- `SYSTEM_ARCHITECTURE.md` - Technical architecture
- `QUICK_START.md` - This file

### Logs
Check logs for detailed information:
```bash
type logs\bulk_scraper_20251109_*.log
```

### Database
Use [DB Browser for SQLite](https://sqlitebrowser.org/) to inspect:
- Download and install
- Open `screener_data.db`
- Browse `quarterly_data` table

---

**Ready to start? Run this:**

```bash
# Test first (recommended)
py test_bulk_scraper.py

# Then try with 5 companies
py bulk_sector_scraper.py --max-companies 5

# If successful, run full scrape
py bulk_sector_scraper.py
```

**Questions?** Check `BULK_SCRAPER_GUIDE.md` for detailed information.

