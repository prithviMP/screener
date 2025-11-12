# System Architecture - Bulk Sector Scraper

## Complete System Overview

```
┌────────────────────────────────────────────────────────────────────────────┐
│                          DATA FLOW ARCHITECTURE                            │
└────────────────────────────────────────────────────────────────────────────┘

[Excel Workbook]                [Markdown File]
     │                                │
     │ (Manual extraction)            │ (Sector-wise_Companies.md)
     │                                │
     └───────────────┬────────────────┘
                     │
                     ▼
          ┌──────────────────────┐
          │  Markdown Parser     │◄─── Parse sectors & companies
          │  (bulk_sector_       │
          │   scraper.py)        │
          └──────────┬───────────┘
                     │
                     ▼
          ┌──────────────────────┐
          │  Company Name        │◄─── Convert names to tickers
          │  → Ticker Mapper     │     (company_ticker_mappings.json)
          └──────────┬───────────┘
                     │
                     ▼
          ┌──────────────────────┐
          │  For Each Company:   │
          │  ┌────────────────┐  │
          │  │ Scraper        │  │◄─── Fetch from screener.in
          │  │ (enhanced_     │  │     https://www.screener.in/
          │  │  screener_     │  │     company/{TICKER}/
          │  │  scraper.py)   │  │     consolidated/#quarters
          │  └────────────────┘  │
          └──────────┬───────────┘
                     │
                     ▼
          ┌──────────────────────┐
          │  Extract Metrics:    │
          │  • Sales             │
          │  • EPS               │
          │  • Growth %          │
          │  • Profit margins    │
          │  • 15+ metrics       │
          │  • 12+ quarters      │
          └──────────┬───────────┘
                     │
                     ▼
          ┌──────────────────────┐
          │  Database Handler    │◄─── Store in SQLite
          │  (database_          │
          │   handler.py)        │
          └──────────┬───────────┘
                     │
                     ▼
          ┌──────────────────────┐
          │  screener_data.db    │
          │  • quarterly_data    │
          │  • sector_mappings   │
          └──────────┬───────────┘
                     │
                     ├─────────────────────┬─────────────────────┐
                     │                     │                     │
                     ▼                     ▼                     ▼
          ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
          │  Excel Updater   │  │  GUI Tools       │  │  API / Queries   │
          │  (existing)      │  │  (existing)      │  │  (custom)        │
          └──────────────────┘  └──────────────────┘  └──────────────────┘
```

## Database Schema

### Table: `quarterly_data`

```sql
CREATE TABLE quarterly_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT NOT NULL,                 -- e.g., "TCS"
    company_name TEXT,                    -- e.g., "Tata Consultancy Services Ltd"
    sector TEXT,                          -- Custom sector (your Excel sheet name)
    screener_sector TEXT,                 -- Original sector from screener.in
    custom_sector TEXT,                   -- Custom sector mapping
    quarter TEXT NOT NULL,                -- e.g., "Sep-22", "Dec-22"
    metric_name TEXT NOT NULL,            -- e.g., "Sales", "EPS"
    metric_value REAL,                    -- Numeric value
    scrape_timestamp DATETIME,            -- When scraped
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(ticker, quarter, metric_name, scrape_timestamp)
);

-- Indexes for fast queries
CREATE INDEX idx_ticker_quarter ON quarterly_data(ticker, quarter);
CREATE INDEX idx_sector ON quarterly_data(sector);
CREATE INDEX idx_scrape_timestamp ON quarterly_data(scrape_timestamp);
CREATE INDEX idx_ticker_sector ON quarterly_data(ticker, sector);
```

**Sample Data:**
```
ticker | company_name         | sector      | quarter | metric_name | metric_value | scrape_timestamp
-------|---------------------|-------------|---------|-------------|--------------|------------------
TCS    | Tata Consultancy... | IT-Software | Sep-22  | Sales       | 50,591.00    | 2025-11-09 20:00
TCS    | Tata Consultancy... | IT-Software | Sep-22  | EPS in Rs   | 25.50        | 2025-11-09 20:00
TCS    | Tata Consultancy... | IT-Software | Dec-22  | Sales       | 58,229.00    | 2025-11-09 20:00
```

### Table: `sector_mappings`

```sql
CREATE TABLE sector_mappings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    screener_sector TEXT NOT NULL UNIQUE,  -- Sector name from screener.in
    custom_sector TEXT NOT NULL,           -- Your custom Excel sheet name
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

**Sample Data:**
```
screener_sector     | custom_sector
--------------------|------------------
IT Services         | IT-Software
Private Banks       | Bank - Private
Pharmaceuticals     | Pharmaceuticals & Drugs
```

## Component Details

### 1. Markdown Parser (`MarkdownSectorParser`)

**Input:** `Excel\Sector-wise_Companies.md`

**Process:**
```python
## Artificial Intelligence (AI)

**Total Companies:** 24

