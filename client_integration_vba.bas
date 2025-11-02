Attribute VB_Name = "ClientIntegrationVBA"
Option Explicit

' Client Integration VBA Module
' Integrates auto-scraping with existing client workbook structure

Private Const TRIGGER_FILE_PATH As String = ".trigger.json"

' Main event handler for ticker changes
Sub Worksheet_Change(ByVal Target As Range)
    On Error GoTo ErrorHandler
    
    ' Only process changes in Config_Tickers sheet
    If Target.Worksheet.Name <> "Config_Tickers" Then Exit Sub
    
    ' Only process ticker column (Column B)
    If Target.Column <> 2 Then Exit Sub
    
    ' Only process non-empty values
    If Target.Value = "" Then Exit Sub
    
    Call LogMessage("Ticker detected: " & Target.Value & " in cell " & Target.Address)
    
    ' Show confirmation popup
    Dim response As VbMsgBoxResult
    response = MsgBox("Fetch quarterly data for " & Target.Value & "?" & vbCrLf & vbCrLf & _
                     "This will update:" & vbCrLf & _
                     "• Facts_Queries sheet" & vbCrLf & _
                     "• Relevant sector sheet" & vbCrLf & _
                     "• ALL SIGNALS dashboard", _
                     vbYesNo + vbQuestion, "Auto-Fetch Financial Data")
    
    If response = vbYes Then
        Call TriggerAutoScrape(Target.Value)
    Else
        Call LogMessage("User cancelled data fetch for " & Target.Value)
    End If
    
    Exit Sub
    
ErrorHandler:
    Call LogError("Worksheet_Change error: " & Err.Description)
    MsgBox "Error: " & Err.Description
End Sub

' Trigger the auto-scraping process
Sub TriggerAutoScrape(ticker As String)
    On Error GoTo ErrorHandler
    
    Call LogMessage("Triggering auto-scrape for: " & ticker)
    Application.StatusBar = "Fetching data for " & ticker & "..."
    
    ' Create trigger file for Python listener
    Call CreateTriggerFile(ticker)
    
    ' Wait for processing
    Application.Wait (Now + TimeValue("0:00:03"))
    
    ' Refresh the workbook
    Call RefreshClientWorkbook
    
    Application.StatusBar = "Data fetch complete for " & ticker
    Call LogMessage("Auto-scrape completed for: " & ticker)
    
    Exit Sub
    
ErrorHandler:
    Application.StatusBar = "Error: " & Err.Description
    Call LogError("TriggerAutoScrape error: " & Err.Description)
End Sub

