Attribute VB_Name = "PopulateSectorFromDatabase"
' Sector Sheet Population from Database
' Incremental updates - updates existing data, adds new companies/quarters seamlessly

Option Explicit

' Constants matching existing VBA module
Private Const QUARTER_HEADER_ROW As Long = 2 ' Quarter headers are in Row 2
Private Const QUARTER_START_COL As Long = 2  ' Quarter columns start from Column B (2)
Private Const COMPANY_START_ROW As Long = 3 ' Company name starts at Row 3
Private Const METRICS_PER_COMPANY As Long = 16 ' 1 company name + 15 metrics

' Metric names in order (matching existing structure)
Private Function GetMetricsArray() As Variant
    GetMetricsArray = Array( _
        "Sales", "Sales Growth(YoY) %", "Sales Growth(QoQ) %", _
        "Expenses", "Operating Profit", "OPM %", "Other Income", "Interest", _
        "Depreciation", "Profit before tax", "Tax %", "Net Profit", _
        "EPS in Rs", "EPS Growth(YoY) %", "EPS Growth(QoQ) %" _
    )
End Function

' Main function to update sector sheet from database
Public Sub UpdateSectorSheetFromDatabase(ByVal sectorName As String)
    On Error GoTo ErrorHandler

    Debug.Print "========================================="
    Debug.Print "=== UpdateSectorSheetFromDatabase START ==="
    Debug.Print "Sector: " & sectorName
    Debug.Print "Timestamp: " & Now()
    Debug.Print "========================================="

    ' Simple approach: Call Python script directly to update the sheet
    Debug.Print "Calling Python script to update sector sheet directly..."
    Application.StatusBar = "Updating " & sectorName & " sector sheet..."

    Dim success As Boolean
    success = CallPythonSectorUpdate(sectorName)

    If success Then
        Debug.Print "Sector sheet updated successfully"
        Application.StatusBar = sectorName & " sector sheet updated successfully"
        MsgBox sectorName & " sector sheet updated successfully!", vbInformation
    Else
        Debug.Print "Sector sheet update failed"
        Application.StatusBar = "Failed to update " & sectorName & " sector sheet"
        MsgBox "Failed to update " & sectorName & " sector sheet. Check logs for details.", vbExclamation
    End If

    Application.StatusBar = False
    Debug.Print "=== UpdateSectorSheetFromDatabase END ==="
    Exit Sub

ErrorHandler:
    Application.StatusBar = False
    Debug.Print "ERROR in UpdateSectorSheetFromDatabase: " & Err.Description & " (Error " & Err.Number & ")"
    MsgBox "Error updating sector sheet: " & Err.Description, vbExclamation
End Sub

