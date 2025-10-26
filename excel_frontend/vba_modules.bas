Attribute VB_Name = "modNavigationSecurity"
' Quarterly Data Automation - Navigation and Security Module
' This module handles all VBA functionality for navigation, security, and automation

Option Explicit

' Constants for password storage
Private Const VIEWER_PASSWORD As String = "Viewer123"  ' Change this password
Private Const EDITOR_PASSWORD As String = "Editor456"  ' Change this password
Private Const IDLE_TIMEOUT As Integer = 10  ' Minutes

' Global variables
Private idleTimer As Date
Private isUnlocked As Boolean

' ============================================================================
' WORKBOOK EVENTS
' ============================================================================

Private Sub Workbook_Open()
    ' Initialize workbook on open
    Call InitializeWorkbook
    Call StartIdleTimer
End Sub

Private Sub Workbook_BeforeClose(Cancel As Boolean)
    ' Cleanup on workbook close
    Call ResetWorkbook
    Call StopIdleTimer
End Sub

' ============================================================================
' INITIALIZATION FUNCTIONS
' ============================================================================

Public Sub InitializeWorkbook()
    ' Initialize workbook settings and security
    Application.ScreenUpdating = False
    
    ' Set up named ranges for passwords (hidden)
    Call SetupPasswordRanges
    
    ' Hide all non-Dashboard sheets
    Call HideAllSheets
    
    ' Protect all sheets
    Call ProtectAllSheets
    
    ' Set up Dashboard as active sheet
    Sheets("Dashboard").Activate
    
    Application.ScreenUpdating = True
End Sub

Private Sub SetupPasswordRanges()
    ' Create hidden named ranges for password storage
    On Error Resume Next
    ThisWorkbook.Names.Add Name:="ViewerPassword", RefersTo:="=""" & VIEWER_PASSWORD & """"
    ThisWorkbook.Names.Add Name:="EditorPassword", RefersTo:="=""" & EDITOR_PASSWORD & """"
    On Error GoTo 0
End Sub

' ============================================================================
' NAVIGATION FUNCTIONS
' ============================================================================

Public Sub OpenStock(sector As String, ticker As String)
    ' Open specific stock in sector sheet with password protection
    Dim password As String
    Dim targetSheet As Worksheet
    
    ' Check if sector sheet exists
    If Not SheetExists(sector) Then
        MsgBox "Sector sheet '" & sector & "' not found.", vbExclamation, "Error"
        Exit Sub
    End If
    
    ' Prompt for viewer password
    password = InputBox("Enter Viewer Password to access " & sector & " sector:", "Password Required")
    
    If password = "" Then
        Exit Sub  ' User cancelled
    End If
    
    ' Verify password
    If Not VerifyPassword(password, "Viewer") Then
        MsgBox "Incorrect password. Access denied.", vbCritical, "Access Denied"
        Exit Sub
    End If
    
    ' Unhide and activate the sector sheet
    Set targetSheet = Sheets(sector)
    targetSheet.Visible = xlSheetVisible
    targetSheet.Activate
    
    ' Find and select the ticker
    Call FindAndSelectTicker(ticker)
    
    ' Start idle timer
    Call StartIdleTimer
End Sub

Public Sub ResetWorkbook()
    ' Hide all non-Dashboard sheets and return to Dashboard
    Application.ScreenUpdating = False
    
    Call HideAllSheets
    Sheets("Dashboard").Activate
    
    Application.ScreenUpdating = True
End Sub

Private Sub FindAndSelectTicker(ticker As String)
    ' Find and select the specified ticker in the current sheet
    Dim foundCell As Range
    Dim searchRange As Range
    
    ' Search in column B (Ticker column)
    Set searchRange = ActiveSheet.Range("B:B")
    Set foundCell = searchRange.Find(What:=ticker, LookIn:=xlValues, LookAt:=xlWhole)
    
    If Not foundCell Is Nothing Then
        foundCell.Select
        ' Select the entire row for better visibility
        ActiveSheet.Range(foundCell.Row & ":" & foundCell.Row).Select
    Else
        MsgBox "Ticker '" & ticker & "' not found in " & ActiveSheet.Name, vbInformation, "Not Found"
    End If
End Sub

' ============================================================================
' SECURITY FUNCTIONS
' ============================================================================

Public Sub UnlockForEdit()
    ' Unlock workbook for editing with editor password
    Dim password As String
    
    password = InputBox("Enter Editor Password to unlock for editing:", "Editor Access Required")
    
    If password = "" Then
        Exit Sub  ' User cancelled
    End If
    
    ' Verify editor password
    If Not VerifyPassword(password, "Editor") Then
        MsgBox "Incorrect editor password. Access denied.", vbCritical, "Access Denied"
        Exit Sub
    End If
    
    ' Unprotect sheets for editing
    Call UnprotectAllSheets
    isUnlocked = True
    
    MsgBox "Workbook unlocked for editing. Remember to run LockDown() when finished.", vbInformation, "Unlocked"
End Sub

Public Sub LockDown()
    ' Re-protect all sheets and hide formulas
    Application.ScreenUpdating = False
    
    Call ProtectAllSheets
    Call HideAllSheets
    isUnlocked = False
    
    Sheets("Dashboard").Activate
    Application.ScreenUpdating = True
    
    MsgBox "Workbook locked down. All sheets protected and hidden.", vbInformation, "Locked Down"
End Sub

Private Function VerifyPassword(inputPassword As String, passwordType As String) As Boolean
    ' Verify password against stored values
    Dim storedPassword As String
    
    On Error GoTo ErrorHandler
    
    If passwordType = "Viewer" Then
        storedPassword = ThisWorkbook.Names("ViewerPassword").RefersTo
    ElseIf passwordType = "Editor" Then
        storedPassword = ThisWorkbook.Names("EditorPassword").RefersTo
    Else
        VerifyPassword = False
        Exit Function
    End If
    
    ' Remove quotes from stored password
    storedPassword = Replace(storedPassword, """", "")
    
    VerifyPassword = (inputPassword = storedPassword)
    Exit Function
    
