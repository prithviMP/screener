@echo off
echo ========================================
echo Stopping Client Auto-Scraping System
echo ========================================

echo Stopping Python listener processes...
taskkill /f /im python.exe >nul 2>&1

echo.
echo System stopped successfully!
echo You can now close Excel if needed.
echo.
pause

