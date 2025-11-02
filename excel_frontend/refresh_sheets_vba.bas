Attribute VB_Name = "RefreshSheetsVBA"
Option Explicit

' VBA Module for Refreshing Excel Sheets After Python Updates
' This module provides refresh functions that can be called after Python completes data updates

''' Refresh all sheets with formulas and calculations
Sub RefreshAllSheets()
    On Error GoTo ErrorHandler
    
    Application.ScreenUpdating = False
    Application.Calculation = xlCalculationAutomatic
    
    ' Recalculate all sheets
    Dim ws As Worksheet
    For Each ws In ThisWorkbook.Worksheets
        ws.Calculate
        ws.Columns("A:Z").AutoFit
    Next ws
    
    Application.ScreenUpdating = True
    Application.StatusBar = "All sheets refreshed"
    
    Exit Sub
    
ErrorHandler:
    Application.ScreenUpdating = True
    MsgBox "Error refreshing sheets: " & Err.Description
End Sub

''' Refresh a specific sector sheet
Sub RefreshSectorSheet(sectorName As String)
    On Error GoTo ErrorHandler
    
    Application.ScreenUpdating = False
    
    Dim ws As Worksheet
    Set ws = ThisWorkbook.Worksheets(sectorName)
    
    ws.Calculate
    ws.Columns("A:Z").AutoFit
    
    Application.ScreenUpdating = True
    Application.StatusBar = sectorName & " sheet refreshed"
    
    Exit Sub
    
ErrorHandler:
    Application.ScreenUpdating = True
    MsgBox "Error refreshing " & sectorName & " sheet: " & Err.Description
End Sub

''' Refresh only the Dashboard sheet
Sub RefreshDashboard()
    On Error GoTo ErrorHandler
    
    Application.ScreenUpdating = False
    
    If SheetExists("Dashboard") Then
        Dim ws As Worksheet
        Set ws = ThisWorkbook.Worksheets("Dashboard")
        ws.Calculate
        ws.Columns("A:Z").AutoFit
        Application.StatusBar = "Dashboard refreshed"
    Else
        Application.StatusBar = "Dashboard sheet not found"
    End If
    
    Application.ScreenUpdating = True
    
    Exit Sub
    
ErrorHandler:
    Application.ScreenUpdating = True
    MsgBox "Error refreshing Dashboard: " & Err.Description
End Sub

''' Helper function to check if sheet exists
Private Function SheetExists(sheetName As String) As Boolean
    Dim ws As Worksheet
    On Error Resume Next
    Set ws = ThisWorkbook.Worksheets(sheetName)
    SheetExists = (Not ws Is Nothing)
    On Error GoTo 0
End Function

''' Auto-refresh after Python update completes
Sub AutoRefreshAfterUpdate()
    On Error GoTo ErrorHandler
    
    ' Refresh all sheets
    Call RefreshAllSheets
    
    ' Show completion message
    Application.StatusBar = "Data update complete - All sheets refreshed"
    
    Exit Sub
    
ErrorHandler:
    Application.StatusBar = "Refresh error: " & Err.Description
End Sub

