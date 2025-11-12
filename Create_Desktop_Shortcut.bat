@echo off
REM ===================================================
REM Create Desktop Shortcut for Modern GUI
REM ===================================================

setlocal enabledelayedexpansion

REM Get current directory
set "SCRIPT_DIR=%~dp0"
set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"

REM Get Desktop path
set "DESKTOP=%USERPROFILE%\Desktop"

REM Shortcut name
set "SHORTCUT_NAME=Sector & Signal Manager.lnk"

REM Create VBScript to create shortcut
set "VBS_FILE=%TEMP%\CreateShortcut.vbs"

echo Set oWS = WScript.CreateObject("WScript.Shell") > "%VBS_FILE%"
echo sLinkFile = "%DESKTOP%\%SHORTCUT_NAME%" >> "%VBS_FILE%"
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> "%VBS_FILE%"
echo oLink.TargetPath = "%SCRIPT_DIR%\Launch_Modern_GUI_Silent.vbs" >> "%VBS_FILE%"
echo oLink.WorkingDirectory = "%SCRIPT_DIR%" >> "%VBS_FILE%"
echo oLink.Description = "Modern GUI for Sector Updates and Signal Management" >> "%VBS_FILE%"
echo oLink.IconLocation = "%SystemRoot%\System32\imageres.dll,1" >> "%VBS_FILE%"
echo oLink.Save >> "%VBS_FILE%"

REM Execute the VBScript
cscript //nologo "%VBS_FILE%"

REM Clean up
del "%VBS_FILE%"

REM Check if shortcut was created
if exist "%DESKTOP%\%SHORTCUT_NAME%" (
    echo.
    echo ========================================
    echo SUCCESS!
    echo ========================================
    echo.
    echo Desktop shortcut created:
    echo %DESKTOP%\%SHORTCUT_NAME%
    echo.
    echo You can now double-click the shortcut on your desktop
    echo to launch the Sector ^& Signal Manager!
    echo.
) else (
    echo.
    echo ERROR: Failed to create desktop shortcut.
    echo Please check permissions and try again.
    echo.
)

pause

