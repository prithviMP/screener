Attribute VB_Name = "PopulateSectorFromFacts"
Option Explicit

Private Const FACTS_SHEET As String = "Facts_Queries"
Private Const QUARTER_HEADER_ROW As Long = 2 ' Quarter headers are in Row 2
Private Const QUARTER_START_COL As Long = 2  ' Quarter columns start from Column B (2)
Private Const COMPANY_START_ROW As Long = 3 ' Company name starts at Row 3

Public Function NormalizeQuarterLabel(ByVal s As String) As String
    On Error Resume Next
    Dim t As String, parts() As String, i As Long, mon As String, yr As Long
    Dim monthNum As Long, dayNum As Long, yearNum As Long
    
    ' Clean up the string
    t = Trim(Replace(Replace(Replace(s, "–", "-"), "/", "-"), "--", "-"))
    t = Replace(t, ChrW(&HA0), " ")
    
    ' Try to parse as date format (handle both DD-MM-YYYY and MM-DD-YYYY)
    parts = Split(t, "-")
    If UBound(parts) >= 2 Then
        ' Could be MM-DD-YYYY or DD-MM-YYYY
        If IsNumeric(parts(0)) And IsNumeric(parts(1)) And IsNumeric(parts(2)) Then
            Dim part1 As Long, part2 As Long, part3 As Long
            part1 = CLng(parts(0))
            part2 = CLng(parts(1))
            part3 = CLng(parts(2))
            
            ' Determine format: if part1 > 12, it's definitely DD-MM-YYYY
            ' If part1 <= 12 and part2 <= 12, we need to guess - prefer DD-MM-YYYY for Indian date format
            If part1 > 12 Then
                ' Definitely DD-MM-YYYY: part1=day, part2=month, part3=year
                monthNum = part2
                yearNum = part3
            ElseIf part2 > 12 Then
                ' Definitely MM-DD-YYYY: part1=month, part2=day, part3=year
                monthNum = part1
                yearNum = part3
            Else
                ' Ambiguous: both <= 12. Check context - if it looks like Indian date (01-03-2022), assume DD-MM-YYYY
                ' Otherwise assume MM-DD-YYYY
                If part1 <= 31 And part2 <= 12 Then
                    ' Likely DD-MM-YYYY (Indian format: day-month-year)
                    monthNum = part2
                    yearNum = part3
                Else
                    ' Likely MM-DD-YYYY (US format)
                    monthNum = part1
                    yearNum = part3
                End If
            End If
            
            ' Convert to normalized format
            Dim monthMap As Object: Set monthMap = CreateObject("Scripting.Dictionary")
            monthMap(1) = "Jan": monthMap(2) = "Feb": monthMap(3) = "Mar": monthMap(4) = "Apr"
            monthMap(5) = "May": monthMap(6) = "Jun": monthMap(7) = "Jul": monthMap(8) = "Aug"
            monthMap(9) = "Sep": monthMap(10) = "Oct": monthMap(11) = "Nov": monthMap(12) = "Dec"
            
            If monthNum >= 1 And monthNum <= 12 Then
                mon = monthMap(monthNum)
                If yearNum > 100 Then yr = yearNum Mod 100 Else yr = yearNum
                If Len(mon) > 0 And yr > 0 Then
                    NormalizeQuarterLabel = mon & "-" & Format$(yr, "00")
                    Exit Function
                End If
            End If
        End If
    End If
    
    ' If not a date format, try original parsing logic (for "Sep-22" format)
    parts = Split(Replace(t, "-", " "))
    Dim map As Object: Set map = CreateObject("Scripting.Dictionary")
    map.CompareMode = 1
    map("JAN") = "Jan": map("FEB") = "Feb": map("MAR") = "Mar": map("APR") = "Apr": map("MAY") = "May": map("JUN") = "Jun"
    map("JUL") = "Jul": map("AUG") = "Aug": map("SEP") = "Sep": map("SEPT") = "Sep": map("OCT") = "Oct": map("NOV") = "Nov": map("DEC") = "Dec"
    mon = ""
    yr = 0
    For i = LBound(parts) To UBound(parts)
        If map.Exists(UCase$(parts(i))) Then mon = map(UCase$(parts(i)))
        If IsNumeric(parts(i)) Then
            yr = CLng(parts(i))
            If yr > 100 Then yr = yr Mod 100
        End If
    Next
    If Len(mon) > 0 And yr > 0 Then
        NormalizeQuarterLabel = mon & "-" & Format$(yr, "00")
    Else
        NormalizeQuarterLabel = Trim$(s)
    End If
End Function

