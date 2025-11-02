Attribute VB_Name = "PopulateSectorFromFacts"
Option Explicit

Private Const FACTS_SHEET As String = "Facts_Queries"

Private Function NormalizeQuarterLabel(ByVal s As String) As String
    On Error Resume Next
    Dim t As String, parts() As String, i As Long, mon As String, yr As Long
    t = Trim(Replace(Replace(Replace(s, "–", "-"), "/", "-"), "--", "-"))
    t = Replace(t, ChrW(&HA0), " ")
    parts = Split(Replace(t, "-", " "))
    Dim map As Object: Set map = CreateObject("Scripting.Dictionary")
    map.CompareMode = 1
    map("JAN") = "Jan": map("FEB") = "Feb": map("MAR") = "Mar": map("APR") = "Apr": map("MAY") = "May": map("JUN") = "Jun"
    map("JUL") = "Jul": map("AUG") = "Aug": map("SEP") = "Sep": map("SEPT") = "Sep": map("OCT") = "Oct": map("NOV") = "Nov": map("DEC") = "Dec"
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

    Set wsFacts = ThisWorkbook.Sheets(FACTS_SHEET)
    sector = GetSectorFromFacts(wsFacts, ticker)
    If Len(sector) = 0 Then Exit Sub

    Set wsSec = EnsureSectorSheet(sector)
    quarters = GetDistinctQuarters(wsFacts, ticker)
    If Not HasAnyQuarter(quarters) Then Exit Sub

    EnsureQuarterHeaders wsSec, quarters
    startRow = EnsureCompanyBlock(wsSec, ticker, GetCompanyName(wsFacts, ticker))

    metrics = Array( _
        "Sales", "Sales Growth(YoY) %", "Sales Growth(QoQ) %", _
        "Expenses", "Operating Profit", "OPM %", "Other Income", "Interest", _
        "Depreciation", "Profit before tax", "Tax %", "Net Profit", _
        "EPS in Rs", "EPS Growth(YoY) %", "EPS Growth(QoQ) %" _
    )

    Dim r As Long, q As Variant, colIdx As Long, val As Variant
    For r = 0 To UBound(metrics)
        For Each q In quarters
            colIdx = GetQuarterColumn(wsSec, CStr(q))
            If colIdx > 0 Then
                val = LookupFactsValue(wsFacts, ticker, CStr(q), CStr(metrics(r)))
                wsSec.Cells(startRow + r, colIdx).Value = val
            End If
        Next q
    Next r

    wsSec.Range(wsSec.Cells(startRow, 1), wsSec.Cells(startRow + 14, 26)).Borders.Weight = 1
    ' Compute derived rows (YoY, QoQ, OPM%) from raw values in case Facts_Queries lacks them
    ComputeDerivedRows wsSec, startRow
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
    lastRow = wsFacts.Cells(wsFacts.Rows.Count, 1).End(xlUp).Row
    For i = 2 To lastRow
        If UCase$(wsFacts.Cells(i, 1).Value) = UCase$(ticker) Then
            q = NormalizeQuarterLabel(CStr(wsFacts.Cells(i, 4).Value))
            If Len(q) > 0 Then dict(q) = 1
        End If
    Next
    GetDistinctQuarters = dict.Keys ' returns a Variant array of distinct quarters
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

Private Sub EnsureQuarterHeaders(ws As Worksheet, quarters As Variant)
    Dim c As Long, key As Variant, existing As Object
    Set existing = CreateObject("Scripting.Dictionary")
    For c = 3 To 26
        If Len(ws.Cells(1, c).Value) > 0 Then
            existing(NormalizeQuarterLabel(CStr(ws.Cells(1, c).Value))) = c
        End If
    Next
    For Each key In quarters
        If Not existing.Exists(CStr(key)) Then
            c = 3
            Do While Len(ws.Cells(1, c).Value) > 0 And c <= 26: c = c + 1: Loop
            If c <= 26 Then
                ws.Cells(1, c).Value = CStr(key)
                ws.Cells(1, c).Font.Bold = True
                ws.Cells(1, c).Interior.Color = RGB(200, 220, 255)
            End If
        End If
    Next
End Sub

Private Function GetQuarterColumn(ws As Worksheet, ByVal quarterLabel As String) As Long
    Dim c As Long, norm As String
    norm = NormalizeQuarterLabel(quarterLabel)
    ' Try to find existing column
    For c = 3 To 26
        If NormalizeQuarterLabel(CStr(ws.Cells(1, c).Value)) = norm Then
            GetQuarterColumn = c
            Exit Function
        End If
    Next
    ' Not found: create a new header at next empty slot
    For c = 3 To 26
        If Len(ws.Cells(1, c).Value) = 0 Then
            ws.Cells(1, c).Value = norm
            ws.Cells(1, c).Font.Bold = True
            ws.Cells(1, c).Interior.Color = RGB(200, 220, 255)
            GetQuarterColumn = c
            Exit Function
        End If
    Next
    ' If we ran out of columns, return 0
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
            .Range("B1").Value = "Metric"
            .Range("A1:B1").Font.Bold = True
            .Range("A1:B1").Interior.Color = RGB(200, 220, 255)
            .Columns("A:A").ColumnWidth = 25
            .Columns("B:B").ColumnWidth = 20
            .Columns("C:Z").ColumnWidth = 12
        End With
    End If
End Function

