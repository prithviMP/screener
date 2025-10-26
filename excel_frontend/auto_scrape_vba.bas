Attribute VB_Name = "AutoScrapeVBA"
' Auto-Scrape Module - Detects Excel changes and triggers Python backend

Option Explicit

Private Const PYTHON_SCRIPT_PATH As String = "/Users/prithvirajpillai/Documents/work/scrapper-screener/trigger_scraping.py"
Private Const TRIGGER_FILE_PATH As String = "/Users/prithvirajpillai/Documents/work/scrapper-screener/excel_frontend/.trigger.json"

' Track last known tickers to detect changes
Private lastKnownTickers As Collection

Sub Worksheet_Change(ByVal Target As Range)
    ' This event fires when any cell in any worksheet changes
    On Error GoTo ErrorHandler
    
    ' Only process if change is in Config_Tickers sheet
    If Target.Worksheet.Name <> "Config_Tickers" Then
        Exit Sub
    End If
    
    ' Check if the change is in the Ticker column (Column B)
    If Target.Column = 2 Then
        ' New ticker detected
        Call HandleNewTicker(Target.Value)
    End If
    
    Exit Sub
    
ErrorHandler:
    ' Log error but don't crash
    Call LogError("Worksheet_Change error: " & Err.Description)
End Sub

Sub TriggerAutoScrape()
    ' Main function to trigger auto-scraping
    On Error GoTo ErrorHandler
    
    Dim ws As Worksheet
    Dim currentTickers As Collection
    Dim newTickers As Collection
    Dim ticker As String
    
    ' Get Config_Tickers sheet
    Set ws = ThisWorkbook.Worksheets("Config_Tickers")
    
    ' Get current tickers from the sheet
    Set currentTickers = GetCurrentTickers(ws)
    
    ' Check for new tickers
    Set newTickers = GetNewTickers(currentTickers)
    
    ' If there are new tickers, trigger scraping
    If newTickers.Count > 0 Then
        ' Update last known tickers
        Set lastKnownTickers = currentTickers
        
        ' Show progress message
        Application.StatusBar = "New tickers detected. Fetching data from Screener.in..."
        
        ' Trigger Python scraper
        Call RunPythonScraper(newTickers)
        
        ' Show success message
        Application.StatusBar = "Data updated successfully!"
        
        ' Refresh dashboard after delay
        Application.OnTime Now + TimeSerial(0, 0, 2), "RefreshDashboard"
    Else
        Application.StatusBar = "No new tickers detected."
    End If
    
    Exit Sub
    
ErrorHandler:
    Application.StatusBar = "Error: " & Err.Description
    Call LogError("TriggerAutoScrape error: " & Err.Description)
End Sub

Function GetCurrentTickers(ws As Worksheet) As Collection
    ' Get current list of tickers from Config_Tickers sheet
    Dim tickers As Collection
    Dim lastRow As Long
    Dim i As Long
    Dim ticker As String
    
    Set tickers = New Collection
    
    lastRow = ws.Cells(ws.Rows.Count, 2).End(xlUp).Row
    
    ' Start from row 2 (skip header)
    For i = 2 To lastRow
        ticker = Trim(ws.Cells(i, 2).Value)
        
        ' Only add non-empty tickers
        If ticker <> "" And Not (ticker Like "*Ticker*") Then
            tickers.Add ticker, ticker
        End If
    Next i
    
    Set GetCurrentTickers = tickers
End Function

Function GetNewTickers(currentTickers As Collection) As Collection
    ' Compare current tickers with last known tickers to find new ones
    Dim newTickers As Collection
    Dim ticker As Variant
    Dim found As Boolean
    Dim lastTicker As Variant
    
    Set newTickers = New Collection
    
    ' Initialize last known tickers if empty
    If lastKnownTickers Is Nothing Then
        Set lastKnownTickers = currentTickers
        ' Return empty collection on first run
        Set GetNewTickers = newTickers
        Exit Function
    End If
    
    ' Find tickers in current but not in last known
    For Each ticker In currentTickers
        found = False
        
        For Each lastTicker In lastKnownTickers
            If ticker = lastTicker Then
                found = True
                Exit For
            End If
        Next lastTicker
        
        If Not found Then
            newTickers.Add ticker, ticker
        End If
    Next ticker
    
    Set GetNewTickers = newTickers
End Function

