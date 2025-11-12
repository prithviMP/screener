Attribute VB_Name = "AutoScrapeVBA"
' Auto-Scrape Module - Detects Excel changes and triggers Python backend

Option Explicit

Private Const TRIGGER_FILE_PATH As String = ".trigger.json"  ' Relative to workbook location

' Track last known tickers to detect changes
Private lastKnownTickers As Collection

Sub Worksheet_Change(ByVal Target As Range)
    ' This event fires when any cell in any worksheet changes
    On Error GoTo ErrorHandler
    
    ' Log EVERY change to see if event is being triggered
    Call LogMessageDirectly("🔵 EVENT TRIGGERED - Any sheet: " & Target.Worksheet.Name & " Cell: " & Target.Address)
    
    ' Only process if change is in Config_Tickers sheet
    If Target.Worksheet.Name <> "Config_Tickers" Then
        Call LogMessageDirectly("⏭️ SKIPPED - Not Config_Tickers sheet")
        Exit Sub
    End If
    
    Call LogMessageDirectly("✅ Config_Tickers sheet detected")
    
    ' Check if the change is in the Ticker column (Column B)
    If Target.Column = 2 Then
        Call LogMessageDirectly("🎯 TICKER COLUMN (B) - Value: " & Target.Value)
        ' Log the cell change
        Call LogMessage("CELL CHANGED: " & Target.Address & " = " & Target.Value)
        
        ' Show immediate popup before processing
        Call HandleNewTickerWithPopup(Target.Value, Target.Address)
    Else
        Call LogMessageDirectly("❌ NOT Column B - Column: " & Target.Column)
    End If
    
    Exit Sub
    
ErrorHandler:
    ' Log error but don't crash
    Call LogError("Worksheet_Change error: " & Err.Description)
    ' Try to log directly to debug
    MsgBox "VBA Error: " & Err.Description & vbCrLf & "Number: " & Err.Number
End Sub

Sub HandleNewTickerWithPopup(tickerValue As String, cellAddress As String)
    ' Handle when a new ticker is entered - WITH IMMEDIATE POPUP
    On Error GoTo ErrorHandler
    
    If tickerValue = "" Then
        Call LogMessage("EMPTY TICKER - Ignoring")
        Exit Sub
    End If
    
    ' Log that a ticker was entered
    Call LogMessage("TICKER ENTERED: " & tickerValue & " at " & cellAddress)
    Call LogMessage("=== BEGINNING DATA FETCH PROCESS ===")
    
    ' Show message to user IMMEDIATELY - ALWAYS SHOW POPUP
    Dim response As VbMsgBoxResult
    response = MsgBox("🎯 TICKER DETECTED: " & tickerValue & vbCrLf & vbCrLf & _
                     "Would you like to fetch/update data from Screener.in?" & vbCrLf & vbCrLf & _
                     "Click YES to fetch data automatically", _
                     vbYesNo + vbQuestion, "Auto-Scraping Data Import")
    
    If response = vbYes Then
        Call LogMessage("USER CONFIRMED: Will fetch data for " & tickerValue)
        ' Trigger scraping
        Call TriggerAutoScrapeForTicker(tickerValue)
        Call LogMessage("=== DATA FETCH TRIGGERED ===")
    Else
        Call LogMessage("USER CANCELLED: Not fetching data for " & tickerValue)
    End If
    
    Exit Sub
    
ErrorHandler:
    Call LogError("HandleNewTickerWithPopup error: " & Err.Description)
End Sub

Sub TriggerAutoScrapeForTicker(tickerValue As String)
    ' Simplified version that ALWAYS triggers scraping for a specific ticker
    On Error GoTo ErrorHandler
    
    Call LogMessage("CURRENT TICKER TO FETCH: " & tickerValue)
    Call LogMessage("FORCING DATA FETCH for: " & tickerValue)
    
    ' Show progress message
    Application.StatusBar = "Fetching data for " & tickerValue & "..."
    Call LogMessage("FETCHING DATA FOR: " & tickerValue)
    
    ' Create a Collection with just this ticker
    Dim newTickers As Collection
    Set newTickers = New Collection
    newTickers.Add tickerValue, tickerValue
    
    ' Trigger Python scraper
    Call RunPythonScraper(newTickers)
    
    ' Show success message
    Application.StatusBar = "Data fetch triggered for " & tickerValue
    Call LogMessage("DATA FETCH COMPLETE: " & tickerValue)
    
    ' Refresh database connections (if using database-backed architecture)
    Call RefreshDatabaseConnections
    
    ' Refresh dashboard after delay
    Application.OnTime Now + TimeSerial(0, 0, 2), "RefreshDashboard"
    
    Exit Sub
    