Public Sub PopulateSectorForTicker(ByVal ticker As String)
    Dim wsFacts As Worksheet, wsSec As Worksheet, sector As String
    Dim quarters As Variant, metrics As Variant, startRow As Long
    Dim r As Long, q As Variant, colIdx As Long, val As Variant
    Dim quarterCount As Long, missingCount As Long, lastCol As Long

    Set wsFacts = ThisWorkbook.Sheets(FACTS_SHEET)
    sector = GetSectorFromFacts(wsFacts, ticker)
    If Len(sector) = 0 Then
        MsgBox "Ticker '" & ticker & "' not found in Facts_Queries sheet.", vbExclamation
        Exit Sub
    End If

    Set wsSec = EnsureSectorSheet(sector)
    quarters = GetDistinctQuarters(wsFacts, ticker)
    If Not HasAnyQuarter(quarters) Then
        MsgBox "No quarter data found for ticker '" & ticker & "' in Facts_Queries.", vbExclamation
        Exit Sub
    End If

    ' Ensure all required quarter headers exist (create missing ones even if sheet exists)
    Dim hasExistingHeaders As Boolean
    hasExistingHeaders = (FindLastUsedColumn(wsSec) >= 3)
    
    ' Always ensure all quarters have headers (create missing ones)
    EnsureQuarterHeaders wsSec, quarters
    
    startRow = EnsureCompanyBlock(wsSec, ticker, GetCompanyName(wsFacts, ticker))

    metrics = Array( _
        "Sales", "Sales Growth(YoY) %", "Sales Growth(QoQ) %", _
        "Expenses", "Operating Profit", "OPM %", "Other Income", "Interest", _
        "Depreciation", "Profit before tax", "Tax %", "Net Profit", _
        "EPS in Rs", "EPS Growth(YoY) %", "EPS Growth(QoQ) %" _
    )

    quarterCount = 0
    missingCount = 0
    lastCol = FindLastUsedColumn(wsSec)
    
    ' Debug: Print quarters from Facts_Queries and headers from sheet for first run
    If quarterCount = 0 Then
        Debug.Print "=== DEBUG: Quarter Matching ==="
        Debug.Print "Quarters from Facts_Queries for ticker " & ticker & ":"
        Dim debugQ As Variant
        For Each debugQ In quarters
            Debug.Print "  '" & CStr(debugQ) & "' -> normalized: '" & NormalizeQuarterLabel(CStr(debugQ)) & "'"
        Next debugQ
        Debug.Print "Existing headers in sheet row " & QUARTER_HEADER_ROW & " (first 15 columns):"
        Dim debugCol As Long, debugHeader As String, debugCellVal As Variant
        For debugCol = QUARTER_START_COL To Application.WorksheetFunction.Min(QUARTER_START_COL + 14, lastCol)
            debugCellVal = wsSec.Cells(QUARTER_HEADER_ROW, debugCol).Value
            If IsNumeric(debugCellVal) And debugCellVal > 1000 Then
                On Error Resume Next
                debugHeader = Format$(debugCellVal, "mm-dd-yyyy")
                If Err.Number <> 0 Then debugHeader = CStr(debugCellVal)
                On Error GoTo 0
            Else
                debugHeader = CStr(debugCellVal)
            End If
            Debug.Print "  Col " & debugCol & " (Row " & QUARTER_HEADER_ROW & "): '" & debugHeader & "' -> normalized: '" & NormalizeQuarterLabel(debugHeader) & "'"
        Next debugCol
        Debug.Print "=== END DEBUG ==="
    End If
    
    ' Populate data for each metric and quarter
    For r = 0 To UBound(metrics)
        For Each q In quarters
            quarterCount = quarterCount + 1
            colIdx = GetQuarterColumn(wsSec, CStr(q))
            If colIdx > 0 Then
                val = LookupFactsValue(wsFacts, ticker, CStr(q), CStr(metrics(r)))
                wsSec.Cells(startRow + r, colIdx).Value = val
            Else
                missingCount = missingCount + 1
            End If
        Next q
    Next r

    ' Apply borders (extend to last column dynamically)
    If lastCol >= QUARTER_START_COL Then
        wsSec.Range(wsSec.Cells(startRow, 1), wsSec.Cells(startRow + 14, lastCol)).Borders.Weight = 1
    Else
        wsSec.Range(wsSec.Cells(startRow, 1), wsSec.Cells(startRow + 14, QUARTER_START_COL + 24)).Borders.Weight = 1
    End If
    
    ' Compute derived rows (YoY, QoQ, OPM%) from raw values in case Facts_Queries lacks them
    ComputeDerivedRows wsSec, startRow
    
    ' Show summary message
    If missingCount > 0 Then
        MsgBox "Population completed with warnings:" & vbCrLf & _
               "Total quarters: " & (quarterCount / (UBound(metrics) + 1)) & vbCrLf & _
               "Missing columns: " & missingCount & vbCrLf & _
               "Check Debug output for details.", vbExclamation, "Populate Sector"
    End If
End Sub

Private Function GetSectorFromFacts(wsFacts As Worksheet, ByVal ticker As String) As String
    Dim lastRow As Long, i As Long
    lastRow = wsFacts.Cells(wsFacts.Rows.Count, 1).End(xlUp).Row
    For i = 2 To lastRow
        If UCase$(wsFacts.Cells(i, 1).Value) = UCase$(ticker) Then
            GetSectorFromFacts = CStr(wsFacts.Cells(i, 3).Value)
            Exit Function
        End If
    Next
End Function

Private Function GetCompanyName(wsFacts As Worksheet, ByVal ticker As String) As String
    Dim lastRow As Long, i As Long
    lastRow = wsFacts.Cells(wsFacts.Rows.Count, 1).End(xlUp).Row
    For i = 2 To lastRow
        If UCase$(wsFacts.Cells(i, 1).Value) = UCase$(ticker) Then
            GetCompanyName = CStr(wsFacts.Cells(i, 2).Value)
            Exit Function
        End If
    Next i
End Function

Private Function GetDistinctQuarters(wsFacts As Worksheet, ByVal ticker As String) As Variant
    Dim dict As Object: Set dict = CreateObject("Scripting.Dictionary")
    Dim lastRow As Long, i As Long, q As String
    Dim quarterValue As String, quarterPart As String
    lastRow = wsFacts.Cells(wsFacts.Rows.Count, 1).End(xlUp).Row
    For i = 2 To lastRow
        If UCase$(wsFacts.Cells(i, 1).Value) = UCase$(ticker) Then
            quarterValue = CStr(wsFacts.Cells(i, 4).Value) ' Column 4 = Quarter (may contain "Sep-22 Sales" format)
            
            ' Debug: Log raw value from Facts_Queries
            Debug.Print "DEBUG GetDistinctQuarters: Row " & i & ", Column 4 raw value: '" & quarterValue & "'"
            
            ' Extract just the quarter part (e.g., "Sep-22" from "Sep-22 Sales")
            ' Format in Facts_Queries is typically "Mon-YY Metric" or just "Mon-YY"
            quarterPart = ExtractQuarterFromValue(quarterValue)
            
            Debug.Print "DEBUG GetDistinctQuarters: Extracted quarter part: '" & quarterPart & "'"
            
            If Len(quarterPart) > 0 Then
                ' Use the extracted quarter as-is (matching Facts_Queries format)
                dict(quarterPart) = 1
            End If
        End If
    Next
    GetDistinctQuarters = dict.Keys ' returns a Variant array of distinct quarters