1. Netweb Technologies
2. Intellect Design
3. Happiest Minds
...
```

**Output:**
```python
{
    "Artificial Intelligence (AI)": [
        "Netweb Technologies",
        "Intellect Design",
        "Happiest Minds",
        ...
    ],
    ...
}
```

### 2. Company Ticker Mapper (`CompanyTickerMapper`)

**Input:** Company names from markdown

**Mapping File:** `company_ticker_mappings.json`

**Process:**
```
"Tata Consultancy Services" → "TCS"
"HDFC Bank" → "HDFCBANK"
"Unknown Company Ltd" → "UNKNOWNCOMPANYLTD" (auto-generated)
```

**Fallback Logic:**
1. Check exact match in `company_ticker_mappings.json`
2. Try without suffixes (Ltd, Limited, etc.)
3. Auto-generate from company name (remove spaces, special chars)

### 3. Enhanced Screener Scraper (`EnhancedScreenerScraper`)

**URL Pattern:**
```
https://www.screener.in/company/{TICKER}/consolidated/#quarters
```

**Extracted Metrics:**
- **Sales Data:** Sales, Sales Growth (YoY %), Sales Growth (QoQ %)
- **Profit Data:** Operating Profit, Net Profit, Profit before tax
- **Margins:** OPM %, Tax %
- **EPS Data:** EPS in Rs, EPS Growth (YoY %), EPS Growth (QoQ %)
- **Other:** Expenses, Interest, Depreciation, Other Income
- **Banking:** Financing Profit, Financing Margin %, Gross NPA %

**Quarters:** Typically 12-15 quarters of historical data

**Rate Limiting:** 3-6 second delay between requests

### 4. Database Handler (`ScreenerDatabase`)

**Key Methods:**

```python
# Insert data
db.insert_quarterly_data([company_data])

# Get company data
db.get_company_data("TCS")

# Get sector data
db.get_sector_data("IT-Software")

# Get specific metric
db.get_quarter_value("TCS", "Sep-22", "Sales")
```

## File Structure

```
screener/
├── bulk_sector_scraper.py          ← Main scraper script
├── test_bulk_scraper.py            ← Test script
├── company_ticker_mappings.json    ← Ticker mappings
├── BULK_SCRAPER_GUIDE.md          ← User guide
├── SYSTEM_ARCHITECTURE.md          ← This file
│
├── Excel/
│   └── Sector-wise_Companies.md    ← Input: Company list
│
├── database_handler.py             ← Database operations
├── enhanced_screener_scraper.py    ← Web scraper
├── settings_manager.py             ← Settings management
│
├── screener_data.db                ← SQLite database
│
├── logs/
│   └── bulk_scraper_*.log          ← Execution logs
│
├── run_bulk_scraper.bat            ← Windows: Run full scrape
├── run_bulk_scraper_test.bat       ← Windows: Test run (5 companies)
└── test_bulk_system.bat            ← Windows: Run tests
```

## Execution Flow

### Test Run (Recommended First)

```bash
py test_bulk_scraper.py
```

**Steps:**
1. ✅ Test markdown parsing
2. ✅ Test ticker mapping
3. ✅ Test database connection
4. ✅ Test scraper initialization

### Actual Scraping

```bash
py bulk_sector_scraper.py --max-companies 5
```

**Steps for Each Company:**
1. Parse markdown → Get sector & company name
2. Map company name → Get ticker symbol
3. Check database → Skip if already exists
4. Scrape screener.in → Get quarterly data
5. Parse HTML → Extract all metrics
6. Store in database → Insert rows
7. Log progress → Update statistics
8. Wait 3-6 seconds → Rate limiting
9. Next company...

## Data Transformation

### From Screener.in (Web Page)

```html
<table>
  <thead>
    <tr><th>Sep 2022</th><th>Dec 2022</th><th>Mar 2023</th></tr>
  </thead>
  <tbody>
    <tr><td>Sales</td><td>50,591</td><td>58,229</td><td>59,162</td></tr>
    <tr><td>EPS</td><td>25.50</td><td>29.10</td><td>27.90</td></tr>
  </tbody>