ErrorHandler:
    Application.StatusBar = "Error: " & Err.Description
    Call LogError("TriggerAutoScrapeForTicker error: " & Err.Description)
End Sub

Sub RefreshDatabaseConnections()
    ' Refresh all database connections (Power Query connections) in the workbook
    ' This should be called after scraping completes to update Excel sheets from database
    On Error GoTo ErrorHandler
    
    Call LogMessage("Refreshing database connections...")
    Application.StatusBar = "Refreshing database connections..."
    
    ' Refresh all connections/queries in the workbook
    ThisWorkbook.RefreshAll
    
    Call LogMessage("Database connections refreshed successfully")
    Application.StatusBar = "Database refresh complete"
    
    Exit Sub
    
ErrorHandler:
    Call LogError("Error refreshing database connections: " & Err.Description)
    ' Don't show error to user - connection refresh is optional
    Application.StatusBar = ""
End Sub

Function CheckIfTickerExists(ticker As String, ws As Worksheet, currentCell As String) As Boolean
    ' Check if ticker already exists in other cells
    On Error Resume Next
    
    Dim found As Range
    Set found = ws.Columns(2).Find(ticker, LookIn:=xlValues, LookAt:=xlWhole)
    
    If Not found Is Nothing Then
        If found.Address <> currentCell Then
            CheckIfTickerExists = True ' Exists in another cell
        Else
            CheckIfTickerExists = False ' Same cell, this is the new entry
        End If
    Else
        CheckIfTickerExists = False ' Doesn't exist
    End If
    
    On Error GoTo 0
End Function

