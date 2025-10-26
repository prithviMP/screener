Attribute VB_Name = "modDashboard"
' Quarterly Data Automation - Dashboard Module
' This module handles Dashboard-specific functionality

Option Explicit

' ============================================================================
' DASHBOARD SETUP FUNCTIONS
' ============================================================================

Public Sub SetupDashboard()
    ' Set up the Dashboard with proper formatting and functionality
    Dim dashboardSheet As Worksheet
    Set dashboardSheet = Sheets("Dashboard")
    
    Application.ScreenUpdating = False
    
    ' Clear existing content
    dashboardSheet.Cells.Clear
    
    ' Set up headers and formatting
    Call CreateDashboardHeaders
    Call CreateSignalTables
    Call AddDashboardButtons
    Call FormatDashboard
    
    Application.ScreenUpdating = True
End Sub

Private Sub CreateDashboardHeaders()
    ' Create the main dashboard headers
    Dim dashboardSheet As Worksheet
    Set dashboardSheet = Sheets("Dashboard")
    
    ' Main title
    With dashboardSheet.Range("A1")
        .Value = "Quarterly Data Automation Dashboard"
        .Font.Bold = True
        .Font.Size = 16
        .Font.Color = RGB(255, 255, 255)
        .Interior.Color = RGB(54, 96, 146)
        .HorizontalAlignment = xlCenter
    End With
    
    ' Last updated timestamp
    With dashboardSheet.Range("A2")
        .Value = "Last Updated: " & Format(Now, "yyyy-mm-dd hh:mm:ss")
        .Font.Italic = True
        .Font.Size = 10
    End With
    
    ' Instructions
    With dashboardSheet.Range("A3")
        .Value = "Click on company names to open sector sheets (Viewer password required)"
        .Font.Italic = True
        .Font.Size = 9
        .Font.Color = RGB(100, 100, 100)
    End With
End Sub

Private Sub CreateSignalTables()
    ' Create the BUY, SELL, OTHER signal tables
    Dim dashboardSheet As Worksheet
    Set dashboardSheet = Sheets("Dashboard")
    
    ' BUY Signals Section
    With dashboardSheet.Range("A5")
        .Value = "BUY SIGNALS"
        .Font.Bold = True
        .Font.Size = 14
        .Interior.Color = RGB(144, 238, 144)  ' Light green
        .HorizontalAlignment = xlCenter
    End With
    
    ' BUY table headers
    Dim buyHeaders As Variant
    buyHeaders = Array("Company", "Ticker", "Sector", "Latest Quarter", "Sales (Cr)", "EPS (Rs)", "Signal", "Reason")
    
    Dim i As Integer
    For i = 0 To UBound(buyHeaders)
        With dashboardSheet.Cells(6, i + 1)
            .Value = buyHeaders(i)
            .Font.Bold = True
            .Interior.Color = RGB(230, 255, 230)
            .HorizontalAlignment = xlCenter
        End With
    Next i
    
    ' SELL Signals Section
    With dashboardSheet.Range("A15")
        .Value = "SELL SIGNALS"
        .Font.Bold = True
        .Font.Size = 14
        .Interior.Color = RGB(255, 182, 193)  ' Light red
        .HorizontalAlignment = xlCenter
    End With
    
    ' SELL table headers
    For i = 0 To UBound(buyHeaders)
        With dashboardSheet.Cells(16, i + 1)
            .Value = buyHeaders(i)
            .Font.Bold = True
            .Interior.Color = RGB(255, 230, 230)
            .HorizontalAlignment = xlCenter
        End With
    Next i
    
    ' OTHER Signals Section
    With dashboardSheet.Range("A25")
        .Value = "OTHER SIGNALS"
        .Font.Bold = True
        .Font.Size = 14
        .Interior.Color = RGB(255, 255, 224)  ' Light yellow
        .HorizontalAlignment = xlCenter
    End With
    
    ' OTHER table headers
    For i = 0 To UBound(buyHeaders)
        With dashboardSheet.Cells(26, i + 1)
            .Value = buyHeaders(i)
            .Font.Bold = True
            .Interior.Color = RGB(255, 255, 240)
            .HorizontalAlignment = xlCenter
        End With
    Next i
End Sub