End Function

Private Function ExtractQuarterFromValue(ByVal quarterValue As String) As String
    ' Extracts quarter label from formats like:
    ' - "Sep-22 Sales" -> "Sep-22"
    ' - "Dec-22 Sales Growth(YoY) %" -> "Dec-22"
    ' - "Sep-22" -> "Sep-22" (already just quarter)
    ' - "01-Mar Sales" -> "Mar-22" (if year can be inferred)
    ' - Date formats like "09-01-2022" -> "Sep-22" (normalized)
    
    On Error Resume Next
    Dim t As String, parts() As String
    Dim quarterLabel As String
    
    t = Trim$(quarterValue)
    If Len(t) = 0 Then
        ExtractQuarterFromValue = ""
        Exit Function
    End If
    
    ' Split by space to separate quarter from metric name
    parts = Split(t, " ")
    If UBound(parts) >= 0 Then
        ' First part should be the quarter (e.g., "Sep-22", "01-Mar", or "09-01-2022")
        quarterLabel = Trim$(parts(0))
        
        ' Check if it's a numeric date format (MM-DD-YYYY or DD-MM-YYYY) - length >= 8
        ' Examples: "09-01-2022", "01-03-2022"
        If InStr(quarterLabel, "-") > 0 And Len(quarterLabel) >= 8 Then
            Dim dateParts() As String
            dateParts = Split(quarterLabel, "-")
            If UBound(dateParts) >= 2 Then
                ' Check if it's a numeric date format (all parts are numbers)
                If IsNumeric(dateParts(0)) And IsNumeric(dateParts(1)) And IsNumeric(dateParts(2)) Then
                    ' It's a numeric date, normalize it (handles DD-MM-YYYY correctly now)
                    quarterLabel = NormalizeQuarterLabel(quarterLabel)
                End If
            End If
        ' Check if it's a "DD-Mon" format (e.g., "01-Mar", "01-Sep")
        ElseIf InStr(quarterLabel, "-") > 0 And Len(quarterLabel) <= 7 Then
            Dim dayMonthParts() As String
            dayMonthParts = Split(quarterLabel, "-")
            If UBound(dayMonthParts) >= 1 Then
                If IsNumeric(dayMonthParts(0)) And Not IsNumeric(dayMonthParts(1)) Then
                    ' It's "DD-Mon" format - need to infer year or extract just month
                    ' For now, just return the month part - the year should be in the quarter label
                    ' But we need to check if there's a year in the original value
                    Dim hasYear As Boolean
                    hasYear = False
                    Dim yearPart As String
                    If UBound(parts) >= 1 Then
                        ' Check second part for year
                        Dim secondPart As String
                        secondPart = Trim$(parts(1))
                        If IsNumeric(secondPart) And (Len(secondPart) = 2 Or Len(secondPart) = 4) Then
                            yearPart = secondPart
                            hasYear = True
                        End If
                    End If
                    If hasYear Then
                        quarterLabel = dayMonthParts(1) & "-" & yearPart
                    Else
                        quarterLabel = dayMonthParts(1) ' Just return month, year might be elsewhere
                    End If
                End If
            End If
        ' If it's already in "Mon-YY" format (e.g., "Sep-22"), return as-is
        ' DO NOT normalize it further, as it's already in the correct format
        End If
        
        ExtractQuarterFromValue = quarterLabel
    Else
        ExtractQuarterFromValue = t
    End If
End Function

Private Function HasAnyQuarter(qArr As Variant) As Boolean
    On Error Resume Next
    If IsEmpty(qArr) Then Exit Function
    If Not IsArray(qArr) Then Exit Function
    Dim lb As Long, ub As Long
    lb = LBound(qArr)
    ub = UBound(qArr)
    If Err.Number <> 0 Then Exit Function
    HasAnyQuarter = (ub - lb >= 0)
End Function

Private Function SortQuartersChronologically(quarters As Variant) As Variant
    ' Sort quarters chronologically (oldest to newest)
    On Error Resume Next
    Dim i As Long, j As Long, lb As Long, ub As Long, temp As String
    Dim mon1 As String, yr1 As Long, mon2 As String, yr2 As Long
    Dim monthMap As Object: Set monthMap = CreateObject("Scripting.Dictionary")
    
    ' Month to number mapping for sorting
    monthMap("Jan") = 1: monthMap("Feb") = 2: monthMap("Mar") = 3
    monthMap("Apr") = 4: monthMap("May") = 5: monthMap("Jun") = 6
    monthMap("Jul") = 7: monthMap("Aug") = 8: monthMap("Sep") = 9
    monthMap("Oct") = 10: monthMap("Nov") = 11: monthMap("Dec") = 12
    
    ' Convert Variant array to a sortable array
    If Not IsArray(quarters) Then
        SortQuartersChronologically = quarters
        Exit Function
    End If
    
    lb = LBound(quarters)
    ub = UBound(quarters)
    
    If Err.Number <> 0 Or ub < lb Then
        SortQuartersChronologically = quarters
        Exit Function
    End If
    
    ' Simple bubble sort by date (oldest first)
    For i = lb To ub - 1
        For j = i + 1 To ub
            mon1 = "": yr1 = 0: mon2 = "": yr2 = 0
            ParseQuarterDate CStr(quarters(i)), mon1, yr1
            ParseQuarterDate CStr(quarters(j)), mon2, yr2
            
            ' Compare: year first, then month
            Dim shouldSwap As Boolean
            shouldSwap = False
            
            If yr1 > yr2 Then
                shouldSwap = True
            ElseIf yr1 = yr2 And Len(mon1) > 0 And Len(mon2) > 0 Then
                If monthMap.Exists(mon1) And monthMap.Exists(mon2) Then
                    If monthMap(mon1) > monthMap(mon2) Then
                        shouldSwap = True
                    End If
                End If
            End If
            
            If shouldSwap Then
                temp = quarters(i)
                quarters(i) = quarters(j)
                quarters(j) = temp
            End If
        Next j
    Next i
    
    SortQuartersChronologically = quarters
