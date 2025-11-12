@echo off
REM Web GUI Launcher for Sector Sheet Updater
echo Starting Sector Sheet Updater Web GUI...
echo.
echo This will open a web browser with the Streamlit interface.
echo Close this window when you're done.
echo.
cd /d "%~dp0"
venv\Scripts\streamlit.exe run sector_updater_gui.py
pause
