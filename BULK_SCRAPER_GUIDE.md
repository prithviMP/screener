# Bulk Sector Scraper Guide

## Overview

This system automatically scrapes financial data from screener.in for all companies listed in your `Sector-wise_Companies.md` file and stores it in your database.

## How It Works

### 1. Data Storage Architecture

**Database: `screener_data.db`**

```
┌─────────────────────────────────────────────────────────┐
│               quarterly_data table                      │
├─────────────────────────────────────────────────────────┤
│ • ticker (e.g., "TCS")                                 │
│ • company_name (e.g., "Tata Consultancy Services")    │
│ • sector (e.g., "IT-Software")                         │
│ • screener_sector (original from screener.in)         │
│ • custom_sector (your custom sector name)             │
│ • quarter (e.g., "Sep-22")                            │
│ • metric_name (e.g., "Sales", "EPS")                  │
│ • metric_value (e.g., 1000.50)                        │
│ • scrape_timestamp                                     │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│             sector_mappings table                       │
├─────────────────────────────────────────────────────────┤
│ • screener_sector (from screener.in)                  │
│ • custom_sector (your Excel sheet name)               │
└─────────────────────────────────────────────────────────┘
```

**Metrics Stored:**
- Sales
- Sales Growth (YoY %)
- Sales Growth (QoQ %)
- Expenses
- Operating Profit
- OPM %
- Other Income
- Interest
- Depreciation
- Profit before tax
- Tax %
- Net Profit
- EPS in Rs
- EPS Growth (YoY %)
- EPS Growth (QoQ %)
- Gross NPA % (for banks)

### 2. Data Flow

```
Sector-wise_Companies.md
         ↓
   Parse sectors & companies
         ↓
   Convert company names to tickers
         ↓
   For each company:
     → Scrape from screener.in
     → Extract quarterly data
     → Store in database
         ↓
   Database (screener_data.db)
         ↓
   Excel sheets (via existing tools)
```

## Usage

### Basic Usage - Scrape All Companies

```bash
py bulk_sector_scraper.py
```

This will:
- Parse all sectors from `Excel\Sector-wise_Companies.md`
- Scrape all companies (skipping those already in database)
- Store data in `screener_data.db`

### Advanced Usage

#### Scrape Specific Sectors Only

```bash
py bulk_sector_scraper.py --sectors "IT-Software" "Bank - Private" "Pharmaceuticals & Drugs"
```

#### Test with Limited Companies

```bash
py bulk_sector_scraper.py --max-companies 10
```

#### Re-scrape Companies Already in Database

```bash
py bulk_sector_scraper.py --no-skip-existing
```

#### Use Custom Paths

```bash
py bulk_sector_scraper.py --md-file "custom_path\companies.md" --db-file "custom_data.db"
```

### Complete Command Options

```bash
py bulk_sector_scraper.py [OPTIONS]

Options:
  --md-file PATH          Path to markdown file (default: Excel\Sector-wise_Companies.md)
  --db-file PATH          Path to database file (default: screener_data.db)
  --sectors NAME [NAME...] Specific sectors to scrape
  --max-companies N       Maximum number of companies to scrape
  --no-skip-existing      Re-scrape companies already in database
```

## Company Name to Ticker Mapping

The scraper automatically converts company names to ticker symbols. You can improve accuracy by adding mappings to `company_ticker_mappings.json`:

```json
{
  "mappings": {
    "Tata Consultancy Services": "TCS",
    "HDFC Bank": "HDFCBANK",
    "Your Company Name": "TICKER"
  }
}
```

### Finding Tickers

1. Go to https://www.screener.in/
2. Search for the company
3. The URL will show the ticker: `https://www.screener.in/company/TICKER/`

## Examples

### Example 1: Scrape IT Sector

```bash
py bulk_sector_scraper.py --sectors "IT-Software"
```

**Output:**
```
================================================================================
BULK SECTOR SCRAPER - Starting
================================================================================
Parsing markdown file: Excel\Sector-wise_Companies.md
Parsed sector 'IT-Software': 33 companies
Total sectors parsed: 1
Total companies found: 33

================================================================================
Processing Sector: IT-Software
Companies in sector: 33
================================================================================

[1/33] Processing: Tata Consultancy Services
  Ticker: TCS
  Company Name: Tata Consultancy Services Ltd
  Inserted 450 rows into database
  ✅ Successfully scraped and stored

[2/33] Processing: Infosys
  Ticker: INFY
  Company Name: Infosys Ltd
  Inserted 435 rows into database
  ✅ Successfully scraped and stored
...
```