End Function

Private Sub ParseQuarterDate(ByVal qLabel As String, ByRef monthOut As String, ByRef yearOut As Long)
    ' Parse "Mon-YY" format to extract month and year
    Dim parts() As String, i As Long, map As Object
    Set map = CreateObject("Scripting.Dictionary")
    map.CompareMode = 1
    map("JAN") = "Jan": map("FEB") = "Feb": map("MAR") = "Mar": map("APR") = "Apr"
    map("MAY") = "May": map("JUN") = "Jun": map("JUL") = "Jul": map("AUG") = "Aug"
    map("SEP") = "Sep": map("SEPT") = "Sep": map("OCT") = "Oct": map("NOV") = "Nov": map("DEC") = "Dec"
    
    parts = Split(Replace(qLabel, "-", " "), " ")
    For i = LBound(parts) To UBound(parts)
        If map.Exists(UCase$(Trim$(parts(i)))) Then
            monthOut = map(UCase$(Trim$(parts(i))))
        End If
        If IsNumeric(parts(i)) Then
            yearOut = CLng(parts(i))
            If yearOut > 100 Then yearOut = yearOut Mod 100
        End If
    Next
End Sub

Private Function FindLastUsedColumn(ws As Worksheet) As Long
    ' Find the rightmost column with data in QUARTER_HEADER_ROW (starting from QUARTER_START_COL)
    Dim c As Long
    Dim cellVal As Variant
    FindLastUsedColumn = QUARTER_START_COL - 1 ' Default to column before quarter columns start
    For c = QUARTER_START_COL To 200 ' Search up to column GR, starting from B
        cellVal = ws.Cells(QUARTER_HEADER_ROW, c).Value
        ' Check if cell has a value (can be string, number, or date)
        If Not IsEmpty(cellVal) And Not IsNull(cellVal) Then
            If Len(CStr(cellVal)) > 0 Then
                FindLastUsedColumn = c
            End If
        End If
    Next
End Function

Private Sub EnsureQuarterHeaders(ws As Worksheet, quarters As Variant)
    ' Ensures all quarter headers exist - creates missing ones even if sheet exists
    ' Uses the exact format from Facts_Queries (e.g., "Sep-22")
    ' Headers are placed in QUARTER_HEADER_ROW (Row 2), starting from QUARTER_START_COL (Column B)
    Dim c As Long, sortedQuarters As Variant, nextCol As Long
    Dim createdCount As Long, lastCol As Long
    Dim existing As Object: Set existing = CreateObject("Scripting.Dictionary")
    
    ' Find all existing quarter headers and their normalized forms (check Row 2)
    lastCol = FindLastUsedColumn(ws)
    Dim existingHeader As Variant, cellVal As Variant, headerStr As String
    For c = QUARTER_START_COL To lastCol
        cellVal = ws.Cells(QUARTER_HEADER_ROW, c).Value
        If Not IsEmpty(cellVal) And Not IsNull(cellVal) Then
            If IsNumeric(cellVal) And cellVal > 1000 Then
                On Error Resume Next
                headerStr = Format$(cellVal, "mm-dd-yyyy")
                If Err.Number <> 0 Then headerStr = CStr(cellVal)
                On Error GoTo 0
            Else
                headerStr = CStr(cellVal)
            End If
            existing(NormalizeQuarterLabel(headerStr)) = c
        End If
    Next
    
    ' Sort quarters chronologically before creating headers
    sortedQuarters = SortQuartersChronologically(quarters)
    
    ' Find next empty column for new headers
    nextCol = lastCol + 1
    If nextCol < QUARTER_START_COL Then nextCol = QUARTER_START_COL
    
    ' Create headers for missing quarters - use the exact format from Facts_Queries
    Dim q As Variant, qStr As String, normKey As String, headerToCreate As String
    If IsArray(sortedQuarters) Then
        For Each q In sortedQuarters
            qStr = CStr(q) ' This is the quarter from Facts_Queries (e.g., "Sep-22")
            normKey = NormalizeQuarterLabel(qStr)
            
            If Not existing.Exists(normKey) Then
                ' Find next empty column (check Row 2)
                Do While nextCol <= 200 And Not IsEmpty(ws.Cells(QUARTER_HEADER_ROW, nextCol).Value) And Not IsNull(ws.Cells(QUARTER_HEADER_ROW, nextCol).Value)
                    nextCol = nextCol + 1
                Loop
                
                If nextCol <= 200 Then
                    ' Use the quarter format as-is from Facts_Queries (e.g., "Sep-22")
                    headerToCreate = qStr
                    ws.Cells(QUARTER_HEADER_ROW, nextCol).Value = headerToCreate
                    ws.Cells(QUARTER_HEADER_ROW, nextCol).Font.Bold = True
                    ws.Cells(QUARTER_HEADER_ROW, nextCol).Interior.Color = RGB(200, 220, 255)
                    existing(normKey) = nextCol
                    createdCount = createdCount + 1
                    nextCol = nextCol + 1
                End If
            End If
        Next
    Else
        ' Handle single quarter (not an array)
        qStr = CStr(sortedQuarters)
        normKey = NormalizeQuarterLabel(qStr)
        If Not existing.Exists(normKey) Then
            Do While nextCol <= 200 And Not IsEmpty(ws.Cells(QUARTER_HEADER_ROW, nextCol).Value) And Not IsNull(ws.Cells(QUARTER_HEADER_ROW, nextCol).Value)
                nextCol = nextCol + 1
            Loop
            If nextCol <= 200 Then
                ws.Cells(QUARTER_HEADER_ROW, nextCol).Value = qStr
                ws.Cells(QUARTER_HEADER_ROW, nextCol).Font.Bold = True
                ws.Cells(QUARTER_HEADER_ROW, nextCol).Interior.Color = RGB(200, 220, 255)
                createdCount = createdCount + 1
            End If
        End If
    End If
    
    If createdCount > 0 Then
        Debug.Print "Created " & createdCount & " missing quarter header(s) in row " & QUARTER_HEADER_ROW
    End If
