@echo off
REM Run Bulk Sector Scraper
REM Scrapes all companies from markdown file

echo ========================================
echo  Bulk Sector Scraper
echo ========================================
echo.
echo This will scrape data for all companies
echo in Excel\Sector-wise_Companies.md
echo.
echo Companies already in database will be skipped.
echo.
echo Press Ctrl+C to cancel, or
pause

py bulk_sector_scraper.py

echo.
echo ========================================
echo  Scraping Complete
echo ========================================
pause

