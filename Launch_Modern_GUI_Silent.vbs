' ===================================================
' Sector & Signal Manager - Silent Launcher
' Launches the modern GUI without showing command window
' ===================================================

Set WshShell = CreateObject("WScript.Shell")

' Get the directory where this script is located
ScriptDir = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)

' Build the command to run
PythonExe = ScriptDir & "\venv\Scripts\python.exe"
PythonScript = ScriptDir & "\sector_updater_modern_gui.py"

' Check if Python executable exists
Set fso = CreateObject("Scripting.FileSystemObject")
If Not fso.FileExists(PythonExe) Then
    MsgBox "Error: Python virtual environment not found!" & vbCrLf & vbCrLf & _
           "Expected location: " & PythonExe & vbCrLf & vbCrLf & _
           "Please ensure the virtual environment is set up correctly.", _
           vbCritical, "Sector & Signal Manager"
    WScript.Quit 1
End If

' Launch the application silently (no command window)
' 0 = Hide window, True = Wait for completion
WshShell.Run """" & PythonExe & """ """ & PythonScript & """", 0, False

' Clean up
Set WshShell = Nothing
Set fso = Nothing