End Sub

Public Function GetQuarterColumn(ws As Worksheet, ByVal quarterLabel As String) As Long
    ' Only finds existing columns - does NOT create headers
    ' Header creation should be done by EnsureQuarterHeaders beforehand
    ' Headers are in QUARTER_HEADER_ROW (Row 2), starting from QUARTER_START_COL (Column B)
    Dim c As Long, norm As String, lastCol As Long
    Dim cellVal As Variant, cellStr As String
    Dim headerNorm As String
    norm = NormalizeQuarterLabel(quarterLabel)
    lastCol = FindLastUsedColumn(ws)
    
    ' Search from QUARTER_START_COL (Column B = 2) to the last used column
    For c = QUARTER_START_COL To lastCol
        cellVal = ws.Cells(QUARTER_HEADER_ROW, c).Value
        
        ' Skip empty cells
        If IsEmpty(cellVal) Or IsNull(cellVal) Then GoTo NextCol
        
        ' Handle Excel date serial numbers - try multiple date formats
        If IsNumeric(cellVal) And cellVal > 1000 Then
            ' Try different date formats
            On Error Resume Next
            ' Try mm-dd-yyyy first (most common)
            cellStr = Format$(cellVal, "mm-dd-yyyy")
            If Err.Number <> 0 Then
                Err.Clear
                ' Try dd-mm-yyyy
                cellStr = Format$(cellVal, "dd-mm-yyyy")
                If Err.Number <> 0 Then
                    Err.Clear
                    ' Try mm/dd/yyyy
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
        
        ' Normalize the header and compare
        headerNorm = NormalizeQuarterLabel(cellStr)
        If headerNorm = norm Then
            GetQuarterColumn = c
            Exit Function
        End If
        
        ' Also try direct comparison without normalization if normalized didn't match
        If cellStr = quarterLabel Then
            GetQuarterColumn = c
            Exit Function
        End If
        
NextCol:
    Next
    
    ' If not found, try extended search
    For c = lastCol + 1 To 200
        cellVal = ws.Cells(QUARTER_HEADER_ROW, c).Value
        If IsEmpty(cellVal) Or IsNull(cellVal) Then GoTo NextCol2
        
        If IsNumeric(cellVal) And cellVal > 1000 Then
            On Error Resume Next
            cellStr = Format$(cellVal, "mm-dd-yyyy")
            If Err.Number <> 0 Then
                Err.Clear
                cellStr = Format$(cellVal, "dd-mm-yyyy")
                If Err.Number <> 0 Then
                    cellStr = CStr(cellVal)
                End If
            End If
            On Error GoTo 0
        Else
            cellStr = CStr(cellVal)
        End If
        
        headerNorm = NormalizeQuarterLabel(cellStr)
        If headerNorm = norm Then
            GetQuarterColumn = c
            Exit Function
        End If
        
NextCol2:
    Next
    
    ' Return 0 if not found
    GetQuarterColumn = 0
End Function

Private Function EnsureSectorSheet(ByVal sectorName As String) As Worksheet
    On Error Resume Next
    Set EnsureSectorSheet = ThisWorkbook.Sheets(sectorName)
    On Error GoTo 0
    If EnsureSectorSheet Is Nothing Then
        Set EnsureSectorSheet = ThisWorkbook.Sheets.Add(After:=ThisWorkbook.Sheets(ThisWorkbook.Sheets.Count))
        EnsureSectorSheet.Name = sectorName
        With EnsureSectorSheet
            .Range("A1").Value = "Company"
            .Range("A1").Font.Bold = True
            .Range("A1").Interior.Color = RGB(200, 220, 255)
            ' Row 2 will be used for quarter headers (starting from B2)
            .Columns("A:A").ColumnWidth = 25
            .Columns("B:B").ColumnWidth = 12
            .Columns("C:Z").ColumnWidth = 12
        End With
    End If
End Function

Private Function EnsureCompanyBlock(ws As Worksheet, ByVal ticker As String, ByVal companyName As String) As Long
    Dim r As Long
    ' Find existing company block by checking column A (where company name should be)
    ' Company starts at COMPANY_START_ROW (Row 3)
    For r = COMPANY_START_ROW To 1000
        Dim cellVal As String
        cellVal = CStr(ws.Cells(r, 1).Value)
        ' Check if this row has the company name or if ticker matches
        If UCase$(cellVal) = UCase$(ticker) Or UCase$(cellVal) = UCase$(companyName) Or InStr(UCase$(cellVal), UCase$(ticker)) > 0 Then
            EnsureCompanyBlock = r
            Exit Function
        End If
    Next
    ' Find next available row (check if column A is empty, starting from COMPANY_START_ROW)
    r = COMPANY_START_ROW
    Do While Len(ws.Cells(r, 1).Value) > 0 And r < 1000
        r = r + 1
    Loop
    Dim metrics As Variant, i As Long
    metrics = Array( _
        "Sales", "Sales Growth(YoY) %", "Sales Growth(QoQ) %", _
        "Expenses", "Operating Profit", "OPM %", "Other Income", "Interest", _
        "Depreciation", "Profit before tax", "Tax %", "Net Profit", _
        "EPS in Rs", "EPS Growth(YoY) %", "EPS Growth(QoQ) %" _
    )
    ' Put company name in first row, then metrics in subsequent rows (all in Column A)
    For i = 0 To UBound(metrics)
        If i = 0 Then
            ws.Cells(r + i, 1).Value = IIf(Len(companyName) > 0, companyName, ticker)
        Else
            ws.Cells(r + i, 1).Value = metrics(i)
        End If
        ' Column B is now empty/unused
    Next
    EnsureCompanyBlock = r
