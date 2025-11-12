# Custom Sector Names Integration Plan

## Problem Statement

Currently the system has two conflicting sector naming systems:
1. **Screener.in Sectors**: "IT - Services", "Banks", "Pharmaceuticals & Biotechnology", etc. (70+ sectors)
2. **Workbook Sheet Names**: "IT", "Banking", "Pharma", "Energy", etc. (Custom simplified names)

**Current Issues:**
- Sector dropdown shows Screener.in sectors (not custom workbook sectors)
- Database stores Screener.in sector names
- When adding new ticker mappings, data gets stored with Screener.in sectors
- Confusion between sector names in dropdown vs actual sheet names

## Goal

Use **custom workbook sector names** throughout the system as the primary sector identifier.

## Current System Architecture

### 1. Sector Mapping System (ALREADY EXISTS!)
Located in: `settings_manager.py`

```python
class SettingsManager:
    def get_sector_mapping(self, screener_sector: str) -> str:
        """Get workbook sheet name for a Screener.in sector"""
        # Maps: "IT - Services" -> "IT"
        # Maps: "Banks" -> "Banking"
        
    def add_sector_mapping(self, screener_sector: str, workbook_sheet: str):
        """Add new mapping"""
```

File: `screener/data/sector_mappings.json` (auto-created)
```json
{
  "IT - Services": "IT",
  "IT - Software": "IT",
  "Banks": "Banking",
  "Pharmaceuticals & Biotechnology": "Pharma",
  "Oil": "Energy",
  "Petroleum Products": "Energy"
}
```

### 2. Database Schema

**Table: `quarterly_data`**
```sql
CREATE TABLE quarterly_data (
    id INTEGER PRIMARY KEY,
    ticker TEXT,
    company_name TEXT,
    sector TEXT,  -- Currently stores Screener.in sector
    quarter TEXT,
    metric_name TEXT,
    metric_value REAL,
    screener_sector TEXT,  -- NEW: Will store original Screener.in sector
    custom_sector TEXT,    -- NEW: Will store custom workbook sector
    ...
)
```

### 3. Key Files to Modify

1. **`sector_updater_desktop_gui.py`** - Dropdown population
2. **`database_handler.py`** - Database queries
3. **`enhanced_screener_scraper.py`** - Data scraping
4. **`trigger_scraping.py`** - Scraping workflow
5. **`query_database_api.py`** - VBA database queries
6. **VBA Modules** - Excel integration

## Implementation Plan

### Phase 1: Database Schema Update

#### Step 1.1: Add New Columns
```python
# In database_handler.py or migration script
ALTER TABLE quarterly_data ADD COLUMN screener_sector TEXT;
ALTER TABLE quarterly_data ADD COLUMN custom_sector TEXT;
```

#### Step 1.2: Migrate Existing Data
```python
# Migration script
# 1. Copy existing 'sector' values to 'screener_sector'
UPDATE quarterly_data SET screener_sector = sector;

# 2. Map all existing data using sector_mappings.json
# For each row, lookup mapping and set custom_sector
```

#### Step 1.3: Update sector column to custom_sector
```python
# After migration complete, update sector to be custom
UPDATE quarterly_data SET sector = custom_sector;
```

### Phase 2: Update Data Ingestion

#### Step 2.1: Modify Scraper
**File: `enhanced_screener_scraper.py`**

```python
class EnhancedQuarterlyData:
    def __init__(self, ...):
        self.sector = None  # Screener.in sector
        self.custom_sector = None  # Workbook sector
        self.settings_manager = SettingsManager()
    
    def _parse_data(self, data):
        # Get screener sector
        screener_sector = data.get('sector', '')
        self.sector = screener_sector
        
        # Map to custom sector
        self.custom_sector = self.settings_manager.get_sector_mapping(screener_sector)
        
        # If no mapping exists, use screener sector as-is
        if not self.custom_sector:
            self.custom_sector = screener_sector
```

#### Step 2.2: Modify Database Insertion
**File: `database_handler.py`**