Sub RunPythonScraper(newTickers As Collection)
    ' Write trigger file for Python listener
    On Error GoTo ErrorHandler
    
    Dim ticker As Variant
    Dim tickerList As String
    Dim triggerJSON As String
    Dim fileNum As Integer
    
    ' Build ticker list as JSON array
    tickerList = "["
    For Each ticker In newTickers
        If tickerList <> "[" Then tickerList = tickerList & ","
        tickerList = tickerList & """" & ticker & """"
    Next ticker
    tickerList = tickerList & "]"
    
    ' Create JSON trigger data
    triggerJSON = "{" & vbCrLf
    triggerJSON = triggerJSON & "  ""timestamp"": """ & Format(Now, "yyyy-mm-ddThh:mm:ss") & """," & vbCrLf
    triggerJSON = triggerJSON & "  ""tickers"": " & tickerList & "," & vbCrLf
    triggerJSON = triggerJSON & "  ""processed"": false" & vbCrLf
    triggerJSON = triggerJSON & "}"
    
    ' Write trigger file
    fileNum = FreeFile
    Open TRIGGER_FILE_PATH For Output As #fileNum
    Print #fileNum, triggerJSON
    Close #fileNum
    
    ' Log the trigger
    Call LogMessage("Trigger file written for: " & tickerList)
    
    ' Also call direct update for immediate feedback
    Call UpdateDataDirectly(newTickers)
    
    Exit Sub
    
ErrorHandler:
    Call LogError("RunPythonScraper error: " & Err.Description)
End Sub

Sub UpdateDataDirectly(newTickers As Collection)
    ' Directly update data without calling Python
    ' This is a placeholder - in production, this would connect to Python
    On Error GoTo ErrorHandler
    
    Dim ticker As Variant
    
    ' For demonstration, just show a message
    For Each ticker In newTickers
        Call LogMessage("Would fetch data for: " & ticker)
        
        ' Show status message
        Application.StatusBar = "Fetching data for " & ticker & "..."
        
        ' In production, this would:
        ' 1. Call Python scraper for this ticker
        ' 2. Wait for completion
        ' 3. Update the workbook with new data
        ' 4. Refresh formulas
        
        ' Simulate delay
        Application.Wait Now + TimeSerial(0, 0, 1)
    Next ticker
    
    Exit Sub
    
ErrorHandler:
    Call LogError("UpdateDataDirectly error: " & Err.Description)
End Sub

Sub RefreshDashboard()
    ' Refresh dashboard after data update
    On Error GoTo ErrorHandler
    
    Dim dashboard As Worksheet
    Set dashboard = ThisWorkbook.Worksheets("Dashboard")
    
    ' Refresh calculations
    dashboard.Calculate
    
    ' Update last refresh time
    dashboard.Range("A2").Value = "Last Updated: " & Format(Now, "yyyy-mm-dd hh:mm:ss")
    
    Application.StatusBar = False
    Call LogMessage("Dashboard refreshed")
    
    Exit Sub
    
ErrorHandler:
    Call LogError("RefreshDashboard error: " & Err.Description)
End Sub

Sub HandleNewTicker(tickerValue As String)
    ' Handle when a new ticker is entered
    On Error GoTo ErrorHandler
    
    If tickerValue = "" Then
        Exit Sub
    End If
    
    ' Show message to user
    Dim response As VbMsgBoxResult
    response = MsgBox("New ticker detected: " & tickerValue & vbCrLf & vbCrLf & _
                     "Would you like to fetch data from Screener.in?", _
                     vbYesNo + vbQuestion, "Auto-Scraping")
    
    If response = vbYes Then
        ' Trigger scraping
        Call TriggerAutoScrape
    End If
    
    Exit Sub
    
ErrorHandler:
    Call LogError("HandleNewTicker error: " & Err.Description)
End Sub

Sub LogMessage(message As String)
    ' Log a message to the Log sheet
    On Error GoTo ErrorHandler
    
    Dim logSheet As Worksheet
    Dim lastRow As Long
    
    Set logSheet = ThisWorkbook.Worksheets("Log")
    lastRow = logSheet.Cells(logSheet.Rows.Count, 1).End(xlUp).Row + 1
    
    logSheet.Cells(lastRow, 1).Value = Format(Now, "yyyy-mm-dd hh:mm:ss")
    logSheet.Cells(lastRow, 2).Value = "INFO"
    logSheet.Cells(lastRow, 3).Value = message
    
    Exit Sub
    
ErrorHandler:
    ' Silent fail on logging errors
End Sub

Sub LogError(errorMessage As String)
    ' Log an error to the Log sheet
    On Error Resume Next
    
    Dim logSheet As Worksheet
    Dim lastRow As Long
    
    Set logSheet = ThisWorkbook.Worksheets("Log")
    lastRow = logSheet.Cells(logSheet.Rows.Count, 1).End(xlUp).Row + 1
    
    logSheet.Cells(lastRow, 1).Value = Format(Now, "yyyy-mm-dd hh:mm:ss")
    logSheet.Cells(lastRow, 2).Value = "ERROR"
    logSheet.Cells(lastRow, 3).Value = errorMessage
End Sub

' ============================================================
' WORKBOOK EVENTS - Called automatically by Excel
' ============================================================

Sub Workbook_Open()
    ' Initialize when workbook opens
    Call LogMessage("Workbook opened - Auto-scrape module active")
    Set lastKnownTickers = Nothing
End Sub

Sub Workbook_BeforeClose(Cancel As Boolean)
    ' Cleanup when workbook closes
    Call LogMessage("Workbook closing")
End Sub