End Function

Private Function LookupFactsValue(wsFacts As Worksheet, ByVal ticker As String, ByVal quarterLabel As String, ByVal metric As String) As Variant
    Dim lastRow As Long, i As Long
    Dim quarterValue As String, quarterPart As String
    Dim expectedQuarter As String
    
    ' Normalize the quarter label we're looking for
    expectedQuarter = NormalizeQuarterLabel(quarterLabel)
    lastRow = wsFacts.Cells(wsFacts.Rows.Count, 1).End(xlUp).Row
    
    For i = 2 To lastRow
        If UCase$(wsFacts.Cells(i, 1).Value) = UCase$(ticker) Then
            quarterValue = CStr(wsFacts.Cells(i, 4).Value) ' Column 4 = Quarter (may be "Sep-22 Sales")
            quarterPart = ExtractQuarterFromValue(quarterValue)
            
            ' Check if quarter matches (use normalized forms for comparison)
            If NormalizeQuarterLabel(quarterPart) = expectedQuarter Then
                ' Also check metric in Column 5, or check if quarterValue contains the metric
                Dim metricCol As String
                metricCol = CStr(wsFacts.Cells(i, 5).Value)
                
                ' Check if metric column matches OR if the quarter value contains the metric name
                If Len(metricCol) > 0 And UCase$(Trim$(metricCol)) = UCase$(Trim$(metric)) Then
                    LookupFactsValue = wsFacts.Cells(i, 6).Value ' Column 6 = Value
                    Exit Function
                ElseIf InStr(UCase$(quarterValue), UCase$(metric)) > 0 Then
                    ' Quarter column contains the metric (e.g., "Sep-22 Sales")
                    LookupFactsValue = wsFacts.Cells(i, 6).Value
                    Exit Function
                End If
            End If
        End If
    Next
    LookupFactsValue = ""
End Function


'=========================== Derived calculations ===========================
Private Sub ComputeDerivedRows(ws As Worksheet, ByVal startRow As Long)
    On Error Resume Next
    Dim rowSales As Long, rowSalesYoY As Long, rowSalesQoQ As Long
    Dim rowOp As Long, rowOPM As Long
    Dim rowEPS As Long, rowEPSYoY As Long, rowEPSQoQ As Long
    Dim c As Long, lastC As Long

    rowSales = startRow + 0
    rowSalesYoY = startRow + 1
    rowSalesQoQ = startRow + 2
    rowOp = startRow + 4
    rowOPM = startRow + 5
    rowEPS = startRow + 12
    rowEPSYoY = startRow + 13
    rowEPSQoQ = startRow + 14

    ' Determine last used header column (dynamically)
    lastC = FindLastUsedColumn(ws)
    If lastC < QUARTER_START_COL Then Exit Sub

    For c = QUARTER_START_COL To lastC
        ' OPM % = Operating Profit / Sales * 100
        If NzNum(ws.Cells(rowSales, c).Value) <> 0 And NzNum(ws.Cells(rowOp, c).Value) <> 0 Then
            ws.Cells(rowOPM, c).Value = Round(NzNum(ws.Cells(rowOp, c).Value) / NzNum(ws.Cells(rowSales, c).Value) * 100, 2)
        End If

        ' Sales YoY % = (Sales_t - Sales_t-4) / Sales_t-4 * 100
        If c - 4 >= QUARTER_START_COL Then
            If NzNum(ws.Cells(rowSales, c - 4).Value) <> 0 Then
                ws.Cells(rowSalesYoY, c).Value = Round((NzNum(ws.Cells(rowSales, c).Value) - NzNum(ws.Cells(rowSales, c - 4).Value)) / NzNum(ws.Cells(rowSales, c - 4).Value) * 100, 2)
            End If
        End If

        ' Sales QoQ % = (Sales_t - Sales_t-1) / Sales_t-1 * 100
        If c - 1 >= QUARTER_START_COL Then
            If NzNum(ws.Cells(rowSales, c - 1).Value) <> 0 Then
                ws.Cells(rowSalesQoQ, c).Value = Round((NzNum(ws.Cells(rowSales, c).Value) - NzNum(ws.Cells(rowSales, c - 1).Value)) / NzNum(ws.Cells(rowSales, c - 1).Value) * 100, 2)
            End If
        End If

        ' EPS YoY and QoQ
        If c - 4 >= QUARTER_START_COL Then
            If NzNum(ws.Cells(rowEPS, c - 4).Value) <> 0 Then
                ws.Cells(rowEPSYoY, c).Value = Round((NzNum(ws.Cells(rowEPS, c).Value) - NzNum(ws.Cells(rowEPS, c - 4).Value)) / NzNum(ws.Cells(rowEPS, c - 4).Value) * 100, 2)
            End If
        End If
        If c - 1 >= QUARTER_START_COL Then
            If NzNum(ws.Cells(rowEPS, c - 1).Value) <> 0 Then
                ws.Cells(rowEPSQoQ, c).Value = Round((NzNum(ws.Cells(rowEPS, c).Value) - NzNum(ws.Cells(rowEPS, c - 1).Value)) / NzNum(ws.Cells(rowEPS, c - 1).Value) * 100, 2)
            End If
        End If
    Next c
End Sub