Private Sub AddDashboardButtons()
    ' Add control buttons to the Dashboard
    Dim dashboardSheet As Worksheet
    Set dashboardSheet = Sheets("Dashboard")
    
    ' Refresh Data Button
    With dashboardSheet.Buttons.Add(350, 50, 100, 25)
        .Caption = "Refresh Data"
        .OnAction = "RefreshData"
    End With
    
    ' Reset Workbook Button
    With dashboardSheet.Buttons.Add(460, 50, 100, 25)
        .Caption = "Reset View"
        .OnAction = "ResetWorkbook"
    End With
    
    ' Unlock for Edit Button
    With dashboardSheet.Buttons.Add(570, 50, 100, 25)
        .Caption = "Unlock Edit"
        .OnAction = "UnlockForEdit"
    End With
    
    ' Lock Down Button
    With dashboardSheet.Buttons.Add(680, 50, 100, 25)
        .Caption = "Lock Down"
        .OnAction = "LockDown"
    End With
    
    ' Help Button
    With dashboardSheet.Buttons.Add(790, 50, 80, 25)
        .Caption = "Help"
        .OnAction = "ShowHelp"
    End With
End Sub

Private Sub FormatDashboard()
    ' Apply consistent formatting to the Dashboard
    Dim dashboardSheet As Worksheet
    Set dashboardSheet = Sheets("Dashboard")
    
    ' Auto-fit columns
    dashboardSheet.Columns.AutoFit
    
    ' Add borders to signal tables
    Call AddTableBorders("A5:H12")  ' BUY table
    Call AddTableBorders("A15:H22") ' SELL table
    Call AddTableBorders("A25:H32") ' OTHER table
    
    ' Freeze panes
    dashboardSheet.Range("A4").Select
    ActiveWindow.FreezePanes = True
End Sub

Private Sub AddTableBorders(rangeAddress As String)
    ' Add borders to a table range
    Dim dashboardSheet As Worksheet
    Set dashboardSheet = Sheets("Dashboard")
    
    With dashboardSheet.Range(rangeAddress).Borders
        .LineStyle = xlContinuous
        .Weight = xlThin
        .Color = RGB(0, 0, 0)
    End With
End Sub

' ============================================================================
' DATA POPULATION FUNCTIONS
' ============================================================================

Public Sub PopulateDashboard()
    ' Populate the Dashboard with current signal data
    Dim dashboardSheet As Worksheet
    Dim factsSheet As Worksheet
    Dim lastRow As Long
    Dim i As Long
    Dim currentRow As Long
    
    Set dashboardSheet = Sheets("Dashboard")
    Set factsSheet = Sheets("Facts_Queries")
    
    ' Clear existing data (keep headers)
    dashboardSheet.Range("A7:H12").ClearContents  ' BUY table data
    dashboardSheet.Range("A17:H22").ClearContents ' SELL table data
    dashboardSheet.Range("A27:H32").ClearContents ' OTHER table data
    
    ' Get data from Facts_Queries sheet
    lastRow = factsSheet.Cells(factsSheet.Rows.Count, 1).End(xlUp).Row
    
    ' Initialize counters
    Dim buyRow As Long: buyRow = 7
    Dim sellRow As Long: sellRow = 17
    Dim otherRow As Long: otherRow = 27
    
    ' Process each company
    For i = 2 To lastRow
        Dim ticker As String
        Dim companyName As String
        Dim sector As String
        Dim latestQuarter As String
        Dim latestSales As Double
        Dim latestEPS As Double
        Dim signal As String
        Dim reason As String
        
        ' Get data from Facts_Queries
        ticker = factsSheet.Cells(i, 1).Value
        companyName = factsSheet.Cells(i, 2).Value
        sector = factsSheet.Cells(i, 3).Value
        latestQuarter = factsSheet.Cells(i, 4).Value
        latestSales = factsSheet.Cells(i, 5).Value
        latestEPS = factsSheet.Cells(i, 6).Value
        
        ' Calculate signal (simplified logic)
        signal = CalculateSignal(latestSales, latestEPS)
        reason = GetSignalReason(signal, latestSales, latestEPS)
        
        ' Add to appropriate table
        Select Case signal
            Case "BUY"
                Call AddToTable(dashboardSheet, buyRow, companyName, ticker, sector, latestQuarter, latestSales, latestEPS, signal, reason)
                buyRow = buyRow + 1
            Case "SELL"
                Call AddToTable(dashboardSheet, sellRow, companyName, ticker, sector, latestQuarter, latestSales, latestEPS, signal, reason)
                sellRow = sellRow + 1
            Case Else
                Call AddToTable(dashboardSheet, otherRow, companyName, ticker, sector, latestQuarter, latestSales, latestEPS, signal, reason)
                otherRow = otherRow + 1
        End Select
    Next i
    
    ' Create hyperlinks for navigation
    Call CreateNavigationLinks