```python
def insert_quarterly_data(self, quarterly_data: EnhancedQuarterlyData):
    """Insert with both screener_sector and custom_sector"""
    
    for metric_name, quarters_data in quarterly_data.metrics.items():
        for quarter, value in quarters_data.items():
            self.cursor.execute("""
                INSERT OR REPLACE INTO quarterly_data 
                (ticker, company_name, sector, screener_sector, custom_sector, 
                 quarter, metric_name, metric_value, scrape_timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                quarterly_data.ticker,
                quarterly_data.company_name,
                quarterly_data.custom_sector,  # Primary sector = custom
                quarterly_data.sector,          # Keep original
                quarterly_data.custom_sector,   # Custom sector
                quarter,
                metric_name,
                value,
                quarterly_data.scrape_timestamp
            ))
```

### Phase 3: Update Sector Dropdown

#### Step 3.1: Get Custom Sectors from Workbook
**File: `sector_updater_desktop_gui.py`**

```python
def load_available_sectors(self):
    """Load sectors from Excel workbook sheets"""
    try:
        db = ScreenerDatabase()
        
        # Option 1: Get distinct custom sectors from database
        sectors = db.get_all_custom_sectors()  # NEW method
        
        # Option 2: Get sheet names from workbook
        # wb = xw.Book('excel_frontend/MYBINIYOGEXCEL.xlsm')
        # sectors = [sheet.name for sheet in wb.sheets 
        #            if sheet.name not in ['Facts_Queries', 'Dashboard', ...]]
        
        self.available_sectors = sorted(sectors)
        
        # Update dropdown
        if hasattr(self, 'sector_combo'):
            self.sector_combo['values'] = self.available_sectors
            
    except Exception as e:
        logger.error(f"Error loading sectors: {e}")
```

#### Step 3.2: Add Database Method
**File: `database_handler.py`**

```python
def get_all_custom_sectors(self) -> List[str]:
    """Get all distinct custom sectors from database"""
    cursor = self.conn.cursor()
    cursor.execute("""
        SELECT DISTINCT custom_sector 
        FROM quarterly_data 
        WHERE custom_sector IS NOT NULL
        ORDER BY custom_sector
    """)
    return [row[0] for row in cursor.fetchall()]
```

### Phase 4: Update "Add Company" Workflow

#### Step 4.1: Modify Add Company Dialog
**File: `sector_updater_desktop_gui.py`**

```python
def add_company_to_sector(self):
    """When adding new ticker"""
    ticker = self.ticker_entry.get().strip().upper()
    custom_sector = self.add_sector_var.get()  # User selects: "IT", "Banking", etc.
    
    # 1. Scrape data from Screener.in
    scraper = EnhancedScreenerScraper()
    data = scraper.get_company_data(ticker)
    
    # 2. Data will have screener_sector (from Screener.in)
    screener_sector = data.sector  # e.g., "IT - Services"
    
    # 3. Check if mapping exists for this screener_sector -> custom_sector
    existing_mapping = self.settings_manager.get_sector_mapping(screener_sector)
    
    # 4. If no mapping, create one
    if not existing_mapping or existing_mapping != custom_sector:
        self.settings_manager.add_sector_mapping(screener_sector, custom_sector)
        logger.info(f"Created mapping: {screener_sector} -> {custom_sector}")
    
    # 5. Set custom sector and save
    data.custom_sector = custom_sector
    db.insert_quarterly_data(data)
    
    # 6. Update sector sheet
    self.update_sector_sheet(custom_sector)
```

### Phase 5: Update VBA Integration

#### Step 5.1: Update Database Query
**File: `query_database_api.py`**

```python
def get_sector_data_json(sector: str, db_path: str = None) -> dict:
    """Query by custom sector (workbook sector name)"""
    
    cursor.execute("""
        SELECT DISTINCT quarter 
        FROM quarterly_data 
        WHERE custom_sector = ?  -- Changed from 'sector'
        ORDER BY quarter
    """, (sector,))
```

#### Step 5.2: Update VBA Queries
**File: `VBA_Modules/DatabaseQueries.bas`**

No changes needed - VBA passes sector name, Python handles the rest.

### Phase 6: Update All Database Queries

Replace all queries that use `WHERE sector = ?` with `WHERE custom_sector = ?`:

**Files to update:**
- `database_handler.py` - All sector queries
- `query_database_api.py` - API queries
- `sector_updater_gui.py` - GUI queries
- `trigger_scraping.py` - Trigger workflows