</table>
```

### To Structured Data

```python
EnhancedQuarterlyData(
    ticker="TCS",
    company_name="Tata Consultancy Services Ltd",
    sector="IT-Software",
    quarters=["Sep 2022", "Dec 2022", "Mar 2023"],
    sales=[50591, 58229, 59162],
    eps=[25.50, 29.10, 27.90],
    ...
)
```

### To Database (Normalized)

```sql
-- Each metric-quarter combination becomes a row
INSERT INTO quarterly_data VALUES
('TCS', 'Tata...', 'IT-Software', 'Sep-22', 'Sales', 50591, '2025-11-09 20:00'),
('TCS', 'Tata...', 'IT-Software', 'Sep-22', 'EPS in Rs', 25.50, '2025-11-09 20:00'),
('TCS', 'Tata...', 'IT-Software', 'Dec-22', 'Sales', 58229, '2025-11-09 20:00'),
('TCS', 'Tata...', 'IT-Software', 'Dec-22', 'EPS in Rs', 29.10, '2025-11-09 20:00');
```

**Result:** ~225 rows per company (15 metrics × 15 quarters)

## Integration Points

### With Existing Systems

1. **Excel Updater** (`sector_updater_modern_gui.py`)
   - Reads from `screener_data.db`
   - Updates Excel sector sheets
   - Uses same database schema

2. **Settings Manager** (`settings_manager.py`)
   - Manages sector mappings
   - Stores custom configurations

3. **Signal Evaluator** (`signal_evaluator.py`)
   - Evaluates buy/sell signals
   - Uses database metrics

## Performance Characteristics

### Time Complexity

- **Parsing:** O(n) where n = lines in markdown
- **Ticker Mapping:** O(1) lookup (dictionary)
- **Scraping:** O(c) where c = companies (rate-limited)
- **Database Insert:** O(m × q) where m = metrics, q = quarters

### Space Complexity

**Per Company:**
- Metrics: ~18 metrics
- Quarters: ~15 quarters
- Rows: 18 × 15 = ~270 rows
- Size: ~10 KB

**All 1237 Companies:**
- Total Rows: 1237 × 270 = ~334,000 rows
- Database Size: ~60-80 MB
- Memory Usage: ~100-200 MB (during execution)

### Network Usage

- Request Size: ~2 KB
- Response Size: ~50-100 KB (HTML page)
- Per Company: ~100 KB
- All Companies: ~120 MB total download

## Error Handling

### Levels of Error Handling

1. **Network Errors:**
   - Timeout after 30 seconds
   - Retry logic (implicit in delay)
   - Log and continue to next company

2. **Parsing Errors:**
   - Try multiple selector patterns
   - Fallback to empty values
   - Log warning and continue

3. **Database Errors:**
   - Transaction rollback
   - Log error with stack trace
   - Continue to next company

4. **Rate Limiting:**
   - Automatic delays (3-6 seconds)
   - Exponential backoff (if needed)
   - Respect screener.in policies

### Recovery

**Failed Companies:**
- Logged in `failed_companies` list
- Can be re-run separately
- Add ticker mappings if needed

**Partial Success:**
- Already scraped companies are in database
- Re-run with `--skip-existing` (default)
- Only scrapes missing companies

## Security & Ethics

### Respectful Scraping

1. **Rate Limiting:** 3-6 seconds between requests
2. **User Agent:** Identifies as browser
3. **Public Data Only:** Uses publicly available data
4. **No Automation Abuse:** Reasonable request patterns
5. **Terms of Service:** Respect screener.in policies

### Data Privacy

- No personal data collected
- Only public financial metrics
- Local database storage
- No external data sharing

## Monitoring & Logging

### Log Levels

```python
INFO  - Progress updates, statistics
DEBUG - Detailed scraping data
WARN  - Non-critical issues (e.g., missing ticker mapping)
ERROR - Failed scrapes, exceptions
```

### Log Files

```
logs/bulk_scraper_20251109_201923.log
```

**Contents:**
- Start/end timestamps
- Each company processed
- Success/failure status
- Error messages with stack traces
- Final summary statistics

### Real-time Monitoring

```
[1/1237] Processing: Tata Consultancy Services
  Ticker: TCS
  Company Name: Tata Consultancy Services Ltd
  Inserted 270 rows into database
  ✅ Successfully scraped and stored

============================================================
Progress Update:
  Processed: 10 / 1237
  ✅ Successful: 9
  ❌ Failed: 1
  ⏭️  Skipped: 0
============================================================
```

## Extensibility

### Adding New Metrics

1. Update `EnhancedQuarterlyData` dataclass
2. Update `_extract_enhanced_quarterly_data()` method
3. Update database metric mapping
4. Database automatically stores new metrics

### Custom Sector Mappings

Edit `company_ticker_mappings.json`:
```json
{
  "mappings": {
    "Your Company": "TICKER",
    ...
  }
}
```

### Custom Processing

Extend `BulkSectorScraper`:
```python
class CustomScraper(BulkSectorScraper):
    def _scrape_and_store_company(self, ticker, name, sector):
        # Your custom logic
        result = super()._scrape_and_store_company(ticker, name, sector)
        # Post-processing
        return result
```

## Troubleshooting Guide

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "No data parsed" | Wrong file path | Check `Excel\Sector-wise_Companies.md` exists |
| "Failed to scrape" | Network/rate limit | Increase delay, check internet |
| "Database locked" | Another process using DB | Close other DB connections |
| "Wrong ticker" | Unmapped company | Add to `company_ticker_mappings.json` |

### Debug Mode

Enable detailed logging:
```python
logging.basicConfig(level=logging.DEBUG)
```

### Database Inspection

Use DB Browser for SQLite:
1. Open `screener_data.db`
2. Browse `quarterly_data` table
3. Run custom queries

---

**Version:** 1.0  
**Last Updated:** November 2025  
**Author:** AI Assistant  
**System:** Bulk Sector Scraper for Screener.in

