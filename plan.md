# Quarterly Data Automation System - Project Plan

## Project Overview

**Project Name**: Quarterly Data Automation (Excel/Screener) v3 - Simple Client Version  
**Owner**: myBiniyog (SEBI-Registered Research Analyst)  
**Goal**: Create an automated Excel workbook that updates quarterly Sales and EPS data, calculates YoY/QoQ metrics, generates trading signals, and provides a secure dashboard for signal monitoring.

## Core Requirements Analysis

### Primary Objectives
1. **Automated Data Updates**: Fetch quarterly Sales and EPS data from Screener.in automatically
2. **Dynamic Calculations**: Auto-calculate YoY/QoQ percentages using Excel formulas
3. **Signal Generation**: Generate BUY/SELL/OTHER signals based on last two quarters
4. **Centralized Dashboard**: Single view showing all current signals with navigation
5. **Security Implementation**: Two-layer password protection system
6. **Extensibility**: Easy addition of new metrics without breaking existing functionality

### Key Features
- **No Manual Work**: Fully automated data fetching and processing
- **Auto New Quarters**: Automatic column addition for new quarters
- **Formula-Based Calculations**: YoY/QoQ calculations using Excel formulas
- **Centralized Signal Logic**: Single master function for all signal calculations
- **Click-to-Navigate**: Dashboard links to specific stocks in sector sheets
- **Password Protection**: Viewer and Editor password layers
- **Scheduled Refresh**: Daily updates at 06:00 IST

## Technology Stack

### Hybrid Architecture: Python Backend + Excel Frontend

#### Backend (Python) - Data Scraping & Processing
- **Python 3.8+**: Core programming language
- **Selenium WebDriver**: For JavaScript-heavy websites like Screener.in
- **BeautifulSoup4**: HTML parsing and data extraction
- **Pandas**: Data manipulation and normalization
- **Requests**: HTTP requests and session management
- **Schedule**: Automated execution and scheduling
- **Logging**: Comprehensive error handling and monitoring

#### Frontend (Excel) - Display & User Interface
- **File Format**: .xlsm (macro-enabled workbook)
- **Excel Version**: Microsoft 365 (for modern functions like LAMBDA, TAKE, XLOOKUP)
- **Power Query**: For CSV data import and transformation
- **Dynamic Arrays**: For flexible data layout and calculations
- **VBA Macros**: For security, navigation, and automation

#### Data Flow Architecture
```
Screener.in → Python Scraper → CSV/JSON Files → Excel Power Query → Dashboard
     ↓              ↓              ↓              ↓              ↓
  Web Data    Data Processing   Normalized    Excel Import   User Interface
```

#### Data Sources & Fallbacks
- **Primary**: Screener.in (via Python Selenium scraping)
- **Fallback 1**: CSV exports (manual or semi-automated)
- **Fallback 2**: Alternative data sources (NSE/BSE APIs)
- **Data Format**: Normalized quarterly data (Ticker | Sector | QuarterEnd | Sales | EPS | Extra Metrics)

### Security Implementation
- **Sheet Protection**: Hide formulas and lock cells
- **Workbook Protection**: Protect structure
- **VBA Security**: Password prompts and access control
- **Named Ranges**: Store passwords securely

## System Architecture

### Workbook Structure
```
QuarterlyDataAutomation.xlsm
├── Dashboard (Visible to all)
├── Sector Sheets (Hidden, password-protected)
│   ├── Defence
│   ├── Banking
│   ├── FMCG
│   └── [Other Sectors]
├── Config_Tickers (Configuration)
├── Config_Metrics (Configuration)
├── Logic (Hidden, formula definitions)
├── Facts/Queries (Data storage)
└── Log (System logging)
```

### Data Flow
1. **Data Ingestion**: Power Query fetches from Screener.in
2. **Data Normalization**: Transform to standardized format
3. **Sheet Population**: Update sector sheets with new data
4. **Calculation**: Auto-calculate YoY/QoQ percentages
5. **Signal Generation**: Apply master signal logic
6. **Dashboard Update**: Refresh signal tables

## Python Backend Implementation Details

### Core Python Scripts Required

#### 1. **Main Scraper (`screener_scraper.py`)**
```python
# Key components:
- Selenium WebDriver setup with Chrome/Firefox
- Anti-detection measures (user agents, delays, proxies)
- Screener.in page navigation and data extraction
- Error handling and retry logic
- Data validation and cleaning
```