Sub TriggerAutoScrape()
    ' Main function to trigger auto-scraping
    On Error GoTo ErrorHandler
    
    Dim ws As Worksheet
    Dim currentTickers As Collection
    Dim newTickers As Collection
    Dim ticker As Variant  ' Changed from String to Variant for For Each loop
    Dim tickerList As String
    
    ' Get Config_Tickers sheet
    Set ws = ThisWorkbook.Worksheets("Config_Tickers")
    
    ' Get current tickers from the sheet
    Set currentTickers = GetCurrentTickers(ws)
    Call LogMessage("CURRENT TICKERS COUNT: " & currentTickers.Count)
    
    ' Check for new tickers
    Set newTickers = GetNewTickers(currentTickers)
    Call LogMessage("NEW TICKERS COUNT: " & newTickers.Count)
    
    ' If there are new tickers, trigger scraping
    If newTickers.Count > 0 Then
        ' Log each new ticker
        tickerList = ""
        For Each ticker In newTickers
            tickerList = tickerList & CStr(ticker) & ", "
            Call LogMessage("NEW TICKER DETECTED: " & CStr(ticker))
        Next ticker
        tickerList = Left(tickerList, Len(tickerList) - 2) ' Remove last comma
        
        ' Update last known tickers
        Set lastKnownTickers = currentTickers
        
        ' Show progress message
        Application.StatusBar = "New tickers detected (" & tickerList & "). Fetching data..."
        Call LogMessage("FETCHING DATA FOR: " & tickerList)
        
        ' Trigger Python scraper
        Call RunPythonScraper(newTickers)
        
        ' Show success message
        Application.StatusBar = "Data updated successfully!"
        Call LogMessage("DATA FETCH COMPLETE: " & tickerList)
        
        ' Refresh dashboard after delay
        Application.OnTime Now + TimeSerial(0, 0, 2), "RefreshDashboard"
    Else
        Application.StatusBar = "No new tickers detected."
        Call LogMessage("NO NEW TICKERS - Nothing to fetch")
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
    Dim triggerFilePath As String
    
    ' Get the full path to the trigger file (same directory as workbook)
    triggerFilePath = ThisWorkbook.Path & "\" & TRIGGER_FILE_PATH
    Call LogMessage("Writing trigger file to: " & triggerFilePath)
    
    ' Build ticker list as JSON array
    tickerList = "["
    For Each ticker In newTickers
        If tickerList <> "[" Then tickerList = tickerList & ","
        tickerList = tickerList & """" & ticker & """"
    Next ticker
    tickerList = tickerList & "]"
    
    ' Create JSON trigger data
    triggerJSON = "{" & vbCrLf
    triggerJSON = triggerJSON & "  ""timestamp"": """ & Format(Now, "yyyy-mm-ddTHH:mm:ss") & """," & vbCrLf
    triggerJSON = triggerJSON & "  ""tickers"": " & tickerList & "," & vbCrLf
    triggerJSON = triggerJSON & "  ""processed"": false" & vbCrLf
    triggerJSON = triggerJSON & "}"
    
    ' Write trigger file
    fileNum = FreeFile
    Open triggerFilePath For Output As #fileNum
    Print #fileNum, triggerJSON
    Close #fileNum
    
    ' Log the trigger
    Call LogMessage("✅ Trigger file written for: " & tickerList)
    Call LogMessage("📁 File path: " & triggerFilePath)
    
    Exit Sub
    
ErrorHandler:
    Call LogError("RunPythonScraper error: " & Err.Description & " (Path: " & triggerFilePath & ")")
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
    
    ' Log that a ticker change was detected
    Call LogMessage("TICKER CHANGE DETECTED: " & tickerValue)
    
    ' Show message to user
    Dim response As VbMsgBoxResult
    response = MsgBox("New ticker detected: " & tickerValue & vbCrLf & vbCrLf & _
                     "Would you like to fetch data from Screener.in?", _
                     vbYesNo + vbQuestion, "Auto-Scraping")
    
    If response = vbYes Then
        Call LogMessage("USER CONFIRMED: Will fetch data for " & tickerValue)
        ' Trigger scraping
        Call TriggerAutoScrape
    Else
        Call LogMessage("USER CANCELLED: Not fetching data for " & tickerValue)
    End If
    
    Exit Sub
    
ErrorHandler:
    Call LogError("HandleNewTicker error: " & Err.Description)
End Sub

Sub LogMessage(message As String)
    ' Log a message to the Log sheet with detailed information
    On Error GoTo ErrorHandler
    
    Dim logSheet As Worksheet
    Dim lastRow As Long
    
    Set logSheet = ThisWorkbook.Worksheets("Log")
    lastRow = logSheet.Cells(logSheet.Rows.Count, 1).End(xlUp).Row + 1
    
    logSheet.Cells(lastRow, 1).Value = Format(Now, "yyyy-mm-dd HH:mm:ss")
    logSheet.Cells(lastRow, 2).Value = "INFO"
    logSheet.Cells(lastRow, 3).Value = message
    
    ' Auto-size columns
    logSheet.Columns("A:C").AutoFit
    
    ' Scroll to latest entry
    logSheet.Cells(lastRow, 1).Select
    ActiveWindow.ScrollRow = lastRow
    
    Exit Sub
    
ErrorHandler:
    ' Silent fail on logging errors
End Sub

Sub LogMessageDirectly(message As String)
    ' Log directly to Log sheet without error handling - for debugging
    On Error Resume Next
    
    Dim logSheet As Worksheet
    Dim lastRow As Long
    
    ' Try to get or create Log sheet
    On Error Resume Next
    Set logSheet = ThisWorkbook.Worksheets("Log")
    If logSheet Is Nothing Then
        ' Create Log sheet if it doesn't exist
        Set logSheet = ThisWorkbook.Worksheets.Add
        logSheet.Name = "Log"
        logSheet.Cells(1, 1).Value = "Timestamp"
        logSheet.Cells(1, 2).Value = "Status"
        logSheet.Cells(1, 3).Value = "Message"
        logSheet.Rows(1).Font.Bold = True
    End If
    
    On Error GoTo 0
    lastRow = logSheet.Cells(logSheet.Rows.Count, 1).End(xlUp).Row + 1
    
    logSheet.Cells(lastRow, 1).Value = Format(Now, "yyyy-mm-dd HH:mm:ss")
    logSheet.Cells(lastRow, 2).Value = "DEBUG"
    logSheet.Cells(lastRow, 3).Value = message
    
    ' Auto-size columns
    logSheet.Columns("A:C").AutoFit
    On Error Resume Next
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
    Call LogMessageDirectly("🚀 WORKBOOK OPENED - Auto-scrape module initializing...")
    Call LogMessageDirectly("✅ VBA Module AutoScrapeVBA is ACTIVE")
    Set lastKnownTickers = Nothing
    Call LogMessageDirectly("📋 Ready to detect ticker changes in Config_Tickers sheet")
    
    ' Auto-refresh database connections when workbook opens
    ' This ensures Excel sheets show latest data from database
    On Error Resume Next
    Call RefreshDatabaseConnections
    On Error GoTo 0
End Sub

Sub Workbook_BeforeClose(Cancel As Boolean)
    ' Cleanup when workbook closes
    Call LogMessage("Workbook closing")
End Sub
