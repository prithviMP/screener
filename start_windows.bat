@echo off
REM Quarterly Data Automation System - Windows Startup Script
REM This script activates the virtual environment and runs the scraper

echo ====================================
echo Quarterly Data Automation System
echo ====================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo ERROR: Virtual environment not found!
    echo Please run the setup first.
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Run the scraper
echo.
echo Starting data update...
python update_excel.py

REM Keep window open to see any errors
if errorlevel 1 (
    echo.
    echo ERROR: Script failed!
    pause
    exit /b 1
) else (
    echo.
    echo SUCCESS: Data updated successfully!
    echo.
    echo Opening Excel workbook...
    start "" excel_frontend\QuarterlyDataAutomation.xlsx
)

pause