#### 2. **Data Processor (`data_processor.py`)**
```python
# Key components:
- HTML parsing with BeautifulSoup
- Data normalization and formatting
- CSV/JSON export functionality
- Data versioning and backup
- Quality checks and validation
```

#### 3. **Scheduler (`scheduler.py`)**
```python
# Key components:
- Cron job setup for daily execution
- Email notifications for failures
- Manual execution capabilities
- Logging and monitoring
```

#### 4. **Configuration (`config.py`)**
```python
# Key components:
- Ticker list management
- Screener.in URL patterns
- Output file paths
- Email settings for notifications
- Retry and timeout configurations
```

### Technical Challenges & Solutions

#### **Challenge 1: Screener.in Anti-Bot Protection**
- **Solution**: Use Selenium with realistic browser behavior
- **Implementation**: Random delays, user agent rotation, proxy support
- **Fallback**: Manual CSV export process

#### **Challenge 2: Dynamic Content Loading**
- **Solution**: Explicit waits and element detection
- **Implementation**: WebDriverWait with expected conditions
- **Fallback**: Screenshot debugging and manual inspection

#### **Challenge 3: Data Structure Changes**
- **Solution**: Robust parsing with multiple selectors
- **Implementation**: Try-catch blocks with fallback selectors
- **Fallback**: Manual data mapping updates

#### **Challenge 4: Rate Limiting & IP Blocking**
- **Solution**: Respectful scraping with delays
- **Implementation**: 2-5 second delays between requests
- **Fallback**: Proxy rotation and distributed execution

### Dependencies & Installation

```bash
# Python packages required:
pip install selenium beautifulsoup4 pandas requests schedule
pip install openpyxl xlwings  # For Excel integration
pip install python-dotenv     # For configuration management
pip install loguru            # For enhanced logging
```

### File Structure
```
scrapper-screener/
├── python_backend/
│   ├── screener_scraper.py
│   ├── data_processor.py
│   ├── scheduler.py
│   ├── config.py
│   ├── requirements.txt
│   └── logs/
├── excel_frontend/
│   ├── QuarterlyDataAutomation.xlsm
│   └── data/
│       ├── quarterly_data.csv
│       └── backup/
└── plan.md
```

## Detailed Implementation Plan

### Phase 1: Foundation Setup (Days 1-2)
**Objective**: Create basic workbook structure and configuration

#### Tasks:
1. **Workbook Creation**
   - Create .xlsm file with all required sheets
   - Set up proper sheet order and naming
   - Configure initial sheet visibility (Dashboard visible, others hidden)

2. **Configuration Tables**
   - **Config_Tickers**: Sector | Ticker | Company Name | Screener URL | Exchange Code
   - **Config_Metrics**: Metric Name | Screener Field | Target Row Label | Include
   - Add data validation and dropdown lists

3. **Basic Layout Setup**
   - Create sector sheet templates
   - Set up column structure (quarters as columns)
   - Define row structure (Sales, YoY%, QoQ%, EPS, etc.)

### Phase 2: Python Backend Development (Days 3-5)
**Objective**: Create robust data scraping and processing system

#### Tasks:
1. **Python Environment Setup**
   - Install Python 3.8+ and required packages
   - Set up virtual environment and dependencies
   - Configure logging and error handling
   - Create project structure and configuration files

2. **Web Scraping Implementation**
   - Research Screener.in page structure and data patterns
   - Implement Selenium-based scraper with proper wait times
   - Add anti-detection measures (user agents, delays, proxies)
   - Handle JavaScript-rendered content and dynamic loading
   - Implement retry logic and error recovery

3. **Data Processing Pipeline**
   - Parse HTML and extract quarterly financial data
   - Normalize data format (Ticker | Sector | QuarterEnd | Sales | EPS)
   - Validate data quality and handle missing values
   - Export to CSV/JSON format for Excel consumption
   - Implement data versioning and backup

4. **Scheduling & Automation**
   - Set up cron job (Linux/Mac) or Task Scheduler (Windows)
   - Implement daily 06:00 IST execution
   - Add email notifications for failures
   - Create manual execution scripts

### Phase 3: Excel Data Integration (Days 6-7)
**Objective**: Connect Excel to Python-generated data

#### Tasks:
1. **Power Query Setup**
   - Create Power Query connections to CSV files
   - Set up automatic refresh on file open
   - Implement data transformation and cleaning
   - Add error handling for missing files

