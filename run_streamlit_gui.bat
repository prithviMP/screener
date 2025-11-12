@echo off
REM Sector Sheet Updater Streamlit GUI Launcher
REM This batch file runs the Streamlit web GUI application for updating sector sheets

echo Starting Sector Sheet Updater Streamlit GUI...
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

REM Check if streamlit is installed
venv\Scripts\python.exe -c "import streamlit" >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo Installing Streamlit...
    venv\Scripts\pip install streamlit
    if %ERRORLEVEL% neq 0 (
        echo ERROR: Failed to install Streamlit
        pause
        exit /b 1
    )
)

REM Run the Streamlit application
echo Launching Streamlit GUI application...
echo The application will open in your default web browser.
echo.
venv\Scripts\streamlit run sector_updater_gui.py

REM Keep window open if there's an error
if %ERRORLEVEL% neq 0 (
    echo.
    echo Streamlit application exited with error code %ERRORLEVEL%
    pause
)

echo.
echo Streamlit application closed.