### Example 2: Test Run (10 Companies Only)

```bash
py bulk_sector_scraper.py --max-companies 10
```

This will scrape only the first 10 companies across all sectors for testing.

### Example 3: Scrape Banking Sectors

```bash
py bulk_sector_scraper.py --sectors "Bank - Private" "Bank - Public"
```

## Monitoring Progress

### Real-Time Logs

All activity is logged to:
- **Console**: Real-time progress
- **Log File**: `logs/bulk_scraper_YYYYMMDD_HHMMSS.log`

### Progress Updates

Every 10 companies, you'll see:
```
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

## Troubleshooting

### Common Issues

**Issue: "No data returned from scraper"**
- Solution: Check if the ticker is correct
- Verify the company exists on screener.in
- Add correct mapping to `company_ticker_mappings.json`

**Issue: "Failed to scrape"**
- Solution: Network/rate limiting issue
- The script has automatic delays (3-6 seconds between requests)
- For persistent failures, increase delay in code: `delay_range=(5, 10)`

**Issue: "Company already exists, skipping"**
- This is normal behavior (prevents duplicate data)
- To re-scrape: Use `--no-skip-existing` flag

### Rate Limiting

Screener.in may throttle requests if too fast. The scraper includes:
- Random delays (3-6 seconds) between requests
- Automatic retry logic
- Session management

**Adjust delays if needed:**
Edit `bulk_sector_scraper.py`, line with `EnhancedScreenerScraper`:
```python
self.scraper = EnhancedScreenerScraper(delay_range=(5, 10))  # Increase delay
```

## Integration with Existing Tools

After scraping, use your existing tools to update Excel:

### 1. Update Excel Sheets
```bash
py sector_updater_modern_gui.py
```

### 2. Or Use Automation
Your existing automation tools will work with the newly scraped data.

## Database Queries

### Check Scraped Data

**View companies in a sector:**
```sql
SELECT DISTINCT ticker, company_name 
FROM quarterly_data 
WHERE custom_sector = 'IT-Software'
ORDER BY ticker;
```

**View quarters available for a company:**
```sql
SELECT DISTINCT quarter 
FROM quarterly_data 
WHERE ticker = 'TCS'
ORDER BY quarter DESC;
```

**Get specific metric:**
```sql
SELECT quarter, metric_value 
FROM quarterly_data 
WHERE ticker = 'TCS' 
  AND metric_name = 'Sales'
ORDER BY quarter DESC;
```

## Performance Expectations

### Timing Estimates

- **Single Company**: 3-8 seconds (including delay)
- **10 Companies**: ~1 minute
- **100 Companies**: ~10 minutes
- **1000 Companies**: ~2 hours
- **All 1237 Companies**: ~2.5 hours (first run)

### Database Size

- Each company: ~15 quarters × 15-18 metrics = ~225-270 rows
- All 1237 companies: ~280,000-330,000 rows
- Database size: ~50-80 MB

## Best Practices

1. **Start Small**: Test with `--max-companies 5` first
2. **Test Specific Sectors**: Use `--sectors` for sectors you care about most
3. **Monitor Logs**: Watch for failed companies and add ticker mappings
4. **Run During Off-Hours**: Less likely to hit rate limits
5. **Incremental Updates**: Use default behavior (skip existing) for updates

## Extending the System

### Add More Company Mappings

Edit `company_ticker_mappings.json`:
```json
{
  "mappings": {
    "New Company Ltd": "NEWCO",
    "Another Firm": "ANOTHER"
  }
}
```

### Custom Processing

You can extend `BulkSectorScraper` class:
```python
class CustomBulkScraper(BulkSectorScraper):
    def _scrape_and_store_company(self, ticker, company_name, sector):
        # Your custom logic here
        result = super()._scrape_and_store_company(ticker, company_name, sector)
        # Additional processing
        return result
```

## Support

### Log Files

Check log files for detailed information:
```
logs/
  └── bulk_scraper_20251109_201923.log
```

### Database Tools

Use DB Browser for SQLite to inspect:
```
screener_data.db
```

## Quick Reference

```bash
# Scrape everything (skip existing)
py bulk_sector_scraper.py

# Test with 5 companies
py bulk_sector_scraper.py --max-companies 5

# Scrape specific sectors
py bulk_sector_scraper.py --sectors "IT-Software" "Banking"

# Re-scrape everything (including existing)
py bulk_sector_scraper.py --no-skip-existing

# Check logs
type logs\bulk_scraper_*.log
```

---

**Last Updated**: November 2025