2. **Data Import Pipeline**
   - Configure CSV import from Python output folder
   - Set up data validation and quality checks
   - Implement incremental data updates
   - Create backup and rollback mechanisms

### Phase 4: Dynamic Layout & Calculations (Days 8-9)
**Objective**: Create flexible sector sheets with automatic calculations

#### Tasks:
1. **Sector Sheet Layout**
   - Implement dynamic column generation for quarters
   - Create stock data blocks with named ranges
   - Set up formula-based YoY/QoQ calculations

2. **Named Range System**
   - Create `Sales_Series_<TICKER>` ranges
   - Create `EPS_Series_<TICKER>` ranges
   - Set up anchor cells for each stock

3. **Formula Implementation**
   - YoY calculation: `(Current - Previous Year) / Previous Year * 100`
   - QoQ calculation: `(Current - Previous Quarter) / Previous Quarter * 100`
   - Error handling with IFERROR functions

### Phase 5: Signal Engine (Days 10-11)
**Objective**: Implement centralized signal generation system

#### Tasks:
1. **Master Signal Function**
   - Create `MySignal()` LAMBDA function in Logic sheet
   - Implement basic signal logic (placeholder)
   - Create `MySignalReason()` function for explanations

2. **Signal Integration**
   - Connect signal formulas to each stock
   - Use `TAKE()` function to get last two quarters
   - Implement NA handling for insufficient data

3. **Signal Testing**
   - Test with sample data
   - Verify signal updates with new quarters
   - Ensure centralized logic updates all signals

### Phase 5: Dashboard Development (Days 9-10)
**Objective**: Create central dashboard with signal tables and navigation

#### Tasks:
1. **Signal Tables**
   - Create BUY/SELL/OTHER tables using FILTER()
   - Implement dynamic filtering based on current signals
   - Add columns: Stock | Sector | Latest Quarter | Reason

2. **Navigation System**
   - Create clickable links for each stock
   - Implement `OpenStock()` macro
   - Add password prompt functionality

3. **Dashboard Features**
   - Add refresh timestamp display
   - Create manual refresh button
   - Implement status indicators

### Phase 6: Security Implementation (Days 11-12)
**Objective**: Implement two-layer password protection system

#### Tasks:
1. **Layer 1 - Viewer Password**
   - Hide all non-Dashboard sheets
   - Implement password prompt on sheet access
   - Create temporary sheet visibility system
   - Add auto-hide functionality

2. **Layer 2 - Editor Password**
   - Lock and hide all formulas
   - Create `UnlockForEdit()` and `LockDown()` macros
   - Implement formula editing workflow
   - Add password storage in named ranges

3. **Security Features**
   - Disable right-click on protected sheets
   - Prevent selection of locked cells
   - Add watermarks and headers
   - Implement idle timeout

### Phase 7: VBA Macros & Automation (Days 13-14)
**Objective**: Create comprehensive macro system for navigation and automation

#### Tasks:
1. **Navigation Macros**
   - `OpenStock(sector, ticker)`: Open specific stock with password
   - `ResetWorkbook()`: Hide all sheets and return to Dashboard
   - `RefreshData()`: Trigger data refresh and recalculation

2. **Security Macros**
   - `UnlockForEdit()`: Temporary unlock for editing
   - `LockDown()`: Re-protect all sheets
   - `Auto_Open()`: Startup security enforcement
   - `Auto_Close()`: Cleanup on workbook close

3. **Utility Macros**
   - Idle timer implementation
   - Error handling and logging
   - Backup creation functionality

### Phase 8: Scheduling & Automation (Days 15-16)
**Objective**: Implement automated refresh and scheduling

#### Tasks:
1. **Refresh System**
   - Create manual refresh button
   - Implement Power Query refresh automation
   - Add refresh status indicators

2. **Scheduling Options**
   - Office Scripts implementation
   - Power Automate integration
   - Task Scheduler setup (Windows)
   - CSV fallback scheduling

3. **Error Handling**
   - Implement retry logic
   - Create error logging system
   - Add notification system for failures

### Phase 9: Logging & Backup (Days 17-18)
**Objective**: Implement comprehensive logging and backup system

#### Tasks:
1. **Logging System**
   - Create Log sheet with timestamp tracking
   - Log refresh status and errors
   - Track signal changes and updates
   - Monitor data quality metrics

2. **Backup System**
   - Daily snapshot creation
   - Version management
   - Rollback functionality
   - Storage management