Private Function CallPythonSectorUpdate(ByVal sectorName As String) As Boolean
    On Error GoTo ErrorHandler

    Debug.Print "=== CallPythonSectorUpdate START ==="
    Debug.Print "Sector: " & sectorName

    ' Build command to call Python script
    Dim pythonCmd As String
    Dim parentDir As String
    Dim scriptPath As String
    Dim venvPath As String

    parentDir = ThisWorkbook.Path
    ' Go up one directory level to the screener folder
    Dim screenerDir As String
    screenerDir = Left(parentDir, InStrRev(parentDir, "\") - 1)
    scriptPath = screenerDir & "\query_database_api.py"
    venvPath = screenerDir & "\venv\Scripts\python.exe"

    ' Check if files exist
    If Not FileExists(scriptPath) Then
        Debug.Print "ERROR: Python script not found at: " & scriptPath
        CallPythonSectorUpdate = False
        Exit Function
    End If

    If Not FileExists(venvPath) Then
        Debug.Print "ERROR: Python venv not found at: " & venvPath
        CallPythonSectorUpdate = False
        Exit Function
    End If

    ' Build command - change to screener directory first
    pythonCmd = "cmd /c cd /d """ & screenerDir & """ && """ & venvPath & """ """ & scriptPath & """ --update-sector """ & sectorName & """"
    Debug.Print "Command: " & pythonCmd

    ' Execute command
    Dim wsh As Object
    Set wsh = CreateObject("WScript.Shell")

    Dim exec As Object
    Set exec = wsh.Exec(pythonCmd)

    ' Wait for completion
    Do While exec.Status = 0
        DoEvents
    Loop

    Dim exitCode As Long
    exitCode = exec.ExitCode
    Debug.Print "Python script exit code: " & exitCode

    ' Get output
    Dim output As String
    output = exec.StdOut.ReadAll
    If Len(output) > 0 Then
        Debug.Print "Python stdout: " & output
    End If

    Dim errorOutput As String
    errorOutput = exec.StdErr.ReadAll
    If Len(errorOutput) > 0 Then
        Debug.Print "Python stderr: " & errorOutput
    End If

    If exitCode = 0 Then
        Debug.Print "Python script completed successfully"
        CallPythonSectorUpdate = True
    Else
        Debug.Print "Python script failed with exit code: " & exitCode
        CallPythonSectorUpdate = False
    End If

    Debug.Print "=== CallPythonSectorUpdate END ==="
    Exit Function

ErrorHandler:
    Debug.Print "ERROR in CallPythonSectorUpdate: " & Err.Description & " (Error " & Err.Number & ")"
    CallPythonSectorUpdate = False
End Function

Private Function FileExists(ByVal filePath As String) As Boolean
    On Error Resume Next
    FileExists = (Dir(filePath) <> "")
    On Error GoTo 0
End Function
Private Sub ParseJSONAndUpdateSheet(ws As Worksheet, jsonFilePath As String, sectorName As String)
    On Error GoTo ErrorHandler
    
    Debug.Print "=== ParseJSONAndUpdateSheet START ==="
    Debug.Print "JSON file: " & jsonFilePath
    Debug.Print "Sector: " & sectorName
    
    ' Declare all variables at the top to avoid duplicate declarations
    Dim jsonContent As String
    Dim fso As Object, ts As Object
    Dim dbQuarters As Variant
    Dim companiesStart As Long, companiesEnd As Long
    Dim companiesArrayStart As Long, companiesArrayEnd As Long
    Dim depth As Long, pos As Long
    Dim char As String
    Dim companiesArrayStr As String
    Dim dbCompanies As Variant
    Dim company As Variant
    
    ' Read JSON file
    Debug.Print "Reading JSON file..."
    Set fso = CreateObject("Scripting.FileSystemObject")
    Set ts = fso.OpenTextFile(jsonFilePath, 1)
    jsonContent = ts.ReadAll
    ts.Close
    Debug.Print "JSON content length (before cleaning): " & Len(jsonContent) & " characters"
    
    ' Strip log lines if present (Python sometimes outputs logs before JSON)
    Dim jsonStart As Long
    jsonStart = InStr(jsonContent, "{")
    If jsonStart > 1 Then
        ' Remove everything before the first "{"
        jsonContent = Mid$(jsonContent, jsonStart)
        Debug.Print "Stripped log lines, JSON starts at position: " & jsonStart
        Debug.Print "JSON content length (after cleaning): " & Len(jsonContent) & " characters"
    ElseIf jsonStart = 0 Then
        Debug.Print "ERROR: No JSON start '{' found in file!"
        Exit Sub
    End If
    
    ' Extract quarters from the sector JSON itself (more reliable than separate query)
    ' First try to get from separate query, but if that fails, extract from sector JSON
    Debug.Print "Getting distinct quarters from database..."
    On Error Resume Next
    dbQuarters = DatabaseQueries.GetSectorQuartersFromDB(sectorName)
    Dim quartersErr As String
    If Err.Number <> 0 Then
        quartersErr = Err.Description
        Err.Clear
        Debug.Print "ERROR calling GetSectorQuartersFromDB: " & quartersErr
        dbQuarters = Array()
    End If
    On Error GoTo ErrorHandler
    
    Dim q As Variant, qCount As Long
    qCount = 0
    On Error Resume Next
    If IsArray(dbQuarters) Then
        For Each q In dbQuarters
            qCount = qCount + 1
        Next q
    End If
    If Err.Number <> 0 Then
        Debug.Print "ERROR iterating quarters array: " & Err.Description
        Err.Clear
        qCount = 0
    End If
    On Error GoTo ErrorHandler
    
    Debug.Print "Quarters query returned " & qCount & " quarters"
    
    ' If quarters query failed, extract from sector JSON
    If qCount = 0 Then
        Debug.Print "Quarters query returned 0, extracting from sector JSON..."
        On Error Resume Next
        dbQuarters = ExtractQuartersFromSectorJSON(jsonContent)
        If Err.Number <> 0 Then
            Debug.Print "ERROR calling ExtractQuartersFromSectorJSON: " & Err.Description
            Err.Clear
            dbQuarters = Array()
        End If
        On Error GoTo ErrorHandler
        
        qCount = 0
        On Error Resume Next
        If IsArray(dbQuarters) Then
            For Each q In dbQuarters
                qCount = qCount + 1
            Next q
        End If
        If Err.Number <> 0 Then
            Debug.Print "ERROR iterating extracted quarters: " & Err.Description
            Err.Clear
            qCount = 0
        End If
        On Error GoTo ErrorHandler
        Debug.Print "Extracted " & qCount & " quarters from sector JSON"
    End If
    
    ' Final check - if still no quarters, log error but continue
    If qCount = 0 Then
        Debug.Print "WARNING: No quarters found from any source - sheet update may fail"
    End If
    
    ' Ensure all quarter headers exist
    Debug.Print "Ensuring quarter headers exist in sheet..."
    EnsureAllQuarterHeaders ws, dbQuarters
    Debug.Print "Quarter headers ensured"
    
    ' Parse companies from JSON
    ' Find companies array - try multiple patterns
    Debug.Print "Parsing companies from JSON..."
    Debug.Print "JSON content preview (first 500 chars): " & Left$(jsonContent, 500)
    
    ' Try different patterns for companies array (pretty-printed JSON has spaces)
    companiesStart = InStr(jsonContent, """companies"": [")
    If companiesStart = 0 Then
        companiesStart = InStr(jsonContent, """companies"":[")
    End If
    If companiesStart = 0 Then
        companiesStart = InStr(jsonContent, """companies"":[ ")
    End If
    
    Debug.Print "Companies array start position: " & companiesStart
    
    ' Also check if companies array is empty
    Dim hasCompanies As Boolean
    hasCompanies = False
    If companiesStart > 0 Then
        ' Check if there are actually companies (not empty array)
        Dim nextChar As String
        Dim searchPos As Long
        searchPos = companiesStart + 12
        Do While searchPos <= Len(jsonContent) And searchPos < companiesStart + 50
            nextChar = Mid$(jsonContent, searchPos, 1)
            If nextChar <> " " And nextChar <> vbCr And nextChar <> vbLf Then
                If nextChar = "]" Then
                    ' Empty array
                    Debug.Print "WARNING: Companies array is empty []"
                Else
                    hasCompanies = True
                    Debug.Print "Companies array has content"
                End If
                Exit Do
            End If
            searchPos = searchPos + 1
        Loop
        End If
        
    If companiesStart = 0 Or Not hasCompanies Then
        Debug.Print "ERROR: No companies array found or array is empty"
        Debug.Print "Full JSON content length: " & Len(jsonContent)
        Debug.Print "Searched for pattern: ""companies"":"""
        
        ' Try to extract error message from JSON if present
        Dim errorStart As Long
        errorStart = InStr(jsonContent, """error""")
        If errorStart > 0 Then
            Dim errorMsgStart As Long, errorMsgEnd As Long
            errorMsgStart = InStr(errorStart, jsonContent, """:""") + 3
            errorMsgEnd = InStr(errorMsgStart, jsonContent, """")
            If errorMsgEnd > errorMsgStart Then
                Dim errorMsg As String
                errorMsg = Mid$(jsonContent, errorMsgStart, errorMsgEnd - errorMsgStart)
                Debug.Print "Error in JSON: " & errorMsg
                MsgBox "Error querying database: " & errorMsg, vbExclamation
            Else
                MsgBox "No companies found in database for sector: " & sectorName & vbCrLf & "JSON returned but companies array missing or empty.", vbExclamation
            End If
        Else
            MsgBox "No companies found in database for sector: " & sectorName, vbExclamation
        End If
        Exit Sub
    End If
    
    ' Extract companies array content
    ' Skip the pattern (could be 12 or 13 chars depending on space)
    If Mid$(jsonContent, companiesStart + 11, 1) = " " Then
        companiesArrayStart = companiesStart + 13 ' Skip """companies"": ["
    Else
        companiesArrayStart = companiesStart + 12 ' Skip """companies"":["
    End If
    Debug.Print "Companies array content start: " & companiesArrayStart
    
    ' Find matching closing bracket
    Debug.Print "Finding matching closing bracket..."
    depth = 0
    pos = companiesArrayStart
    
    Do While pos <= Len(jsonContent) And depth >= 0
        char = Mid$(jsonContent, pos, 1)
        If char = "[" Then
            depth = depth + 1
        ElseIf char = "]" And depth > 0 Then
            depth = depth - 1
            If depth = 0 Then
                companiesArrayEnd = pos
                Exit Do
            End If
        End If
        pos = pos + 1
    Loop
    
    Debug.Print "Companies array end position: " & companiesArrayEnd
    
    If companiesArrayEnd = 0 Then
        ' Fallback: Query each company separately
        Debug.Print "Using fallback: Query each company separately"
        dbCompanies = GetSectorCompaniesList(sectorName)
        
        Dim compCount As Long
        compCount = 0
        For Each company In dbCompanies
            compCount = compCount + 1
            Debug.Print "Updating company " & compCount & ": " & CStr(company)
            UpdateCompanyFromDatabase ws, CStr(company), sectorName
        Next company
        Debug.Print "Updated " & compCount & " companies (fallback method)"
        Exit Sub
    End If
    
    ' Extract companies array string
    companiesArrayStr = Mid$(jsonContent, companiesArrayStart + 1, companiesArrayEnd - companiesArrayStart - 1)
    Debug.Print "Companies array string length: " & Len(companiesArrayStr)
    
    ' Parse each company object (simplified - extract tickers and query individually)
    ' This approach is more reliable than complex JSON parsing
    Debug.Print "Getting company list from database..."
    dbCompanies = GetSectorCompaniesList(sectorName)
    
    Dim totalCompanies As Long
    totalCompanies = 0
    If IsArray(dbCompanies) Then
        For Each company In dbCompanies
            totalCompanies = totalCompanies + 1
        Next company
    End If
    Debug.Print "Found " & totalCompanies & " companies to update"
    
    Dim updatedCount As Long
    updatedCount = 0
    For Each company In dbCompanies
        updatedCount = updatedCount + 1
        Debug.Print "[" & updatedCount & "/" & totalCompanies & "] Updating company: " & CStr(company)
        UpdateCompanyFromDatabase ws, CStr(company), sectorName
        Debug.Print "Company " & CStr(company) & " updated"
    Next company
    
    Debug.Print "=== ParseJSONAndUpdateSheet END (Success) ==="
    Debug.Print "Total companies updated: " & updatedCount
    Exit Sub
    
ErrorHandler:
    Debug.Print "ERROR in ParseJSONAndUpdateSheet: " & Err.Description
    Debug.Print "Error number: " & Err.Number
    Debug.Print "Error at line: " & Erl
    MsgBox "Error parsing JSON: " & Err.Description, vbExclamation
End Sub

' Get list of companies in sector from database
Private Function GetSectorCompaniesList(ByVal sectorName As String) As Variant
    Debug.Print "=== GetSectorCompaniesList START ==="
    Debug.Print "Sector: " & sectorName
    
    ' Query database for company list
    Dim jsonResult As String
    jsonResult = GetSectorDataFromDB(sectorName)
    Debug.Print "JSON result length: " & Len(jsonResult)
    Debug.Print "JSON preview (first 300 chars): " & Left$(jsonResult, 300)
    
    ' Check for errors
    If Left$(Trim$(jsonResult), 5) = "ERROR" Then
        Debug.Print "ERROR: Query failed - " & jsonResult
        GetSectorCompaniesList = Array()
        Exit Function
    End If
    
    ' Strip log lines if present (Python sometimes outputs logs before JSON)
    Dim jsonStartPos As Long
    jsonStartPos = InStr(jsonResult, "{")
    If jsonStartPos > 1 Then
        ' Remove everything before the first "{"
        jsonResult = Mid$(jsonResult, jsonStartPos)
        Debug.Print "Stripped log lines from JSON, starts at position: " & jsonStartPos
        Debug.Print "Cleaned JSON length: " & Len(jsonResult) & " characters"
    ElseIf jsonStartPos = 0 Then
        Debug.Print "ERROR: No JSON start '{' found!"
        GetSectorCompaniesList = Array()
        Exit Function
        End If
        
    ' Extract company tickers from JSON (simplified parsing)
    Dim companies() As String
    Dim ticker As String
    Dim pos As Long, count As Long
    ReDim companies(0 To 100) ' Max 100 companies
    
    count = 0
    Dim searchPos As Long
    searchPos = 1
    
    Debug.Print "Searching for ticker patterns in cleaned JSON..."
    Debug.Print "JSON preview (first 200 chars): " & Left$(jsonResult, 200)
    
    ' Find all "ticker": "XXX" patterns
    ' JSON is pretty-printed, so we need to find the pattern accounting for whitespace
    ' Strategy: Find "ticker" first, then check for ": " or ":" after it
    searchPos = 1
    Do While searchPos > 0 And searchPos <= Len(jsonResult) And count < 100
        ' Find "ticker" keyword first
        Dim tickerKeywordPos As Long
        tickerKeywordPos = InStr(searchPos, jsonResult, """ticker""", vbTextCompare)
        
        If tickerKeywordPos > 0 Then
            ' Found "ticker", now find the colon and value
            ' Skip past "ticker" (8 chars) to find ": " or ":"
            Dim colonPos As Long
            colonPos = InStr(tickerKeywordPos + 8, jsonResult, ":")
            
            If colonPos > tickerKeywordPos + 8 And colonPos < tickerKeywordPos + 15 Then
                ' Found colon, now check for space and opening quote
                Dim valueStart As Long
                valueStart = colonPos + 1
                
                ' Skip whitespace after colon
                Do While valueStart <= Len(jsonResult) And (Mid$(jsonResult, valueStart, 1) = " " Or Mid$(jsonResult, valueStart, 1) = vbTab)
                    valueStart = valueStart + 1
                Loop
                
                ' Check if next char is opening quote
                If valueStart <= Len(jsonResult) And Mid$(jsonResult, valueStart, 1) = """" Then
                    valueStart = valueStart + 1 ' Skip opening quote
                    
                    ' Find closing quote
                    Dim tickerEnd As Long
                    tickerEnd = InStr(valueStart, jsonResult, """")
                    If tickerEnd > valueStart Then
                        ticker = Mid$(jsonResult, valueStart, tickerEnd - valueStart)
                        companies(count) = ticker
                        count = count + 1
                        Debug.Print "Found ticker #" & count & ": " & ticker & " (at position " & tickerKeywordPos & ")"
                        ' Move search position after this ticker to find next one
                        searchPos = tickerEnd + 1
                    Else
                        Debug.Print "WARNING: Found ticker but no closing quote at position " & valueStart
                        searchPos = tickerKeywordPos + 8
                    End If
                Else
                    Debug.Print "WARNING: Found ticker and colon but no opening quote at position " & valueStart
                    searchPos = tickerKeywordPos + 8
                End If
            Else
                Debug.Print "WARNING: Found ticker but no colon nearby at position " & tickerKeywordPos
                searchPos = tickerKeywordPos + 8
            End If
        Else
            ' No more tickers found
            If count = 0 Then
                Debug.Print "WARNING: No 'ticker' keyword found in JSON"
                Debug.Print "First 500 chars: " & Left$(jsonResult, 500)
            End If
            Exit Do
        End If
    Loop
    
    Debug.Print "Total tickers found: " & count
    
    ' Resize array
    If count > 0 Then
        ReDim Preserve companies(0 To count - 1)
        GetSectorCompaniesList = companies
        Debug.Print "=== GetSectorCompaniesList END (Success) ==="
    Else
        Debug.Print "WARNING: No companies found!"
        Debug.Print "JSON content for debugging: " & Left$(jsonResult, 1000)
        GetSectorCompaniesList = Array()
        Debug.Print "=== GetSectorCompaniesList END (Empty) ==="
    End If
End Function

' Update a single company from database
Private Sub UpdateCompanyFromDatabase(ws As Worksheet, ByVal ticker As String, ByVal sectorName As String)
    On Error GoTo ErrorHandler
    
    ' Query database for this specific company (using DatabaseQueries module)
    Dim jsonResult As String
    jsonResult = DatabaseQueries.ExecutePythonQuery("--ticker " & ticker)
    
    ' Check for errors
    If Left$(Trim$(jsonResult), 5) = "ERROR" Then
        Exit Sub
    End If
    
    ' Parse company data (simplified)
    Dim companyName As String
    Dim quarters As Variant ' Normalized quarters for column matching
    Dim dbQuarters As Variant ' Database format quarters for JSON extraction
    
    ' Extract company name
    Dim nameStart As Long, nameEnd As Long
    nameStart = InStr(jsonResult, """company_name"":""") + 17
    If nameStart > 17 Then
        nameEnd = InStr(nameStart, jsonResult, """")
        If nameEnd > nameStart Then
            companyName = Mid$(jsonResult, nameStart, nameEnd - nameStart)
        End If
    End If
    If Len(companyName) = 0 Then companyName = ticker
    Debug.Print "    Company name: " & companyName
    
    ' Extract quarters - keep both database format and normalized format
    Debug.Print "    Extracting quarters from JSON..."
    Dim quartersStart As Long, quartersEnd As Long
    quartersStart = InStr(jsonResult, """quarters"":[")
    Debug.Print "    Quarters array start: " & quartersStart
    If quartersStart > 0 Then
        quartersStart = quartersStart + 11
        quartersEnd = InStr(quartersStart, jsonResult, "]")
        Debug.Print "    Quarters array end: " & quartersEnd
        If quartersEnd > quartersStart Then
            Dim quartersStr As String
            quartersStr = Mid$(jsonResult, quartersStart, quartersEnd - quartersStart)
            Debug.Print "    Quarters string (raw): " & quartersStr
            
            ' Remove brackets and quotes, but keep spaces
            quartersStr = Replace$(quartersStr, "[", "")
            quartersStr = Replace$(quartersStr, "]", "")
            quartersStr = Replace$(quartersStr, """", "")
            
            ' Split by comma to get raw quarters (database format: "Dec 2022")
            Dim quarterParts() As String
            quarterParts = Split(quartersStr, ",")
            
            ' Create arrays for both formats
            Dim normalizedQuarters() As String
            Dim dbQuartersArray() As String
            ReDim normalizedQuarters(0 To UBound(quarterParts))
            ReDim dbQuartersArray(0 To UBound(quarterParts))
            
            Dim i As Long
            For i = 0 To UBound(quarterParts)
                Dim rawQuarter As String, normalizedQuarter As String
                rawQuarter = Trim$(quarterParts(i))
                Debug.Print "    Raw quarter " & i & ": '" & rawQuarter & "'"
                
                ' Store database format
                dbQuartersArray(i) = rawQuarter
                
                ' Normalize for sheet headers
    On Error Resume Next
                normalizedQuarter = Application.Run("PopulateSectorFromFacts.NormalizeQuarterLabel", rawQuarter)
                If Err.Number <> 0 Then
                    Err.Clear
                    ' Fallback: manual normalization for "Dec 2022" -> "Dec-22"
                    Dim spacePos As Long
                    spacePos = InStr(rawQuarter, " ")
                    If spacePos > 0 Then
                        Dim monthPart As String, yearPart As String
                        monthPart = Trim$(Left$(rawQuarter, spacePos - 1))
                        yearPart = Trim$(Mid$(rawQuarter, spacePos + 1))
                        If Len(yearPart) = 4 Then yearPart = Right$(yearPart, 2)
                        normalizedQuarter = monthPart & "-" & yearPart
                    Else
                        normalizedQuarter = rawQuarter
                    End If
                End If
    On Error GoTo 0
    
                normalizedQuarters(i) = normalizedQuarter
                Debug.Print "    Normalized quarter " & i & ": '" & normalizedQuarter & "'"
            Next i
            
            quarters = normalizedQuarters ' For sheet column matching
            dbQuarters = dbQuartersArray ' For JSON value extraction
            
            Dim qCount As Long
            qCount = 0
            Dim q As Variant
            For Each q In quarters
                qCount = qCount + 1
            Next q
            Debug.Print "    Found " & qCount & " quarters"
        Else
            Debug.Print "    WARNING: Could not find quarters array end"
    End If
    Else
        Debug.Print "    WARNING: Could not find quarters array"
    End If
    
    ' Find or create company block
    Dim startRow As Long
    startRow = GetOrCreateCompanyBlock(ws, ticker, companyName)
    
    ' Update company data - pass both normalized quarters (for column matching) and dbQuarters (for JSON extraction)
    UpdateCompanyDataFromDB ws, startRow, ticker, companyName, jsonResult, quarters, dbQuarters
    
    Exit Sub
    
ErrorHandler:
    ' Continue with next company on error
End Sub

' Update company data from database JSON
' quarters: normalized quarters for column matching (e.g., "Dec-22")
' dbQuarters: database format quarters for JSON extraction (e.g., "Dec 2022")
Private Sub UpdateCompanyDataFromDB(ws As Worksheet, startRow As Long, ticker As String, companyName As String, jsonData As String, quarters As Variant, dbQuarters As Variant)
    On Error GoTo ErrorHandler
    
    Debug.Print "    UpdateCompanyDataFromDB: Start row=" & startRow & ", Ticker=" & ticker & ", Company=" & companyName
    
    Dim metrics As Variant
    metrics = GetMetricsArray()
    Debug.Print "    Total metrics: " & (UBound(metrics) + 1)
    
    ' Put company name in first row (use companyName, not ticker)
    ws.Cells(startRow, 1).Value = companyName
    Debug.Print "    Company name written to row " & startRow & ": " & companyName
    
    ' Update each metric
    Dim i As Long, metric As Variant
    Dim metricsUpdated As Long
    metricsUpdated = 0
    
    For i = 0 To UBound(metrics)
        metric = metrics(i)
        
        ' Put metric name in column A
        ws.Cells(startRow + i + 1, 1).Value = metric
        
        ' Update values for each quarter
        ' Use normalized quarters for column matching, but dbQuarters for JSON extraction
        Dim q As Variant, dbQ As Variant, qIdx As Long
        Dim valuesWritten As Long
        valuesWritten = 0
        qIdx = 0
        
        ' Iterate through normalized quarters for column matching
        For Each q In quarters
            ' Find quarter column using normalized format
        Dim col As Long
            col = GetQuarterColumn(ws, CStr(q))
            
            If col > 0 Then
                ' Get corresponding database format quarter for JSON extraction
                Dim dbQuarter As String
                If IsArray(dbQuarters) And qIdx <= UBound(dbQuarters) Then
                    dbQuarter = CStr(dbQuarters(qIdx))
                Else
                    ' Fallback: convert normalized to database format
                    Dim spacePos2 As Long, monthPart2 As String, yearPart2 As String
                    spacePos2 = InStr(CStr(q), "-")
                    If spacePos2 > 0 Then
                        monthPart2 = Left$(CStr(q), spacePos2 - 1)
                        yearPart2 = Mid$(CStr(q), spacePos2 + 1)
                        If Len(yearPart2) = 2 Then
                            dbQuarter = monthPart2 & " 20" & yearPart2
                        Else
                            dbQuarter = CStr(q)
                        End If
                    Else
                        dbQuarter = CStr(q)
                    End If
                End If
                
                ' Extract value from JSON using database format quarter
                Dim value As Variant
                value = ExtractMetricValueFromJSON(jsonData, CStr(metric), dbQuarter)
                
                If Not IsEmpty(value) Then
                    ws.Cells(startRow + i + 1, col).Value = value
                    valuesWritten = valuesWritten + 1
                    Debug.Print "      [" & metric & "][" & CStr(q) & "] = " & value
                Else
                    Debug.Print "      [" & metric & "][" & CStr(q) & "] = (no value found)"
                End If
            Else
                Debug.Print "    WARNING: Quarter column not found for " & CStr(q)
            End If
            
            qIdx = qIdx + 1
        Next q
        
        If valuesWritten > 0 Then
            metricsUpdated = metricsUpdated + 1
            Debug.Print "    Metric [" & metric & "]: " & valuesWritten & " values written"
        End If
    Next i
    
    Debug.Print "    Updated " & metricsUpdated & " metrics with data"
    
    ' Apply formatting
    ApplyCompanyFormatting ws, startRow
    Debug.Print "    Formatting applied"
    
    Exit Sub
    
ErrorHandler:
    Debug.Print "    ERROR in UpdateCompanyDataFromDB: " & Err.Description & " (Error " & Err.Number & ")"
    ' Continue on error
End Sub

' Extract metric value from JSON string (simplified parsing)
' Handles both normalized format ("Dec-22") and database format ("Dec 2022")
Private Function ExtractMetricValueFromJSON(jsonData As String, metricName As String, quarter As String) As Variant
    On Error GoTo ErrorHandler
    
    ' Look for pattern: "metric_name": {"quarter": value, ...}
    Dim searchPattern As String
    searchPattern = """" & metricName & """:{"
    
    Dim metricStart As Long
    metricStart = InStr(1, jsonData, searchPattern, vbTextCompare)
    
    If metricStart > 0 Then
        ' Database JSON uses "Dec 2022" format, so convert normalized "Dec-22" to "Dec 2022"
        Dim dbQuarterFormat As String
        Dim spacePos As Long, monthPart As String, yearPart As String
        spacePos = InStr(quarter, "-")
        If spacePos > 0 Then
            monthPart = Left$(quarter, spacePos - 1)
            yearPart = Mid$(quarter, spacePos + 1)
            ' Assume 2000s if 2-digit year
            If Len(yearPart) = 2 Then
                dbQuarterFormat = monthPart & " 20" & yearPart
            Else
                dbQuarterFormat = monthPart & " " & yearPart
            End If
        Else
            ' Already in database format or unknown format
            dbQuarterFormat = quarter
        End If
        
        ' Search for database format first (most likely match)
        Dim quarterPattern As String
        quarterPattern = """" & dbQuarterFormat & """:"
        
        Dim quarterStart As Long
        quarterStart = InStr(metricStart, jsonData, quarterPattern, vbTextCompare)
        
        ' If not found, try normalized format as fallback
        If quarterStart = 0 Then
            quarterPattern = """" & quarter & """:"
            quarterStart = InStr(metricStart, jsonData, quarterPattern, vbTextCompare)
            If quarterStart > 0 Then
                Debug.Print "      Found using normalized format: '" & quarter & "'"
            End If
        Else
            Debug.Print "      Found using database format: '" & dbQuarterFormat & "'"
        End If
        
        If quarterStart > 0 Then
            ' Extract value
            quarterStart = quarterStart + Len(quarterPattern)
            Dim valueEnd As Long
            valueEnd = InStr(quarterStart, jsonData, ",")
            If valueEnd = 0 Then valueEnd = InStr(quarterStart, jsonData, "}")
            If valueEnd > quarterStart Then
                Dim valueStr As String
                valueStr = Trim$(Mid$(jsonData, quarterStart, valueEnd - quarterStart))
                ' Remove quotes if present
                valueStr = Replace$(valueStr, """", "")
                
                Debug.Print "      Extracted value string: '" & valueStr & "'"
                
                ' Convert to number
                If IsNumeric(valueStr) Then
                    ExtractMetricValueFromJSON = CDbl(valueStr)
                    Debug.Print "      Value extracted successfully: " & CDbl(valueStr)
                    Exit Function
                Else
                    Debug.Print "      WARNING: Value not numeric: '" & valueStr & "'"
                End If
            End If
        Else
            Debug.Print "      WARNING: Quarter pattern not found for: '" & quarter & "'"
        End If
    Else
        Debug.Print "      WARNING: Metric pattern not found: '" & metricName & "'"
        End If
        
ErrorHandler:
    ExtractMetricValueFromJSON = Empty
End Function

' Get or create company block
Private Function GetOrCreateCompanyBlock(ws As Worksheet, ByVal ticker As String, ByVal companyName As String) As Long
    Dim startRow As Long
    
    ' Try to find existing company
    startRow = FindCompanyStartRow(ws, ticker)
    
    If startRow > 0 Then
        ' Company exists
        GetOrCreateCompanyBlock = startRow
        Exit Function
    End If
    
    ' Company doesn't exist, create it
    Dim lastRow As Long
    lastRow = FindLastCompanyEndRow(ws)
    
    ' Start new company at next available row
    startRow = lastRow + 1
    
    ' Create company block structure
    CreateCompanyBlock ws, startRow, ticker, companyName
    
    GetOrCreateCompanyBlock = startRow
End Function

' Find company start row
Private Function FindCompanyStartRow(ws As Worksheet, ByVal ticker As String) As Long
    Dim r As Long
        Dim cellVal As String
    
    For r = COMPANY_START_ROW To 1000
        cellVal = CStr(ws.Cells(r, 1).Value)
        If UCase$(cellVal) = UCase$(ticker) Or InStr(UCase$(cellVal), UCase$(ticker)) > 0 Then
            FindCompanyStartRow = r
            Exit Function
        End If
    Next
    
    FindCompanyStartRow = 0
End Function

' Find last company end row
Private Function FindLastCompanyEndRow(ws As Worksheet) As Long
    Dim r As Long, lastRowWithData As Long
    lastRowWithData = COMPANY_START_ROW - 1
    
    ' Find last row with data in column A
    For r = COMPANY_START_ROW To 1000
        If Len(Trim$(CStr(ws.Cells(r, 1).Value))) > 0 Then
            lastRowWithData = r
        Else
            ' Check if next few rows are also empty (company block ended)
            Dim emptyCount As Long
            emptyCount = 0
            Dim checkRow As Long
            For checkRow = r To r + 5
                If Len(Trim$(CStr(ws.Cells(checkRow, 1).Value))) = 0 Then
                    emptyCount = emptyCount + 1
                End If
            Next checkRow
            
            If emptyCount >= 5 Then
                ' Found end of last company block
                Exit For
            End If
        End If
    Next
    
    ' Return row after last company block (add buffer for metrics)
    If lastRowWithData > 0 Then
        ' Find which row is company name (every 16th row starting from row 3)
        ' Company names are at: 3, 19, 35, 51, etc.
        Dim companyRow As Long
        companyRow = lastRowWithData
        Do While (companyRow - COMPANY_START_ROW) Mod METRICS_PER_COMPANY <> 0 And companyRow > COMPANY_START_ROW
            companyRow = companyRow - 1
        Loop
        
        ' Return end of this company block (16 rows per company)
        FindLastCompanyEndRow = companyRow + METRICS_PER_COMPANY - 1
    Else
        FindLastCompanyEndRow = COMPANY_START_ROW - 1
    End If
End Function

' Create new company block
Private Sub CreateCompanyBlock(ws As Worksheet, startRow As Long, ticker As String, companyName As String)
    Dim metrics As Variant
    metrics = GetMetricsArray()
    
    Dim i As Long
    ' Row 0: Company name
    ws.Cells(startRow, 1).Value = IIf(Len(companyName) > 0, companyName, ticker)
    
    ' Rows 1-15: Metrics
    For i = 0 To UBound(metrics)
        ws.Cells(startRow + i + 1, 1).Value = metrics(i)
    Next i
End Sub

' Ensure all quarter headers exist
Private Sub EnsureAllQuarterHeaders(ws As Worksheet, quarters As Variant)
    On Error GoTo ErrorHandler
    
    Debug.Print "  EnsureAllQuarterHeaders: Checking quarters..."
    
    ' Check if quarters is valid
    If IsEmpty(quarters) Then
        Debug.Print "  WARNING: Quarters is Empty"
        Exit Sub
    End If
    
    If Not IsArray(quarters) Then
        Debug.Print "  WARNING: Quarters is not an array"
        Exit Sub
    End If
    
    ' Check if array has elements
    Dim quarterCount As Long
    quarterCount = 0
    Dim q As Variant
    For Each q In quarters
        quarterCount = quarterCount + 1
    Next q
    
    If quarterCount = 0 Then
        Debug.Print "  WARNING: Quarters array is empty"
        Exit Sub
    End If
    
    Debug.Print "  Processing " & quarterCount & " quarters..."
    
    Dim createdCount As Long, existingCount As Long
    createdCount = 0
    existingCount = 0
    
    For Each q In quarters
        Dim quarterStr As String
        On Error Resume Next
        quarterStr = CStr(q)
        If Err.Number <> 0 Then
            Err.Clear
            Debug.Print "    WARNING: Could not convert quarter to string, skipping"
            GoTo NextQuarter
        End If
        On Error GoTo ErrorHandler
        
        Debug.Print "    Checking quarter: " & quarterStr
        
        ' Check if quarter column exists
            Dim col As Long
        col = Application.Run("PopulateSectorFromFacts.GetQuarterColumn", ws, quarterStr)
            
        If col = 0 Then
            ' Quarter doesn't exist, create it
            Debug.Print "    Quarter not found, creating column..."
            col = CreateQuarterColumn(ws, quarterStr)
            If col > 0 Then
                createdCount = createdCount + 1
                Debug.Print "    Quarter column created at column: " & col
            Else
                Debug.Print "    ERROR: Failed to create quarter column"
            End If
        Else
            existingCount = existingCount + 1
            Debug.Print "    Quarter found at column: " & col
        End If
        
NextQuarter:
    Next q
    
    Debug.Print "  Quarter headers: " & existingCount & " existing, " & createdCount & " created"
    Exit Sub
    
ErrorHandler:
    Debug.Print "  ERROR in EnsureAllQuarterHeaders: " & Err.Description & " (Error " & Err.Number & ")"
    Debug.Print "  Error at line: " & Erl
End Sub

' Create new quarter column
Private Function CreateQuarterColumn(ws As Worksheet, quarter As String) As Long
    Dim lastCol As Long
    lastCol = FindLastUsedColumn(ws)
    
    If lastCol < QUARTER_START_COL Then lastCol = QUARTER_START_COL - 1
    
    Dim newCol As Long
    newCol = lastCol + 1
    
    ' Add header
    ws.Cells(QUARTER_HEADER_ROW, newCol).Value = quarter
    ws.Cells(QUARTER_HEADER_ROW, newCol).Font.Bold = True
    ws.Cells(QUARTER_HEADER_ROW, newCol).Interior.Color = RGB(200, 220, 255)
    ws.Cells(QUARTER_HEADER_ROW, newCol).ColumnWidth = 12
    
    CreateQuarterColumn = newCol
End Function

' Get quarter column number - matches PopulateSectorFromFacts logic exactly
Private Function GetQuarterColumn(ws As Worksheet, quarter As String) As Long
    ' Use the same logic as PopulateSectorFromFacts.GetQuarterColumn
    ' Use Application.Run to explicitly call the function from PopulateSectorFromFacts module
    On Error Resume Next
    Dim col As Long
    col = Application.Run("PopulateSectorFromFacts.GetQuarterColumn", ws, quarter)
    If Err.Number = 0 And col > 0 Then
        GetQuarterColumn = col
        Exit Function
    End If
    Err.Clear
    On Error GoTo 0
    
    ' Fallback: use our own logic
    Dim lastCol As Long
    lastCol = FindLastUsedColumn(ws)
    
    Dim c As Long
    For c = QUARTER_START_COL To lastCol
        Dim cellVal As Variant
        cellVal = ws.Cells(QUARTER_HEADER_ROW, c).Value
        
        Dim cellStr As String
        If IsNumeric(cellVal) And cellVal > 1000 Then
            ' Excel date serial number - try multiple date formats
            On Error Resume Next
            cellStr = Format$(cellVal, "mm-dd-yyyy")
            If Err.Number <> 0 Then
                Err.Clear
                cellStr = Format$(cellVal, "dd-mm-yyyy")
                If Err.Number <> 0 Then
                    Err.Clear
                    cellStr = Format$(cellVal, "mm/dd/yyyy")
                    If Err.Number <> 0 Then
                        cellStr = CStr(cellVal)
                    End If
                End If
            End If
            On Error GoTo 0
        Else
            cellStr = CStr(cellVal)
                    End If
        
        ' Normalize and compare - use Application.Run to call the public function from PopulateSectorFromFacts module
        Dim normalized As String
        On Error Resume Next
        normalized = Application.Run("PopulateSectorFromFacts.NormalizeQuarterLabel", cellStr)
        If Err.Number <> 0 Then normalized = ""
        Err.Clear
        On Error GoTo 0
        
        Dim quarterNorm As String
        On Error Resume Next
        quarterNorm = Application.Run("PopulateSectorFromFacts.NormalizeQuarterLabel", quarter)
        If Err.Number <> 0 Then quarterNorm = ""
        Err.Clear
        On Error GoTo 0
        
        Debug.Print "    Comparing: header='" & cellStr & "' (norm='" & normalized & "') vs quarter='" & quarter & "' (norm='" & quarterNorm & "')"
        
        If normalized = quarterNorm Then
            Debug.Print "    Match found at column: " & c
            GetQuarterColumn = c
            Exit Function
                End If
        
        ' Also try direct comparison
        If cellStr = quarter Then
            Debug.Print "    Direct match found at column: " & c
            GetQuarterColumn = c
            Exit Function
            End If
    Next
    
    Debug.Print "    Quarter column not found for: " & quarter
    GetQuarterColumn = 0
End Function

' Find last used column in header row
Private Function FindLastUsedColumn(ws As Worksheet) As Long
    Dim c As Long
    For c = QUARTER_START_COL To 200
        Dim cellVal As Variant
        cellVal = ws.Cells(QUARTER_HEADER_ROW, c).Value
        If IsEmpty(cellVal) Or IsNull(cellVal) Or Trim$(CStr(cellVal)) = "" Then
            FindLastUsedColumn = c - 1
            Exit Function
        End If
    Next
    FindLastUsedColumn = 200
End Function

' Ensure sector sheet exists (creates complete structure if needed)
Private Function EnsureSectorSheet(ByVal sectorName As String) As Worksheet
    On Error Resume Next
    Set EnsureSectorSheet = ThisWorkbook.Sheets(sectorName)
    On Error GoTo 0
    
    If EnsureSectorSheet Is Nothing Then
        Debug.Print "Creating new sector sheet: " & sectorName
        
        ' Create new sheet at the end
        Set EnsureSectorSheet = ThisWorkbook.Sheets.Add(After:=ThisWorkbook.Sheets(ThisWorkbook.Sheets.Count))
        EnsureSectorSheet.Name = sectorName
        
        ' Set up complete header structure
        With EnsureSectorSheet
            ' Row 1: Company header
            .Range("A1").Value = "Company"
            .Range("A1").Font.Bold = True
            .Range("A1").Interior.Color = RGB(200, 220, 255)
            
            ' Row 2: Ticker header
            .Range("A2").Value = "Ticker"
            .Range("A2").Font.Bold = True
            .Range("A2").Interior.Color = RGB(200, 220, 255)
            
            ' Set column widths
            .Columns("A:A").ColumnWidth = 25  ' Company name
            .Columns("B:Z").ColumnWidth = 12  ' Data columns
            
            ' Freeze panes at B3 (freeze first 2 rows and first column)
            .Range("B3").Select
            ActiveWindow.FreezePanes = True
            
            ' Select A1 to reset position
            .Range("A1").Select
        End With
        
        Debug.Print "New sector sheet created successfully: " & sectorName
        MsgBox "New sector sheet '" & sectorName & "' created successfully!" & vbCrLf & _
               "The sheet is ready to receive company data.", vbInformation, "Sheet Created"
    Else
        Debug.Print "Sector sheet already exists: " & sectorName
    End If
End Function

' Extract quarters from sector JSON (fallback when quarters query fails)
Private Function ExtractQuartersFromSectorJSON(jsonContent As String) As Variant
    On Error GoTo ErrorHandler
    
    Debug.Print "=== ExtractQuartersFromSectorJSON START ==="
    
    ' Find quarters array in JSON - try both patterns
    Dim quartersStart As Long, quartersEnd As Long
    quartersStart = InStr(jsonContent, """quarters"": [")
    If quartersStart = 0 Then
        quartersStart = InStr(jsonContent, """quarters"":[")
    End If
    
    If quartersStart > 0 Then
        ' Skip the pattern
        If Mid$(jsonContent, quartersStart + 10, 1) = " " Then
            quartersStart = quartersStart + 12 ' Skip """quarters"": ["
        Else
            quartersStart = quartersStart + 11 ' Skip """quarters"":["
        End If
        
        quartersEnd = InStr(quartersStart, jsonContent, "]")
        If quartersEnd > quartersStart Then
            Dim quartersStr As String
            quartersStr = Mid$(jsonContent, quartersStart, quartersEnd - quartersStart)
            Debug.Print "Quarters string (raw): " & quartersStr
            
            ' Remove brackets and quotes
            quartersStr = Replace$(quartersStr, "[", "")
            quartersStr = Replace$(quartersStr, "]", "")
            quartersStr = Replace$(quartersStr, """", "")
            
            ' Split by comma and normalize
            Dim quarterParts() As String
            quarterParts = Split(quartersStr, ",")
            
            Dim normalizedQuarters() As String
            ReDim normalizedQuarters(0 To UBound(quarterParts))
            
            Dim i As Long
            For i = 0 To UBound(quarterParts)
                Dim rawQuarter As String, normalizedQuarter As String
                rawQuarter = Trim$(quarterParts(i))
                Debug.Print "  Raw quarter " & i & ": '" & rawQuarter & "'"
                
                ' Normalize
                On Error Resume Next
                normalizedQuarter = Application.Run("PopulateSectorFromFacts.NormalizeQuarterLabel", rawQuarter)
                If Err.Number <> 0 Then
                    Err.Clear
                    ' Fallback normalization
                    Dim spacePos As Long
                    spacePos = InStr(rawQuarter, " ")
                    If spacePos > 0 Then
                        Dim monthPart As String, yearPart As String
                        monthPart = Trim$(Left$(rawQuarter, spacePos - 1))
                        yearPart = Trim$(Mid$(rawQuarter, spacePos + 1))
                        If Len(yearPart) = 4 Then yearPart = Right$(yearPart, 2)
                        normalizedQuarter = monthPart & "-" & yearPart
                    Else
                        normalizedQuarter = rawQuarter
                    End If
                End If
                On Error GoTo 0
                
                normalizedQuarters(i) = normalizedQuarter
                Debug.Print "  Normalized quarter " & i & ": '" & normalizedQuarter & "'"
    Next i
            
            ExtractQuartersFromSectorJSON = normalizedQuarters
            Debug.Print "=== ExtractQuartersFromSectorJSON END (Success) ==="
            Exit Function
        End If
    End If
    
ErrorHandler:
    Debug.Print "ERROR in ExtractQuartersFromSectorJSON: " & Err.Description
    ExtractQuartersFromSectorJSON = Array()
End Function

' Normalize quarter label (call existing function from PopulateSectorFromFacts module)
Private Function NormalizeQuarterLabel(ByVal s As String) As String
    On Error Resume Next
    ' Use Application.Run to call the public function from PopulateSectorFromFacts module
    NormalizeQuarterLabel = Application.Run("PopulateSectorFromFacts.NormalizeQuarterLabel", s)
    If Err.Number = 0 Then
        Exit Function
    End If
    Err.Clear
    
    ' Fallback: simplified normalization
    Dim monNames As Variant
    monNames = Array("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
    
    s = Trim$(s)
    If Len(s) = 0 Then
        NormalizeQuarterLabel = ""
        Exit Function
    End If
    
    ' Try to parse date formats
    If InStr(s, "-") > 0 And Len(s) >= 8 Then
        Dim parts() As String
        parts = Split(s, "-")
        If UBound(parts) >= 2 Then
            If IsNumeric(parts(0)) And IsNumeric(parts(1)) And IsNumeric(parts(2)) Then
                Dim day As Integer, month As Integer, year As Integer
                ' Assume DD-MM-YYYY format if first part > 12
                If CInt(parts(0)) > 12 Then
                    day = CInt(parts(0))
                    month = CInt(parts(1))
                    year = CInt(parts(2))
                Else
                    ' Ambiguous - assume DD-MM-YYYY (common in India)
                    day = CInt(parts(0))
                    month = CInt(parts(1))
                    year = CInt(parts(2))
                End If
                
                If month >= 1 And month <= 12 And year > 2000 Then
                    Dim mon As String
                    mon = monNames(month - 1)
                    Dim yr As String
                    yr = Format$(year, "00")
                    NormalizeQuarterLabel = mon & "-" & Right$(yr, 2)
                    Exit Function
                End If
            End If
        End If
    End If
    
    ' Return as-is if already in Mon-YY format
    NormalizeQuarterLabel = Trim$(s)
    On Error GoTo 0
End Function

' Apply formatting to company block
Private Sub ApplyCompanyFormatting(ws As Worksheet, startRow As Long)
    On Error Resume Next
    
        Dim lastCol As Long
        lastCol = FindLastUsedColumn(ws)
    If lastCol < QUARTER_START_COL Then Exit Sub
    
    ' Apply borders
    ws.Range(ws.Cells(startRow, 1), ws.Cells(startRow + METRICS_PER_COMPANY - 1, lastCol)).Borders.Weight = 1
    
    ' Set row heights
    Dim i As Long
    For i = 0 To METRICS_PER_COMPANY - 1
        ws.Rows(startRow + i).RowHeight = 18
    Next i
    
    On Error GoTo 0
End Sub

' Public function to manually update a sector sheet
Public Sub ManualUpdateSectorSheet()
    Dim sectorName As String
    sectorName = InputBox("Enter sector name to update (e.g., IT, Banking, Energy):", "Update Sector Sheet", "IT")
    
    If Len(Trim$(sectorName)) > 0 Then
        UpdateSectorSheetFromDatabase sectorName
    End If
End Sub

' Auto-update sector sheet for a ticker (called after scraping)
Public Sub AutoUpdateSectorForTicker(ByVal ticker As String)
    ' Get sector from database or Facts_Queries
    Dim sector As String
    sector = GetSectorForTicker(ticker)
    
    If Len(sector) > 0 Then
        UpdateSectorSheetFromDatabase sector
    End If
End Sub

' Get sector for a ticker (from Facts_Queries or database)
Private Function GetSectorForTicker(ByVal ticker As String) As String
    On Error Resume Next
    
    ' Try to get from Facts_Queries sheet first
    Dim wsFacts As Worksheet
    Set wsFacts = ThisWorkbook.Sheets("Facts_Queries")
    
    Dim lastRow As Long
    lastRow = wsFacts.Cells(wsFacts.Rows.Count, 1).End(xlUp).Row
    
    Dim i As Long
    For i = 2 To lastRow
        If UCase$(wsFacts.Cells(i, 1).Value) = UCase$(ticker) Then
            GetSectorForTicker = CStr(wsFacts.Cells(i, 3).Value)
            Exit Function
    End If
    Next
    
    ' If not found in Facts_Queries, query database (using DatabaseQueries module)
    Dim jsonResult As String
    jsonResult = DatabaseQueries.ExecutePythonQuery("--ticker " & ticker)
    
    If InStr(jsonResult, """sector""") > 0 Then
        Dim sectorStart As Long, sectorEnd As Long
        sectorStart = InStr(jsonResult, """sector"":""") + 10
        If sectorStart > 10 Then
            sectorEnd = InStr(sectorStart, jsonResult, """")
            If sectorEnd > sectorStart Then
                GetSectorForTicker = Mid$(jsonResult, sectorStart, sectorEnd - sectorStart)
            End If
        End If
    End If
    
    On Error GoTo 0
End Function
