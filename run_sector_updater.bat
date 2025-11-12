@echo off
REM Sector Sheet Updater GUI Launcher
REM This batch file runs the Python GUI application for updating sector sheets

echo Starting Sector Sheet Updater GUI...
echo.

REM Change to the script directory
cd /d "%~dp0"

REM Check if virtual environment exists
if not exist "venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found at %~dp0venv
    echo Please run setup_venv.bat first to create the virtual environment.
    pause
    exit /b 1
)

REM Run the GUI application
echo Launching GUI application...
venv\Scripts\python.exe sector_updater_gui.py

REM Keep window open if there's an error
if %ERRORLEVEL% neq 0 (
    echo.
    echo GUI application exited with error code %ERRORLEVEL%
    pause
)

echo.
echo GUI application closed.