3. **Monitoring**
   - Data quality checks
   - Performance monitoring
   - Error rate tracking

### Phase 10: Testing & Documentation (Days 19-20)
**Objective**: Comprehensive testing and documentation

#### Tasks:
1. **Testing**
   - New quarter simulation
   - Password security testing
   - Signal logic changes
   - Metric addition testing
   - Error scenario testing

2. **Documentation**
   - Create comprehensive runbook
   - Add screenshots and step-by-step guides
   - Document troubleshooting procedures
   - Create user manual

3. **Handover**
   - 30-minute walkthrough session
   - Source code documentation
   - 2-week bug-fix window
   - User training materials

## Detailed Task Breakdown

### Immediate Next Steps (Priority 1)
1. **Create Excel Workbook Structure**
   - Set up all required sheets
   - Configure initial layout
   - Implement basic formatting

2. **Develop Power Query Connections**
   - Research Screener.in data structure
   - Create data fetching functions
   - Implement error handling

3. **Build Configuration System**
   - Create Config_Tickers table
   - Set up Config_Metrics table
   - Add data validation

### Secondary Tasks (Priority 2)
1. **Implement Signal Engine**
   - Create master signal function
   - Connect to all stocks
   - Test signal generation

2. **Build Dashboard Interface**
   - Create signal tables
   - Implement navigation
   - Add refresh functionality

3. **Develop Security System**
   - Implement password protection
   - Create access control
   - Add formula hiding

### Future Enhancements (Priority 3)
1. **Advanced Analytics**
   - Additional signal types
   - Performance metrics
   - Risk indicators

2. **Integration Options**
   - API connections
   - Database integration
   - Cloud storage

3. **User Experience**
   - Customizable dashboards
   - Advanced filtering
   - Export capabilities

## Risk Assessment & Mitigation

### Technical Risks
1. **Screener.in Access**: May block automated requests
   - *Mitigation*: Implement CSV fallback system
   - *Backup*: Manual data entry option

2. **Excel Limitations**: Performance with large datasets
   - *Mitigation*: Optimize formulas and data structure
   - *Backup*: Consider backend solution

3. **Security Vulnerabilities**: Password protection limitations
   - *Mitigation*: Multiple security layers
   - *Backup*: Additional encryption options

### Business Risks
1. **Data Accuracy**: Incorrect signal generation
   - *Mitigation*: Extensive testing and validation
   - *Backup*: Manual override capabilities

2. **User Adoption**: Complex interface
   - *Mitigation*: Comprehensive training and documentation
   - *Backup*: Simplified user interface

## Success Criteria

### Functional Requirements
- [ ] Automatic quarterly data updates
- [ ] Accurate YoY/QoQ calculations
- [ ] Reliable signal generation
- [ ] Secure dashboard access
- [ ] Easy metric addition

### Performance Requirements
- [ ] Refresh completes within 10 minutes
- [ ] Supports 500+ tickers
- [ ] 99% uptime for scheduled refreshes
- [ ] <2 second response time for navigation

### Security Requirements
- [ ] Two-layer password protection
- [ ] Hidden formula protection
- [ ] Secure password storage
- [ ] Access logging

## Technology Justification

### Why Excel + VBA?
1. **User Familiarity**: Client is comfortable with Excel
2. **Formula Power**: Excel's calculation engine is robust
3. **Integration**: Seamless Power Query integration
4. **Security**: Built-in protection features
5. **Maintenance**: Easy to modify and update

### Why Not Web Application?
1. **Complexity**: Would require full-stack development
2. **Deployment**: Additional infrastructure needs
3. **Learning Curve**: Client prefers Excel environment
4. **Cost**: Excel solution is more cost-effective

### Why Not Python/Node.js Backend?
1. **Overkill**: Excel can handle the requirements
2. **Maintenance**: Additional system to maintain
3. **Integration**: More complex data flow
4. **User Experience**: Excel provides better UX for this use case

## Conclusion

This project requires a careful balance of Excel's native capabilities with custom VBA programming to create a robust, secure, and user-friendly financial data automation system. The phased approach ensures steady progress while maintaining quality and allowing for iterative improvements.

The key to success will be:
1. **Thorough testing** at each phase
2. **Clear documentation** for maintenance
3. **Flexible design** for future enhancements
4. **Strong security** implementation
5. **User training** and support

The estimated timeline of 20 days provides adequate time for development, testing, and documentation while ensuring a high-quality deliverable that meets all specified requirements.
