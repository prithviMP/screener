Attribute VB_Name = "DatabaseQueries"
' Database Query Module for VBA
' Provides functions to query database via Python bridge and parse JSON responses

Option Explicit

Private Const PYTHON_SCRIPT_PATH As String = "..\query_database_api.py"
Private Const VENV_PYTHON_PATH As String = "..\venv\Scripts\python.exe"

' Execute Python query and get JSON response
Public Function ExecutePythonQuery(ByVal command As String) As String
    On Error GoTo ErrorHandler
    
    Debug.Print "=== ExecutePythonQuery START ==="
    Debug.Print "Command: " & command
    Debug.Print "Timestamp: " & Now()
    
    Dim pythonPath As String
    Dim scriptPath As String
    Dim fullCommand As String
    Dim outputFile As String
    Dim jsonOutput As String
    Dim fso As Object
    Dim ts As Object
    
    Set fso = CreateObject("Scripting.FileSystemObject")
    Debug.Print "FileSystemObject created"
    
    ' Build paths relative to workbook location
    ' Workbook is in excel_frontend/, but Python script is in screener/
    Dim workbookDir As String
    workbookDir = ThisWorkbook.Path
    Debug.Print "Workbook directory: " & workbookDir
    
    ' Get parent directory (screener/)
    Dim parentDir As String
    Dim fsoParent As Object
    Set fsoParent = CreateObject("Scripting.FileSystemObject")
    parentDir = fsoParent.GetParentFolderName(workbookDir)
    Debug.Print "Parent directory (screener/): " & parentDir
    
    ' Try venv Python first, fallback to system Python
    ' VENV_PYTHON_PATH is "..\venv\Scripts\python.exe", so remove "..\" prefix
    Dim venvName As String
    venvName = Replace$(VENV_PYTHON_PATH, "..\", "")
    Dim venvPath As String
    venvPath = parentDir & "\" & venvName
    If fso.FileExists(venvPath) Then
        pythonPath = venvPath
    Else
        ' Try relative path from workbook
        venvPath = workbookDir & "\" & venvName
        If fso.FileExists(venvPath) Then
            pythonPath = venvPath
        Else
            pythonPath = "python"
        End If
    End If
    
    ' Get script path (in screener/ directory)
    ' PYTHON_SCRIPT_PATH is "..\query_database_api.py", so remove "..\" prefix
    Dim scriptName As String
    scriptName = Replace$(PYTHON_SCRIPT_PATH, "..\", "")
    Debug.Print "Script name: " & scriptName
    
    Dim scriptPath1 As String, scriptPath2 As String
    scriptPath1 = parentDir & "\" & scriptName
    scriptPath2 = workbookDir & "\" & scriptName
    
    Debug.Print "Checking script path 1: " & scriptPath1 & " - Exists: " & fso.FileExists(scriptPath1)
    Debug.Print "Checking script path 2: " & scriptPath2 & " - Exists: " & fso.FileExists(scriptPath2)
    
    If fso.FileExists(scriptPath1) Then
        scriptPath = scriptPath1
        Debug.Print "Using script path: " & scriptPath1
    ElseIf fso.FileExists(scriptPath2) Then
        scriptPath = scriptPath2
        Debug.Print "Using script path: " & scriptPath2
    Else
        scriptPath = scriptPath1 ' Use parent dir path anyway
        Debug.Print "Using default script path: " & scriptPath1
    End If
    
    ' Check if script exists
    If Not fso.FileExists(scriptPath) Then
        Debug.Print "ERROR: Python script not found at " & scriptPath
        ExecutePythonQuery = "ERROR: Python script not found at " & scriptPath
        Exit Function
    End If
    Debug.Print "Script found at: " & scriptPath
    
    ' Create temporary output file in parent directory (screener/)
    outputFile = parentDir & "\temp_query_output.json"
    Debug.Print "Output file path: " & outputFile
    
    ' Build command - change to screener directory first, then run Python
    ' This ensures Python can import modules correctly
    Dim scriptNameOnly As String
    scriptNameOnly = fso.GetFileName(scriptPath)
    Debug.Print "Script name only: " & scriptNameOnly
    
    ' Use cmd.exe with cd command to change directory, then run Python
    ' Wrap everything in quotes and use && to chain commands
    fullCommand = "cmd /c cd /d """ & parentDir & """ && """ & pythonPath & """ """ & scriptNameOnly & """ " & command & " > """ & outputFile & """ 2>&1"
    Debug.Print "Full command: " & fullCommand
    
    ' Execute command (hidden)
    Dim shell As Object
    Set shell = CreateObject("WScript.Shell")
    Debug.Print "Executing command..."
    Dim exitCode As Integer
    exitCode = shell.Run(fullCommand, 0, True) ' Wait for completion, hidden window
    Debug.Print "Command exit code: " & exitCode
    
    ' Wait a bit for file to be written (increase wait time)
    Debug.Print "Waiting 2 seconds for file to be written..."
    Application.Wait Now + TimeValue("0:00:02")
    
    ' Read output file
    Debug.Print "Checking if output file exists: " & outputFile
    Debug.Print "File exists: " & fso.FileExists(outputFile)
    
    If fso.FileExists(outputFile) Then
        Debug.Print "Reading output file..."
        Set ts = fso.OpenTextFile(outputFile, 1) ' 1 = ForReading
        jsonOutput = ts.ReadAll
        ts.Close
        
        Debug.Print "Output length: " & Len(jsonOutput) & " characters"
        Debug.Print "First 200 chars of output: " & Left$(jsonOutput, 200)
        
        ' Clean up temp file
        On Error Resume Next
        Kill outputFile
        On Error GoTo 0
        Debug.Print "Temp file cleaned up"
        
        ' Strip log lines (lines starting with timestamp pattern like "2025-11-03" or containing "INFO"/"ERROR")
        ' Find the first line that starts with "{" (JSON start)
        Dim jsonStart As Long
        jsonStart = InStr(jsonOutput, "{")
        If jsonStart > 1 Then
            ' Remove everything before the first "{"
            jsonOutput = Mid$(jsonOutput, jsonStart)
            Debug.Print "Stripped log lines, JSON starts at position: " & jsonStart
            Debug.Print "Cleaned output length: " & Len(jsonOutput) & " characters"
            Debug.Print "First 200 chars after cleaning: " & Left$(jsonOutput, 200)
        ElseIf jsonStart = 0 Then
            ' No JSON found - might be error message
            Debug.Print "WARNING: No JSON start found in output!"
        End If
        
        ' Check if output contains errors
        If Left$(Trim$(jsonOutput), 5) = "ERROR" Or InStr(jsonOutput, """error""") > 0 Then
            Debug.Print "WARNING: Output contains error indicator"
            ExecutePythonQuery = jsonOutput
        Else
            Debug.Print "Output appears valid (JSON)"
            ExecutePythonQuery = jsonOutput
        End If
    Else
        ' Try to get error info - check if Python path is correct
        Debug.Print "ERROR: Output file not created!"
        Dim errorMsg As String
        errorMsg = "ERROR: Query execution failed - no output file created" & vbCrLf
        errorMsg = errorMsg & "Python path: " & pythonPath & vbCrLf
        errorMsg = errorMsg & "Script path: " & scriptPath & vbCrLf
        errorMsg = errorMsg & "Output file: " & outputFile & vbCrLf
        errorMsg = errorMsg & "Parent dir: " & parentDir & vbCrLf
        errorMsg = errorMsg & "Command: " & fullCommand
        Debug.Print errorMsg
        ExecutePythonQuery = errorMsg
    End If
    
    Debug.Print "=== ExecutePythonQuery END ==="
    Exit Function
    
ErrorHandler:
    Debug.Print "ERROR in ExecutePythonQuery: " & Err.Description & " (Error " & Err.Number & ")"
    Debug.Print "Error occurred at: " & Erl
    ExecutePythonQuery = "ERROR: " & Err.Description & " (Error " & Err.Number & ")"
End Function

' Parse simple JSON structure (limited parser for our specific JSON format)
' Note: For production, consider using a proper JSON parser library
Public Function ParseSectorDataJSON(ByVal jsonString As String) As Object
    On Error GoTo ErrorHandler
    
    ' Remove whitespace
    jsonString = Trim$(jsonString)
    
    ' Check for error in JSON
    If InStr(jsonString, """error""") > 0 Then
        Set ParseSectorDataJSON = Nothing
        Exit Function
    End If
    
    ' For now, use a simple approach: Create dictionary and parse manually
    ' This is a simplified parser - for complex cases, use proper JSON library
    Dim dict As Object
    Set dict = CreateObject("Scripting.Dictionary")
    
    ' Extract sector
    Dim sectorStart As Long, sectorEnd As Long
    sectorStart = InStr(jsonString, """sector"":""") + 10
    If sectorStart > 10 Then
        sectorEnd = InStr(sectorStart, jsonString, """")
        If sectorEnd > sectorStart Then
            dict("sector") = Mid$(jsonString, sectorStart, sectorEnd - sectorStart)
        End If
    End If
    
    ' Extract quarters array
    Dim quartersStart As Long, quartersEnd As Long
    quartersStart = InStr(jsonString, """quarters"":[")
    If quartersStart > 0 Then
        quartersStart = quartersStart + 11
        quartersEnd = InStr(quartersStart, jsonString, "]")
        If quartersEnd > quartersStart Then
            Dim quartersStr As String
            quartersStr = Mid$(jsonString, quartersStart, quartersEnd - quartersStart)
            ' Parse quarters (simplified - assumes format ["Sep-22","Dec-22",...])
            quartersStr = Replace$(quartersStr, "[", "")
            quartersStr = Replace$(quartersStr, "]", "")
            quartersStr = Replace$(quartersStr, """", "")
            quartersStr = Replace$(quartersStr, " ", "")
            dict("quarters") = Split(quartersStr, ",")
        End If
    End If
    
    ' For companies array, we'll return the full JSON string and parse in calling function
    ' This is a limitation of simple parsing - full JSON parser would be better
    dict("json_string") = jsonString
    dict("companies_count") = "multiple" ' Will be parsed by calling function
    
    Set ParseSectorDataJSON = dict
    
    Exit Function
    
ErrorHandler:
    Set ParseSectorDataJSON = Nothing
End Function

' Get sector data from database (calls Python and parses response)
Public Function GetSectorDataFromDB(ByVal sectorName As String) As String
    Debug.Print "=== GetSectorDataFromDB START ==="
    Debug.Print "Sector: " & sectorName
    
    ' Execute Python query - database path should be automatically found
    ' The Python script uses config.py which defaults to screener_data.db
    Dim jsonResult As String
    jsonResult = ExecutePythonQuery("--sector " & sectorName)
    
    Debug.Print "Result length: " & Len(jsonResult) & " characters"
    If Len(jsonResult) > 0 Then
        Debug.Print "First 300 chars: " & Left$(jsonResult, 300)
    End If
    
    If Left$(Trim$(jsonResult), 5) = "ERROR" Then
        Debug.Print "ERROR in query result!"
        Debug.Print "Full error: " & jsonResult
    Else
        Debug.Print "Query successful - checking for companies..."
        ' Check if companies are in the result
        If InStr(jsonResult, """companies""") > 0 Then
            Debug.Print "JSON contains 'companies' key"
            ' Try different patterns
            If InStr(jsonResult, """companies"":[") > 0 Or InStr(jsonResult, """companies"": [") > 0 Then
                Debug.Print "Companies array found in JSON (with opening bracket)"
                ' Count how many companies
                Dim tickerCount As Long
                tickerCount = 0
                Dim tickerPos As Long
                tickerPos = 1
                Do While tickerPos > 0
                    tickerPos = InStr(tickerPos, jsonResult, """ticker"":""")
                    If tickerPos > 0 Then
                        tickerCount = tickerCount + 1
                        tickerPos = tickerPos + 10
                    End If
                Loop
                Debug.Print "Found " & tickerCount & " ticker entries in JSON"
            Else
                Debug.Print "WARNING: 'companies' key found but array pattern not found"
                Debug.Print "Searched for: ""companies"":["" and ""companies"": ["""
            End If
        Else
            Debug.Print "WARNING: 'companies' key NOT found in JSON!"
        End If
    End If
    
    Debug.Print "=== GetSectorDataFromDB END ==="
    ' Return JSON string for parsing by specialized parser
    GetSectorDataFromDB = jsonResult
End Function

' Get distinct quarters for a sector
Public Function GetSectorQuartersFromDB(ByVal sectorName As String) As Variant
    Debug.Print "=== GetSectorQuartersFromDB START ==="
    Debug.Print "Sector: " & sectorName
    
    Dim jsonResult As String
    jsonResult = ExecutePythonQuery("--quarters " & sectorName)
    
    Debug.Print "JSON result length: " & Len(jsonResult)
    
    ' Strip log lines if present (should already be done in ExecutePythonQuery, but double-check)
    Dim jsonStartCheck As Long
    jsonStartCheck = InStr(jsonResult, "{")
    If jsonStartCheck > 1 Then
        jsonResult = Mid$(jsonResult, jsonStartCheck)
        Debug.Print "Additional log stripping: JSON now starts at position 1"
    ElseIf jsonStartCheck = 0 Then
        Debug.Print "ERROR: No JSON start found in quarters query result!"
        GetSectorQuartersFromDB = Array()
        Exit Function
    End If
    
    ' Parse quarters from JSON (simplified parsing)
    ' Find "quarters" keyword first, then locate the array bracket
    Dim quarters() As String
    Dim quartersStart As Long, quartersEnd As Long
    
    Dim quartersKeywordPos As Long
    quartersKeywordPos = InStr(jsonResult, """quarters""", vbTextCompare)
    
    If quartersKeywordPos > 0 Then
        ' Found "quarters", now find the colon and array bracket
        Dim colonPos As Long
        colonPos = InStr(quartersKeywordPos + 9, jsonResult, ":")
        
        If colonPos > quartersKeywordPos + 9 And colonPos < quartersKeywordPos + 15 Then
            ' Found colon, now find the opening bracket [ (skip whitespace)
            Dim bracketPos As Long
            bracketPos = colonPos + 1
            
            ' Skip whitespace after colon (space, tab, newline, etc.)
            Do While bracketPos <= Len(jsonResult) And (Mid$(jsonResult, bracketPos, 1) = " " Or Mid$(jsonResult, bracketPos, 1) = vbTab Or Mid$(jsonResult, bracketPos, 1) = vbCr Or Mid$(jsonResult, bracketPos, 1) = vbLf)
                bracketPos = bracketPos + 1
            Loop
            
            If bracketPos <= Len(jsonResult) And Mid$(jsonResult, bracketPos, 1) = "[" Then
                quartersStart = bracketPos + 1 ' Start after opening bracket
                quartersEnd = InStr(quartersStart, jsonResult, "]")
                Debug.Print "Quarters array found, start: " & quartersStart & ", end: " & quartersEnd
            Else
                Debug.Print "WARNING: Found quarters but no opening bracket at position " & bracketPos
                quartersStart = 0
            End If
        Else
            Debug.Print "WARNING: Found quarters but no colon nearby"
            quartersStart = 0
        End If
    Else
        Debug.Print "WARNING: 'quarters' keyword not found in JSON"
        quartersStart = 0
    End If
    
    Debug.Print "Quarters array start position: " & quartersStart
    
    If quartersStart > 0 Then
        quartersEnd = InStr(quartersStart, jsonResult, "]")
        Debug.Print "Quarters array end position: " & quartersEnd
        
        If quartersEnd > quartersStart Then
            Dim quartersStr As String
            quartersStr = Mid$(jsonResult, quartersStart, quartersEnd - quartersStart)
            Debug.Print "Quarters string (raw): " & quartersStr
            
            quartersStr = Replace$(quartersStr, "[", "")
            quartersStr = Replace$(quartersStr, "]", "")
            quartersStr = Replace$(quartersStr, """", "")
            Debug.Print "Quarters string (before space removal): " & quartersStr
            
            ' Split by comma first, then normalize each quarter
            ' Database returns "Dec 2022" format, need to convert to "Dec-22"
            Dim quarterParts() As String
            quarterParts = Split(quartersStr, ",")
            
            Dim normalizedQuarters() As String
            ReDim normalizedQuarters(0 To UBound(quarterParts))
            
            Dim i As Long
            For i = 0 To UBound(quarterParts)
                Dim rawQuarter As String, normalizedQuarter As String
                rawQuarter = Trim$(quarterParts(i))
                Debug.Print "Raw quarter " & i & ": " & rawQuarter
                
                ' Normalize using the same function as PopulateSectorFromFacts
                ' Use Application.Run to call the public function from PopulateSectorFromFacts module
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
                Debug.Print "Normalized quarter " & i & ": " & normalizedQuarter
            Next i
            
            GetSectorQuartersFromDB = normalizedQuarters
            Debug.Print "=== GetSectorQuartersFromDB END (Success) ==="
            Exit Function
        Else
            Debug.Print "ERROR: Could not find closing bracket"
        End If
    Else
        Debug.Print "ERROR: Could not find quarters array in JSON"
    End If
    
    ' Return empty array if parsing failed
    Debug.Print "=== GetSectorQuartersFromDB END (Empty) ==="
    GetSectorQuartersFromDB = Array()
End Function