ErrorHandler:
    VerifyPassword = False
End Function

' ============================================================================
' SHEET PROTECTION FUNCTIONS
' ============================================================================

Private Sub HideAllSheets()
    ' Hide all sheets except Dashboard
    Dim ws As Worksheet
    
    For Each ws In ThisWorkbook.Worksheets
        If ws.Name <> "Dashboard" Then
            ws.Visible = xlSheetVeryHidden
        End If
    Next ws
End Sub

Private Sub ProtectAllSheets()
    ' Protect all sheets with appropriate settings
    Dim ws As Worksheet
    
    For Each ws In ThisWorkbook.Worksheets
        If ws.Name <> "Dashboard" Then
            ' Protect with formulas hidden
            ws.Protect Password:="Protect123", _
                DrawingObjects:=True, _
                Contents:=True, _
                Scenarios:=True, _
                UserInterfaceOnly:=False, _
                AllowFormattingCells:=False, _
                AllowFormattingColumns:=False, _
                AllowFormattingRows:=False, _
                AllowInsertingColumns:=False, _
                AllowInsertingRows:=False, _
                AllowInsertingHyperlinks:=False, _
                AllowDeletingColumns:=False, _
                AllowDeletingRows:=False, _
                AllowSorting:=False, _
                AllowFiltering:=False, _
                AllowUsingPivotTables:=False
        Else
            ' Dashboard - less restrictive
            ws.Protect Password:="Protect123", _
                DrawingObjects:=True, _
                Contents:=True, _
                Scenarios:=True, _
                UserInterfaceOnly:=False, _
                AllowFormattingCells:=True, _
                AllowFormattingColumns:=True, _
                AllowFormattingRows:=True, _
                AllowInsertingColumns:=False, _
                AllowInsertingRows:=False, _
                AllowInsertingHyperlinks:=True, _
                AllowDeletingColumns:=False, _
                AllowDeletingRows:=False, _
                AllowSorting:=True, _
                AllowFiltering:=True, _
                AllowUsingPivotTables:=False
        End If
    Next ws
End Sub

Private Sub UnprotectAllSheets()
    ' Unprotect all sheets for editing
    Dim ws As Worksheet
    
    For Each ws In ThisWorkbook.Worksheets
        ws.Unprotect Password:="Protect123"
    Next ws
End Sub

' ============================================================================
' UTILITY FUNCTIONS
' ============================================================================

Private Function SheetExists(sheetName As String) As Boolean
    ' Check if a sheet exists
    Dim ws As Worksheet
    
    On Error Resume Next
    Set ws = ThisWorkbook.Worksheets(sheetName)
    On Error GoTo 0
    
    SheetExists = Not ws Is Nothing
End Function

Public Sub RefreshData()
    ' Refresh all data connections and recalculate
    Application.ScreenUpdating = False
    
    ' Refresh Power Query connections
    On Error Resume Next
    ThisWorkbook.RefreshAll
    On Error GoTo 0
    
    ' Recalculate all formulas
    Application.Calculate
    
    ' Update last refresh time on Dashboard
    Call UpdateLastRefreshTime
    
    Application.ScreenUpdating = True
    
    MsgBox "Data refreshed successfully.", vbInformation, "Refresh Complete"