Private Function NzNum(ByVal v As Variant) As Double
    If IsError(v) Or IsNull(v) Or v = "" Then
        NzNum = 0
    Else
        NzNum = CDbl(v)
    End If
End Function

'=========================== Manual Utilities ===========================
Public Sub ManualPopulateSectorFromFacts()
    Dim t As String
    t = InputBox("Enter ticker (e.g., TCS):", "Populate Sector from Facts_Queries")
    If Len(Trim$(t)) = 0 Then Exit Sub
    PopulateSectorForTicker Trim$(UCase$(t))
    MsgBox "Completed population for: " & Trim$(UCase$(t)), vbInformation
End Sub

Public Sub PopulateSectorFromFacts_ActiveCell()
    On Error Resume Next
    Dim ws As Worksheet: Set ws = ActiveSheet
    If ws Is Nothing Then Exit Sub
    If UCase$(ws.Name) <> UCase$(FACTS_SHEET) Then
        MsgBox "Select a row on the '" & FACTS_SHEET & "' sheet.", vbExclamation
        Exit Sub
    End If
    Dim r As Long: r = ActiveCell.Row
    If r < 2 Then
        MsgBox "Select a data row (row >= 2).", vbExclamation
        Exit Sub
    End If
    Dim t As String: t = CStr(ws.Cells(r, 1).Value)
    If Len(Trim$(t)) = 0 Then
        MsgBox "No ticker in column A of the selected row.", vbExclamation
        Exit Sub
    End If
    PopulateSectorForTicker Trim$(UCase$(t))
    MsgBox "Completed population for: " & Trim$(UCase$(t)), vbInformation
End Sub

Public Sub RebuildSectorBlockForTicker()
    Dim t As String, wsSec As Worksheet, startRow As Long, lastCol As Long
    t = InputBox("Enter ticker to rebuild (deletes existing 15-row block and repopulates):", _
                 "Rebuild Sector Block")
    If Len(Trim$(t)) = 0 Then Exit Sub
    Dim wsFacts As Worksheet: Set wsFacts = ThisWorkbook.Sheets(FACTS_SHEET)
    Dim sector As String: sector = GetSectorFromFacts(wsFacts, Trim$(UCase$(t)))
    If Len(sector) = 0 Then
        MsgBox "Ticker not found in Facts_Queries.", vbExclamation
        Exit Sub
    End If
    Set wsSec = EnsureSectorSheet(sector)
    startRow = FindCompanyBlockStart(wsSec, Trim$(UCase$(t)))
    If startRow > 0 Then
        lastCol = FindLastUsedColumn(wsSec)
        If lastCol >= QUARTER_START_COL Then
            wsSec.Range(wsSec.Cells(startRow, 1), wsSec.Cells(startRow + 14, lastCol)).ClearContents
        Else
            wsSec.Range(wsSec.Cells(startRow, 1), wsSec.Cells(startRow + 14, QUARTER_START_COL + 24)).ClearContents
        End If
    End If
    PopulateSectorForTicker Trim$(UCase$(t))
    MsgBox "Rebuilt block for: " & Trim$(UCase$(t)), vbInformation
End Sub

Private Function FindCompanyBlockStart(ws As Worksheet, ByVal ticker As String) As Long
    ' Find company block by checking column A for company name or ticker
    ' Company starts at COMPANY_START_ROW (Row 3)
    Dim r As Long
    For r = COMPANY_START_ROW To 1000
        Dim cellVal As String
        cellVal = CStr(ws.Cells(r, 1).Value)
        If UCase$(cellVal) = UCase$(ticker) Or InStr(UCase$(cellVal), UCase$(ticker)) > 0 Then
            FindCompanyBlockStart = r
            Exit Function
        End If
    Next
End Function

'=========================== Manual Scraping Trigger ===========================
Public Sub ManualTriggerScraping()
    ' Manually trigger scraping for a ticker (when auto-trigger doesn't work)
    Dim ticker As String
    ticker = InputBox("Enter ticker symbol to scrape (e.g., WIPRO):", "Manual Scraping Trigger", "WIPRO")
    
    If Len(Trim$(ticker)) = 0 Then
        MsgBox "No ticker entered. Operation cancelled.", vbInformation
        Exit Sub
    End If
    
    ticker = UCase$(Trim$(ticker))
    
    ' Check if auto_scrape_vba module exists and has the function
    On Error Resume Next
    Application.Run "TriggerAutoScrapeForTicker", ticker
    If Err.Number <> 0 Then
        On Error GoTo 0
        MsgBox "Could not trigger scraping automatically." & vbCrLf & vbCrLf & _
               "Please ensure:" & vbCrLf & _
               "1. The auto_scrape_vba.bas module is imported" & vbCrLf & _
               "2. The Python listener is running (check start_automation.bat)" & vbCrLf & vbCrLf & _
               "Error: " & Err.Description, vbExclamation, "Scraping Trigger Failed"
    Else
        On Error GoTo 0
        MsgBox "Scraping triggered for " & ticker & "." & vbCrLf & vbCrLf & _
               "Please check:" & vbCrLf & _
               "1. Python listener logs for progress" & vbCrLf & _
               "2. Facts_Queries sheet after 1-2 minutes" & vbCrLf & _
               "3. Log sheet for any errors", vbInformation, "Scraping Triggered"
    End If
End Sub