### Phase 7: Backward Compatibility

Keep `screener_sector` column for reference:
- Know original Screener.in sector
- Can rebuild mappings if needed
- Useful for debugging

## Migration Steps (Execution Order)

1. **Backup database**: Copy `screener_data.db` to `screener_data_backup.db`

2. **Run migration script**:
   ```python
   python screener/migrate_to_custom_sectors.py
   ```
   This will:
   - Add new columns
   - Load existing mappings from `sector_mappings.json`
   - Migrate existing data
   - Verify migration

3. **Update code** (all files listed in Phase 2-6)

4. **Test with one sector**:
   - Update IT sector
   - Verify data appears correctly
   - Check dropdown shows "IT" not "IT - Services"

5. **Update remaining sectors**

6. **Create/update mappings** for all Screener.in sectors used

## Mapping Strategy

### Core Workbook Sectors
```json
{
  "IT - Services": "IT",
  "IT - Software": "IT",
  "IT - Hardware": "IT",
  "Banks": "Banking",
  "Financial Technology (Fintech)": "Banking",
  "Pharmaceuticals & Biotechnology": "Pharma",
  "Healthcare Services": "Pharma",
  "Healthcare Equipment & Supplies": "Pharma",
  "Oil": "Energy",
  "Gas": "Energy",
  "Petroleum Products": "Energy",
  "Consumable Fuels": "Energy",
  "Power": "Energy",
  "Food Products": "FMCG",
  "Beverages": "FMCG",
  "Household Products": "FMCG",
  "Personal Products": "FMCG",
  "Diversified FMCG": "FMCG",
  "Automobiles": "Auto",
  "Auto Components": "Auto",
  "Agricultural, Commercial & Construction Vehicles": "Auto",
  "Aerospace & Defense": "Defence"
}
```

### Handling Unmapped Sectors

1. **Option A**: Create "Others" sheet for unmapped sectors
2. **Option B**: Prompt user to create mapping when adding new ticker
3. **Option C**: Use Screener.in sector name as-is (create new sheet)

**Recommended**: Option B - Prompt user during "Add Company"

## Benefits

1. **User-Friendly**: Dropdown shows "IT", "Banking", "Pharma" (familiar names)
2. **Flexible**: Easy to group multiple Screener sectors into one workbook sector
3. **Database Organized**: All queries use consistent custom sectors
4. **Maintainable**: Mappings stored in JSON file, easy to edit
5. **Backward Compatible**: Keep screener_sector for reference

## Testing Checklist

- [ ] Database migration completes without errors
- [ ] Dropdown shows custom sector names
- [ ] Adding new ticker creates/updates mapping
- [ ] Sector sheet updates with correct data
- [ ] VBA queries return correct data
- [ ] Multiple Screener sectors map to same custom sector
- [ ] New unmapped sectors handled gracefully
- [ ] Existing data still accessible

## Files Checklist

### Phase 1: Database
- [ ] `migrate_to_custom_sectors.py` (NEW)
- [ ] `database_handler.py` (MODIFY)

### Phase 2: Data Ingestion
- [ ] `enhanced_screener_scraper.py` (MODIFY)
- [ ] `database_handler.py` (MODIFY insert_quarterly_data)

### Phase 3: GUI
- [ ] `sector_updater_desktop_gui.py` (MODIFY dropdown)
- [ ] `sector_updater_gui.py` (MODIFY dropdown)

### Phase 4: Queries
- [ ] `query_database_api.py` (MODIFY all sector queries)
- [ ] `database_handler.py` (MODIFY all sector queries)

### Phase 5: Settings
- [ ] `settings_manager.py` (already exists, no changes)
- [ ] `data/sector_mappings.json` (auto-created)

### Phase 6: Documentation
- [ ] This plan document
- [ ] Update README files
- [ ] Update user guides

## Next Steps

1. Review and approve this plan
2. Create migration script
3. Test migration on backup database
4. Implement code changes file by file
5. Test each change incrementally
6. Deploy to production

## Rollback Plan

If issues occur:
1. Restore `screener_data_backup.db`
2. Revert code changes
3. Fix issues
4. Re-run migration

---

**Status**: Planning Phase
**Last Updated**: 2025-11-08
**Owner**: Development Team