End Sub

Private Sub UpdateLastRefreshTime()
    ' Update the last refresh timestamp on Dashboard
    Dim dashboardSheet As Worksheet
    Set dashboardSheet = Sheets("Dashboard")
    
    ' Update cell A2 with current timestamp
    dashboardSheet.Range("A2").Value = "Last Updated: " & Format(Now, "yyyy-mm-dd hh:mm:ss")
End Sub

' ============================================================================
' IDLE TIMER FUNCTIONS
' ============================================================================

Private Sub StartIdleTimer()
    ' Start the idle timer
    idleTimer = Now
    Application.OnTime Now + TimeSerial(0, IDLE_TIMEOUT, 0), "CheckIdleTime"
End Sub

Private Sub StopIdleTimer()
    ' Stop the idle timer
    On Error Resume Next
    Application.OnTime Now + TimeSerial(0, IDLE_TIMEOUT, 0), "CheckIdleTime", , False
    On Error GoTo 0
End Sub

Public Sub CheckIdleTime()
    ' Check if user has been idle and reset if necessary
    If Now - idleTimer > TimeSerial(0, IDLE_TIMEOUT, 0) Then
        Call ResetWorkbook
    Else
        ' Restart timer
        Call StartIdleTimer
    End If
End Sub

' ============================================================================
' DASHBOARD FUNCTIONS
' ============================================================================

Public Sub CreateDashboardLinks()
    ' Create clickable links in Dashboard for navigation
    Dim dashboardSheet As Worksheet
    Dim lastRow As Long
    Dim i As Long
    
    Set dashboardSheet = Sheets("Dashboard")
    lastRow = dashboardSheet.Cells(dashboardSheet.Rows.Count, 1).End(xlUp).Row
    
    ' Create hyperlinks for each company
    For i = 2 To lastRow  ' Skip header row
        If dashboardSheet.Cells(i, 1).Value <> "" Then
            ' Create hyperlink that calls OpenStock macro
            Dim companyName As String
            Dim ticker As String
            Dim sector As String
            
            companyName = dashboardSheet.Cells(i, 1).Value
            ticker = dashboardSheet.Cells(i, 2).Value
            sector = dashboardSheet.Cells(i, 3).Value
            
            ' Create hyperlink
            dashboardSheet.Hyperlinks.Add _
                Anchor:=dashboardSheet.Cells(i, 1), _
                Address:="", _
                SubAddress:="", _
                TextToDisplay:=companyName, _
                ScreenTip:="Click to open " & ticker & " in " & sector & " sector"
        End If
    Next i
End Sub

' ============================================================================
' ERROR HANDLING
' ============================================================================

Private Sub LogError(errorMessage As String)
    ' Log errors to the Log sheet
    Dim logSheet As Worksheet
    Dim nextRow As Long
    
    On Error Resume Next
    Set logSheet = Sheets("Log")
    
    If Not logSheet Is Nothing Then
        nextRow = logSheet.Cells(logSheet.Rows.Count, 1).End(xlUp).Row + 1
        
        logSheet.Cells(nextRow, 1).Value = Format(Now, "yyyy-mm-dd hh:mm:ss")
        logSheet.Cells(nextRow, 2).Value = "ERROR"
        logSheet.Cells(nextRow, 3).Value = errorMessage
    End If
    On Error GoTo 0
End Sub

' ============================================================================
' PUBLIC INTERFACE FUNCTIONS
' ============================================================================

Public Sub ShowHelp()
    ' Display help information
    Dim helpText As String
    
    helpText = "Quarterly Data Automation - Help" & vbCrLf & vbCrLf & _
               "Navigation:" & vbCrLf & _
               "• Click on company names in Dashboard to open sector sheets" & vbCrLf & _
               "• Use ResetWorkbook() to return to Dashboard" & vbCrLf & vbCrLf & _
               "Security:" & vbCrLf & _
               "• Viewer Password: Access sector sheets" & vbCrLf & _
               "• Editor Password: Edit formulas and logic" & vbCrLf & vbCrLf & _
               "Functions:" & vbCrLf & _
               "• RefreshData(): Update all data" & vbCrLf & _
               "• UnlockForEdit(): Temporarily unlock for editing" & vbCrLf & _
               "• LockDown(): Re-protect all sheets" & vbCrLf & vbCrLf & _
               "Auto-features:" & vbCrLf & _
               "• Sheets auto-hide after 10 minutes of inactivity" & vbCrLf & _
               "• Automatic password protection on workbook close"
    
    MsgBox helpText, vbInformation, "Help"
End Sub
