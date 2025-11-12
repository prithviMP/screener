@echo off
REM ===================================================
REM Sector & Signal Manager - Modern GUI Launcher
REM ===================================================

REM Change to script directory
cd /d "%~dp0"

REM Check if virtual environment exists
if not exist "venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    echo Please ensure venv folder exists in: %~dp0
    echo.
    pause
    exit /b 1
)

REM Launch the modern GUI
echo Starting Sector and Signal Manager...
echo.

"%~dp0venv\Scripts\python.exe" "%~dp0sector_updater_modern_gui.py"

REM If there was an error, pause to see the message
if errorlevel 1 (
    echo.
    echo An error occurred while launching the application.
    echo Check the logs folder for more details.
    echo.
    pause
)

