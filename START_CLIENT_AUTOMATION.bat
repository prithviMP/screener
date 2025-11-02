@echo off
echo ========================================
echo Client Workbook Auto-Scraping System
echo ========================================

REM Check if virtual environment exists
if not exist "venv" (
    echo ERROR: Virtual environment not found!
    echo Please run setup first.
    pause
    exit /b 1
)

REM Start Python listener in background
echo Starting Python listener...
start /B venv\Scripts\python.exe Python\listen_excel.py

REM Wait 2 seconds
timeout /t 2 /nobreak >nul

REM Open Excel workbook
echo Opening Excel workbook...
start "" "excel_frontend\MYBINIYOGEXCEL.xlsm"

echo.
echo ========================================
echo System is now running!
echo ========================================
echo.
echo Instructions:
echo 1. Go to Config_Tickers sheet in Excel
echo 2. Add ticker in Column B (e.g., SWIGGY)
echo 3. Press Enter and confirm popup
echo 4. Wait 10-15 seconds for data to populate
echo.
echo Your data will appear in:
echo - Facts_Queries sheet (raw data)
echo - Sector sheets (FMCG, IT, etc.)
echo - ALL SIGNALS sheet (BUY/SELL sections)
echo.
echo Press any key to close this window...
pause >nul