Private Function EnsureCompanyBlock(ws As Worksheet, ByVal ticker As String, ByVal companyName As String) As Long
    Dim r As Long
    For r = 3 To 1000
        If UCase$(CStr(ws.Cells(r, 1).Value)) = UCase$(ticker) Then
            EnsureCompanyBlock = r
            Exit Function
        End If
    Next
    r = 3
    Do While (Len(ws.Cells(r, 1).Value) > 0 Or Len(ws.Cells(r, 2).Value) > 0) And r < 1000
        r = r + 1
    Loop
    Dim metrics As Variant, i As Long
    metrics = Array( _
        "Sales", "Sales Growth(YoY) %", "Sales Growth(QoQ) %", _
        "Expenses", "Operating Profit", "OPM %", "Other Income", "Interest", _
        "Depreciation", "Profit before tax", "Tax %", "Net Profit", _
        "EPS in Rs", "EPS Growth(YoY) %", "EPS Growth(QoQ) %" _
    )
    For i = 0 To UBound(metrics)
        If i = 0 Then
            ws.Cells(r + i, 1).Value = IIf(Len(companyName) > 0, companyName, ticker)
        Else
            ws.Cells(r + i, 1).Value = ""
        End If
        ws.Cells(r + i, 2).Value = metrics(i)
    Next
    EnsureCompanyBlock = r
End Function

Private Function LookupFactsValue(wsFacts As Worksheet, ByVal ticker As String, ByVal quarterLabel As String, ByVal metric As String) As Variant
    Dim lastRow As Long, i As Long
    Dim qNorm As String: qNorm = NormalizeQuarterLabel(quarterLabel)
    lastRow = wsFacts.Cells(wsFacts.Rows.Count, 1).End(xlUp).Row
    For i = 2 To lastRow
        If UCase$(wsFacts.Cells(i, 1).Value) = UCase$(ticker) Then
            If NormalizeQuarterLabel(CStr(wsFacts.Cells(i, 4).Value)) = qNorm Then
                If CStr(wsFacts.Cells(i, 5).Value) = metric Then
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

    ' Determine last used header column
    lastC = 26
    Do While lastC >= 3 And Len(ws.Cells(1, lastC).Value) = 0
        lastC = lastC - 1
    Loop
    If lastC < 3 Then Exit Sub

    For c = 3 To lastC
        ' OPM % = Operating Profit / Sales * 100
        If NzNum(ws.Cells(rowSales, c).Value) <> 0 And NzNum(ws.Cells(rowOp, c).Value) <> 0 Then
            ws.Cells(rowOPM, c).Value = Round(NzNum(ws.Cells(rowOp, c).Value) / NzNum(ws.Cells(rowSales, c).Value) * 100, 2)
        End If

        ' Sales YoY % = (Sales_t - Sales_t-4) / Sales_t-4 * 100
        If c - 4 >= 3 Then
            If NzNum(ws.Cells(rowSales, c - 4).Value) <> 0 Then
                ws.Cells(rowSalesYoY, c).Value = Round((NzNum(ws.Cells(rowSales, c).Value) - NzNum(ws.Cells(rowSales, c - 4).Value)) / NzNum(ws.Cells(rowSales, c - 4).Value) * 100, 2)
            End If
        End If

        ' Sales QoQ % = (Sales_t - Sales_t-1) / Sales_t-1 * 100
        If c - 1 >= 3 Then
            If NzNum(ws.Cells(rowSales, c - 1).Value) <> 0 Then
                ws.Cells(rowSalesQoQ, c).Value = Round((NzNum(ws.Cells(rowSales, c).Value) - NzNum(ws.Cells(rowSales, c - 1).Value)) / NzNum(ws.Cells(rowSales, c - 1).Value) * 100, 2)
            End If
        End If

        ' EPS YoY and QoQ
        If c - 4 >= 3 Then
            If NzNum(ws.Cells(rowEPS, c - 4).Value) <> 0 Then
                ws.Cells(rowEPSYoY, c).Value = Round((NzNum(ws.Cells(rowEPS, c).Value) - NzNum(ws.Cells(rowEPS, c - 4).Value)) / NzNum(ws.Cells(rowEPS, c - 4).Value) * 100, 2)
            End If
        End If
        If c - 1 >= 3 Then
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
    Dim t As String
    t = InputBox("Enter ticker to rebuild (deletes existing 15-row block and repopulates):", _
                 "Rebuild Sector Block")
    If Len(Trim$(t)) = 0 Then Exit Sub
    Dim wsFacts As Worksheet: Set wsFacts = ThisWorkbook.Sheets(FACTS_SHEET)
    Dim sector As String: sector = GetSectorFromFacts(wsFacts, Trim$(UCase$(t)))
    If Len(sector) = 0 Then
        MsgBox "Ticker not found in Facts_Queries.", vbExclamation
        Exit Sub
    End If
    Dim wsSec As Worksheet: Set wsSec = EnsureSectorSheet(sector)
    Dim startRow As Long: startRow = FindCompanyBlockStart(wsSec, Trim$(UCase$(t)))
    If startRow > 0 Then
        wsSec.Range(wsSec.Cells(startRow, 1), wsSec.Cells(startRow + 14, 26)).ClearContents
    End If
    PopulateSectorForTicker Trim$(UCase$(t))
    MsgBox "Rebuilt block for: " & Trim$(UCase$(t)), vbInformation
End Sub

Private Function FindCompanyBlockStart(ws As Worksheet, ByVal ticker As String) As Long
    Dim r As Long
    For r = 3 To 1000
        If UCase$(CStr(ws.Cells(r, 1).Value)) = UCase$(ticker) Then
            FindCompanyBlockStart = r
            Exit Function
        End If
    Next
End Function