'=========================== Auto-Populate from Config_Tickers ===========================
Public Sub CreateTestSheetWithFormat()
    ' Creates a new test sheet with the fixed format we've established
    Dim sheetName As String, ws As Worksheet
    sheetName = InputBox("Enter sheet name for test (e.g., 'Test_IT'):", "Create Test Sheet", "Test_IT")
    If Len(Trim$(sheetName)) = 0 Then Exit Sub
    
    ' Check if sheet already exists
    On Error Resume Next
    Set ws = ThisWorkbook.Sheets(sheetName)
    On Error GoTo 0
    
    If Not ws Is Nothing Then
        If MsgBox("Sheet '" & sheetName & "' already exists. Replace it?", vbYesNo + vbQuestion, "Sheet Exists") = vbNo Then
            Exit Sub
        End If
        Application.DisplayAlerts = False
        ThisWorkbook.Sheets(sheetName).Delete
        Application.DisplayAlerts = True
    End If
    
    ' Create new sheet
    Set ws = ThisWorkbook.Sheets.Add(After:=ThisWorkbook.Sheets(ThisWorkbook.Sheets.Count))
    ws.Name = sheetName
    
    ' Apply fixed format
    With ws
        .Range("A1").Value = "Company"
        .Range("A1").Font.Bold = True
        .Range("A1").Interior.Color = RGB(200, 220, 255)
        .Columns("A:A").ColumnWidth = 25
        .Columns("B:B").ColumnWidth = 12
        .Columns("C:Z").ColumnWidth = 12
    End With
    
    MsgBox "Test sheet '" & sheetName & "' created with fixed format." & vbCrLf & _
           "Column A: Company/Metrics" & vbCrLf & _
           "Column B: Empty" & vbCrLf & _
           "Columns C+: Quarter headers (will be created when data is populated)", _
           vbInformation, "Sheet Created"
End Sub

Public Sub AutoPopulateFromConfigTickers()
    ' Auto-populate sector sheets for all tickers in Config_Tickers
    Dim wsConfig As Worksheet, wsFacts As Worksheet
    Dim lastRow As Long, i As Long
    Dim ticker As String, sector As String
    Dim successCount As Long, errorCount As Long
    Dim errorList As String
    
    On Error Resume Next
    Set wsConfig = ThisWorkbook.Sheets("Config_Tickers")
    If wsConfig Is Nothing Then
        MsgBox "Config_Tickers sheet not found. Please create it first.", vbExclamation
        Exit Sub
    End If
    
    Set wsFacts = ThisWorkbook.Sheets(FACTS_SHEET)
    If wsFacts Is Nothing Then
        MsgBox FACTS_SHEET & " sheet not found. Please scrape data first.", vbExclamation
        Exit Sub
    End If
    On Error GoTo 0
    
    ' Find last row in Config_Tickers (assume tickers are in column B)
    lastRow = wsConfig.Cells(wsConfig.Rows.Count, 2).End(xlUp).Row
    
    If lastRow < 2 Then
        MsgBox "No tickers found in Config_Tickers sheet (starting from row 2).", vbExclamation
        Exit Sub
    End If
    
    successCount = 0
    errorCount = 0
    errorList = ""
    
    Application.ScreenUpdating = False
    Application.DisplayAlerts = False
    
    ' Process each ticker
    For i = 2 To lastRow
        ticker = Trim$(CStr(wsConfig.Cells(i, 2).Value)) ' Column B = Ticker
        
        If Len(ticker) > 0 Then
            ' Try to get sector from Config_Tickers (column C) or from Facts_Queries
            sector = CStr(wsConfig.Cells(i, 3).Value) ' Column C = Sector
            If Len(Trim$(sector)) = 0 Then
                sector = GetSectorFromFacts(wsFacts, UCase$(ticker))
            End If
            
            If Len(Trim$(sector)) > 0 Then
                On Error Resume Next
                PopulateSectorForTicker UCase$(ticker)
                If Err.Number = 0 Then
                    successCount = successCount + 1
                    Application.StatusBar = "Processed " & successCount & " tickers... (" & ticker & ")"
                Else
                    errorCount = errorCount + 1
                    errorList = errorList & ticker & " (" & Err.Description & "); "
                    Err.Clear
                End If
                On Error GoTo 0
            Else
                errorCount = errorCount + 1
                errorList = errorList & ticker & " (sector not found); "
            End If
        End If
        
        ' Allow UI to update every 5 tickers
        If i Mod 5 = 0 Then
            DoEvents
        End If
    Next i
    
    Application.ScreenUpdating = True
    Application.DisplayAlerts = True
    Application.StatusBar = False
    
    ' Show summary
    Dim msg As String
    msg = "Auto-population complete!" & vbCrLf & vbCrLf
    msg = msg & "Successfully populated: " & successCount & " ticker(s)" & vbCrLf
    If errorCount > 0 Then
        msg = msg & "Errors: " & errorCount & " ticker(s)" & vbCrLf
        msg = msg & "Failed tickers: " & Left$(errorList, 200) & "..."
    End If
    
    MsgBox msg, IIf(errorCount > 0, vbExclamation, vbInformation), "Auto-Populate Complete"
End Sub

Public Sub AutoPopulateSingleTickerFromConfig()
    ' Populate sector sheet for a single ticker selected in Config_Tickers
    Dim ws As Worksheet
    Dim ticker As String
    
    On Error Resume Next
    Set ws = ActiveSheet
    On Error GoTo 0
    
    If ws Is Nothing Then
        MsgBox "No active sheet found.", vbExclamation
        Exit Sub
    End If
    
    If UCase$(ws.Name) <> "CONFIG_TICKERS" Then
        MsgBox "Please select a row in Config_Tickers sheet first.", vbExclamation
        Exit Sub
    End If
    
    Dim r As Long: r = ActiveCell.Row
    If r < 2 Then
        MsgBox "Please select a data row (row >= 2) in Config_Tickers.", vbExclamation
        Exit Sub
    End If
    
    ticker = Trim$(CStr(ws.Cells(r, 2).Value)) ' Column B = Ticker
    If Len(ticker) = 0 Then
        MsgBox "No ticker found in selected row.", vbExclamation
        Exit Sub
    End If
    
    PopulateSectorForTicker UCase$(ticker)
    MsgBox "Completed population for: " & ticker, vbInformation
End Sub