' Create trigger file for Python listener
Sub CreateTriggerFile(ticker As String)
    On Error GoTo ErrorHandler
    
    Dim triggerJSON As String
    Dim fileNum As Integer
    Dim triggerFilePath As String
    
    ' Build full path
    triggerFilePath = ThisWorkbook.Path & "\" & TRIGGER_FILE_PATH
    
    ' Create JSON content
    triggerJSON = "{" & vbCrLf
    triggerJSON = triggerJSON & "  ""timestamp"": """ & Format(Now, "yyyy-mm-ddTHH:mm:ss") & """," & vbCrLf
    triggerJSON = triggerJSON & "  ""tickers"": [""" & ticker & """]," & vbCrLf
    triggerJSON = triggerJSON & "  ""processed"": false" & vbCrLf
    triggerJSON = triggerJSON & "}"
    
    ' Write to file
    fileNum = FreeFile
    Open triggerFilePath For Output As #fileNum
    Print #fileNum, triggerJSON
    Close #fileNum
    
    Call LogMessage("Trigger file created: " & triggerFilePath)
    
    Exit Sub
    
ErrorHandler:
    Call LogError("CreateTriggerFile error: " & Err.Description)
End Sub

' Refresh client workbook after data update
Sub RefreshClientWorkbook()
    On Error Resume Next
    
    ' Recalculate all sheets
    Application.Calculate
    
    ' Auto-fit columns in key sheets
    If SheetExists("Facts_Queries") Then
        ThisWorkbook.Worksheets("Facts_Queries").Columns("A:H").AutoFit
    End If
    
    If SheetExists("ALL SIGNALS") Then
        ThisWorkbook.Worksheets("ALL SIGNALS").Columns("A:L").AutoFit
    End If
    
    Call LogMessage("Client workbook refreshed")
    
    On Error GoTo 0
End Sub

' Check if sheet exists
Function SheetExists(sheetName As String) As Boolean
    Dim ws As Worksheet
    On Error Resume Next
    Set ws = ThisWorkbook.Worksheets(sheetName)
    SheetExists = (Not ws Is Nothing)
    On Error GoTo 0
End Function

' Populate BUY/SELL sections in ALL SIGNALS sheet
Sub PopulateBuySellSections()
    On Error GoTo ErrorHandler
    
    If Not SheetExists("ALL SIGNALS") Then
        Call LogError("ALL SIGNALS sheet not found")
        Exit Sub
    End If
    
    If Not SheetExists("Facts_Queries") Then
        Call LogError("Facts_Queries sheet not found")
        Exit Sub
    End If
    
    Dim wsSignals As Worksheet
    Dim wsData As Worksheet
    
    Set wsSignals = ThisWorkbook.Worksheets("ALL SIGNALS")
    Set wsData = ThisWorkbook.Worksheets("Facts_Queries")
    
    ' Clear existing BUY/SELL data (preserve headers)
    Call ClearBuySellSections(wsSignals)
    
    ' Get latest data from Facts_Queries
    Dim lastRow As Long
    lastRow = wsData.Cells(wsData.Rows.Count, 1).End(xlUp).Row
    
    If lastRow < 2 Then Exit Sub ' No data
    
    Dim buyRow As Long
    Dim sellRow As Long
    buyRow = 4 ' Start after BUY header
    sellRow = 4 ' Start after SELL header
    
    ' Process each company
    Dim i As Long
    For i = 2 To lastRow
        Dim ticker As String
        Dim company As String
        Dim signal As String
        
        ticker = wsData.Cells(i, 1).Value ' Column A
        company = wsData.Cells(i, 2).Value ' Column B
        
        ' Generate signal based on data
        signal = GenerateSignal(wsData, i)
        
        ' Place in appropriate section
        If signal = "BUY" Then
            wsSignals.Cells(buyRow, 2).Value = company ' BUY section
            wsSignals.Cells(buyRow, 3).Value = ticker
            buyRow = buyRow + 1
        ElseIf signal = "SELL" Then
            wsSignals.Cells(sellRow, 8).Value = company ' SELL section
            wsSignals.Cells(sellRow, 9).Value = ticker
            sellRow = sellRow + 1
        End If
    Next i
    
    Call LogMessage("BUY/SELL sections populated")
    
    Exit Sub
    
ErrorHandler:
    Call LogError("PopulateBuySellSections error: " & Err.Description)
End Sub

' Clear BUY/SELL sections while preserving headers
Sub ClearBuySellSections(ws As Worksheet)
    On Error Resume Next
    
    ' Clear BUY section (assuming columns B-D, rows 4-20)
    ws.Range("B4:D20").ClearContents
    
    ' Clear SELL section (assuming columns H-J, rows 4-20)
    ws.Range("H4:J20").ClearContents
    
    On Error GoTo 0
End Sub

' Generate signal based on financial data
Function GenerateSignal(ws As Worksheet, row As Long) As String
    On Error GoTo ErrorHandler
    
    Dim sales As Double
    Dim eps As Double
    
    ' Get financial metrics (adjust column numbers as needed)
    sales = Val(ws.Cells(row, 5).Value) ' Column E - Sales
    eps = Val(ws.Cells(row, 6).Value)   ' Column F - EPS
    
    ' Simple signal logic
    If sales > 10000 And eps > 0 Then
        GenerateSignal = "BUY"
    ElseIf sales < 5000 Or eps < 0 Then
        GenerateSignal = "SELL"
    Else
        GenerateSignal = "HOLD"
    End If
    
    Exit Function
    
ErrorHandler:
    GenerateSignal = "HOLD"
End Function

' Logging functions
Sub LogMessage(message As String)
    On Error Resume Next
    
    If Not SheetExists("Log") Then
        Call CreateLogSheet
    End If
    
    Dim wsLog As Worksheet
    Set wsLog = ThisWorkbook.Worksheets("Log")
    
    Dim lastRow As Long
    lastRow = wsLog.Cells(wsLog.Rows.Count, 1).End(xlUp).Row + 1
    
    wsLog.Cells(lastRow, 1).Value = Format(Now, "yyyy-mm-dd hh:mm:ss")
    wsLog.Cells(lastRow, 2).Value = "INFO"
    wsLog.Cells(lastRow, 3).Value = message
    
    On Error GoTo 0
End Sub

Sub LogError(message As String)
    On Error Resume Next
    
    If Not SheetExists("Log") Then
        Call CreateLogSheet
    End If
    
    Dim wsLog As Worksheet
    Set wsLog = ThisWorkbook.Worksheets("Log")
    
    Dim lastRow As Long
    lastRow = wsLog.Cells(wsLog.Rows.Count, 1).End(xlUp).Row + 1
    
    wsLog.Cells(lastRow, 1).Value = Format(Now, "yyyy-mm-dd hh:mm:ss")
    wsLog.Cells(lastRow, 2).Value = "ERROR"
    wsLog.Cells(lastRow, 3).Value = message
    
    On Error GoTo 0
End Sub

' Create Log sheet if it doesn't exist
Sub CreateLogSheet()
    On Error Resume Next
    
    Dim wsLog As Worksheet
    Set wsLog = ThisWorkbook.Worksheets.Add
    wsLog.Name = "Log"
    
    ' Set headers
    wsLog.Cells(1, 1).Value = "Timestamp"
    wsLog.Cells(1, 2).Value = "Level"
    wsLog.Cells(1, 3).Value = "Message"
    
    ' Format headers
    wsLog.Rows(1).Font.Bold = True
    wsLog.Columns("A:C").AutoFit
    
    On Error GoTo 0
End Sub

' Initialize the integration
Sub InitializeClientIntegration()
    Call LogMessage("Client integration initialized")
    
    ' Create Config_Tickers sheet if it doesn't exist
    If Not SheetExists("Config_Tickers") Then
        Call CreateConfigTickersSheet
    End If
    
    ' Create Facts_Queries sheet if it doesn't exist
    If Not SheetExists("Facts_Queries") Then
        Call CreateFactsQueriesSheet
    End If
    
    MsgBox "Client integration ready!" & vbCrLf & vbCrLf & _
           "To add tickers:" & vbCrLf & _
           "1. Go to Config_Tickers sheet" & vbCrLf & _
           "2. Add ticker in Column B" & vbCrLf & _
           "3. Data will auto-populate", vbInformation
End Sub

' Create Config_Tickers sheet
Sub CreateConfigTickersSheet()
    On Error Resume Next
    
    Dim ws As Worksheet
    Set ws = ThisWorkbook.Worksheets.Add
    ws.Name = "Config_Tickers"
    
    ' Set headers
    ws.Cells(1, 1).Value = "Row"
    ws.Cells(1, 2).Value = "Ticker"
    ws.Cells(1, 3).Value = "Sector"
    ws.Cells(1, 4).Value = "Status"
    ws.Cells(1, 5).Value = "Last Updated"
    
    ' Format headers
    ws.Rows(1).Font.Bold = True
    ws.Columns("A:E").AutoFit
    
    Call LogMessage("Config_Tickers sheet created")
    
    On Error GoTo 0
End Sub

' Create Facts_Queries sheet
Sub CreateFactsQueriesSheet()
    On Error Resume Next
    
    Dim ws As Worksheet
    Set ws = ThisWorkbook.Worksheets.Add
    ws.Name = "Facts_Queries"
    
    ' Set headers
    ws.Cells(1, 1).Value = "Ticker"
    ws.Cells(1, 2).Value = "Company"
    ws.Cells(1, 3).Value = "Sector"
    ws.Cells(1, 4).Value = "Quarter"
    ws.Cells(1, 5).Value = "Sales"
    ws.Cells(1, 6).Value = "EPS"
    ws.Cells(1, 7).Value = "Net_Profit"
    ws.Cells(1, 8).Value = "Timestamp"
    
    ' Format headers
    ws.Rows(1).Font.Bold = True
    ws.Columns("A:H").AutoFit
    
    Call LogMessage("Facts_Queries sheet created")
    
    On Error GoTo 0
End Sub
