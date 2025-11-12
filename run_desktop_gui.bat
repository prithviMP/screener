@echo off
REM Desktop GUI Launcher for Sector Sheet Updater
echo Starting Sector Sheet Updater Desktop GUI...
cd /d "%~dp0"
venv\Scripts\python.exe sector_updater_desktop_gui.py
pause
