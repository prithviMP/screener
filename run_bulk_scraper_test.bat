@echo off
REM Test Run - Scrape only 5 companies

echo ========================================
echo  Bulk Scraper - TEST RUN (5 companies)
echo ========================================
echo.
echo This will scrape only 5 companies for testing.
echo.
pause

py bulk_sector_scraper.py --max-companies 5

echo.
echo ========================================
echo  Test Scraping Complete
echo ========================================
pause

