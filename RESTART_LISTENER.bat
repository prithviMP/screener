@echo off
echo ============================================
echo Starting Excel Listener for Auto-Scrape
echo ============================================
echo.

cd /d "%~dp0"

REM Activate virtual environment
call venv\Scripts\activate

REM Start the listener
python excel_frontend\listen_excel.py

pause