End Sub

Private Sub AddToTable(ws As Worksheet, row As Long, companyName As String, ticker As String, sector As String, quarter As String, sales As Double, eps As Double, signal As String, reason As String)
    ' Add a company row to the appropriate signal table
    With ws
        .Cells(row, 1).Value = companyName
        .Cells(row, 2).Value = ticker
        .Cells(row, 3).Value = sector
        .Cells(row, 4).Value = quarter
        .Cells(row, 5).Value = sales
        .Cells(row, 6).Value = eps
        .Cells(row, 7).Value = signal
        .Cells(row, 8).Value = reason
        
        ' Color code the signal
        Select Case signal
            Case "BUY"
                .Cells(row, 7).Interior.Color = RGB(144, 238, 144)
            Case "SELL"
                .Cells(row, 7).Interior.Color = RGB(255, 182, 193)
            Case Else
                .Cells(row, 7).Interior.Color = RGB(255, 255, 224)
        End Select
    End With
End Sub

Private Function CalculateSignal(sales As Double, eps As Double) As String
    ' Calculate signal based on latest data (simplified logic)
    ' This should match the logic in the Python script
    
    ' For now, use a simple placeholder logic
    ' In a real implementation, this would use the actual quarterly data
    If sales > 100000 And eps > 20 Then
        CalculateSignal = "BUY"
    ElseIf sales < 50000 Or eps < 5 Then
        CalculateSignal = "SELL"
    Else
        CalculateSignal = "OTHER"
    End If
End Function

Private Function GetSignalReason(signal As String, sales As Double, eps As Double) As String
    ' Get reason for the signal
    Select Case signal
        Case "BUY"
            GetSignalReason = "Strong performance: Sales ₹" & Format(sales, "#,##0") & " Cr, EPS ₹" & Format(eps, "0.00")
        Case "SELL"
            GetSignalReason = "Weak performance: Sales ₹" & Format(sales, "#,##0") & " Cr, EPS ₹" & Format(eps, "0.00")
        Case Else
            GetSignalReason = "Neutral performance: Sales ₹" & Format(sales, "#,##0") & " Cr, EPS ₹" & Format(eps, "0.00")
    End Select
End Function

' ============================================================================
' NAVIGATION FUNCTIONS
' ============================================================================

Private Sub CreateNavigationLinks()
    ' Create clickable hyperlinks for navigation
    Dim dashboardSheet As Worksheet
    Set dashboardSheet = Sheets("Dashboard")
    
    ' Create links for BUY signals
    Call CreateLinksForTable(dashboardSheet, 7, 12)
    
    ' Create links for SELL signals
    Call CreateLinksForTable(dashboardSheet, 17, 22)
    
    ' Create links for OTHER signals
    Call CreateLinksForTable(dashboardSheet, 27, 32)
End Sub

Private Sub CreateLinksForTable(ws As Worksheet, startRow As Long, endRow As Long)
    ' Create hyperlinks for a specific table range
    Dim i As Long
    
    For i = startRow To endRow
        If ws.Cells(i, 1).Value <> "" Then
            Dim companyName As String
            Dim ticker As String
            Dim sector As String
            
            companyName = ws.Cells(i, 1).Value
            ticker = ws.Cells(i, 2).Value
            sector = ws.Cells(i, 3).Value
            
            ' Create hyperlink
            ws.Hyperlinks.Add _
                Anchor:=ws.Cells(i, 1), _
                Address:="", _
                SubAddress:="", _
                TextToDisplay:=companyName, _
                ScreenTip:="Click to open " & ticker & " in " & sector & " sector"
        End If
    Next i
End Sub

' ============================================================================
' UTILITY FUNCTIONS
' ============================================================================

Public Sub UpdateLastRefreshTime()
    ' Update the last refresh timestamp
    Dim dashboardSheet As Worksheet
    Set dashboardSheet = Sheets("Dashboard")
    
    dashboardSheet.Range("A2").Value = "Last Updated: " & Format(Now, "yyyy-mm-dd hh:mm:ss")
End Sub

Public Sub ClearDashboard()
    ' Clear all dashboard data
    Dim dashboardSheet As Worksheet
    Set dashboardSheet = Sheets("Dashboard")
    
    dashboardSheet.Cells.Clear
    Call SetupDashboard
End Sub
