Attribute VB_Name = "JSONParser"
' Simple JSON Parser for VBA
' Parses JSON strings returned by Python query API

Option Explicit

' Parse JSON and extract nested values (simplified parser)
' This is a basic parser - for complex JSON, consider using a proper JSON library
Public Function GetJSONValue(jsonString As String, keyPath As String) As String
    ' keyPath format: "sector" or "companies[0].ticker" or "metrics.Sales.Dec-22"
    On Error GoTo ErrorHandler
    
    Dim parts() As String
    parts = Split(keyPath, ".")
    
    Dim current As String
    current = jsonString
    
    Dim i As Long
    For i = 0 To UBound(parts)
        Dim part As String
        part = Trim$(parts(i))
        
        ' Check if it's an array access [index]
        If InStr(part, "[") > 0 Then
            ' Array access - extract index
            Dim arrayKey As String, indexStr As String
            Dim bracketPos As Long
            bracketPos = InStr(part, "[")
            arrayKey = Left$(part, bracketPos - 1)
            indexStr = Mid$(part, bracketPos + 1)
            indexStr = Left$(indexStr, Len(indexStr) - 1) ' Remove ]
            
            ' Find array element
            current = ExtractArrayElement(current, arrayKey, CLng(indexStr))
        Else
            ' Simple key access
            current = ExtractJSONValue(current, part)
        End If
    Next i
    
    GetJSONValue = current
    Exit Function
    
ErrorHandler:
    GetJSONValue = ""
End Function

' Extract value for a key from JSON string
Private Function ExtractJSONValue(jsonString As String, key As String) As String
    Dim searchPattern As String
    searchPattern = """" & key & """:"
    
    Dim pos As Long
    pos = InStr(1, jsonString, searchPattern, vbTextCompare)
    
    If pos = 0 Then
        ExtractJSONValue = ""
        Exit Function
    End If
    
    ' Move past the key
    pos = pos + Len(searchPattern)
    
    ' Skip whitespace
    Do While Mid$(jsonString, pos, 1) = " " And pos < Len(jsonString)
        pos = pos + 1
    Loop
    
    ' Extract value
    Dim startPos As Long, endPos As Long
    startPos = pos
    
    ' Check if value is quoted string
    If Mid$(jsonString, startPos, 1) = """" Then
        ' Quoted string
        startPos = startPos + 1
        endPos = InStr(startPos, jsonString, """")
    ElseIf Mid$(jsonString, startPos, 1) = "{" Then
        ' Object - find matching brace
        endPos = FindMatchingBrace(jsonString, startPos, "{", "}")
    ElseIf Mid$(jsonString, startPos, 1) = "[" Then
        ' Array - find matching bracket
        endPos = FindMatchingBrace(jsonString, startPos, "[", "]")
    Else
        ' Number or other - find next comma or brace
        endPos = InStr(startPos, jsonString, ",")
        If endPos = 0 Then endPos = InStr(startPos, jsonString, "}")
        If endPos = 0 Then endPos = InStr(startPos, jsonString, "]")
        If endPos = 0 Then endPos = Len(jsonString) + 1
    End If
    
    If endPos > startPos Then
        ExtractJSONValue = Mid$(jsonString, startPos, endPos - startPos)
    Else
        ExtractJSONValue = ""
    End If
End Function

' Extract array element by index
Private Function ExtractArrayElement(jsonString As String, arrayKey As String, index As Long) As String
    ' First get the array
    Dim arrayStr As String
    arrayStr = ExtractJSONValue(jsonString, arrayKey)
    
    ' Remove outer brackets
    If Left$(arrayStr, 1) = "[" Then
        arrayStr = Mid$(arrayStr, 2)
    End If
    If Right$(arrayStr, 1) = "]" Then
        arrayStr = Left$(arrayStr, Len(arrayStr) - 1)
    End If
    
    ' Parse array elements (simplified - assumes objects are properly formatted)
    Dim elements() As String
    Dim count As Long
    count = 0
    ReDim elements(0 To 100)
    
    Dim pos As Long, depth As Long, startPos As Long
    pos = 1
    startPos = 1
    depth = 0
    
    Do While pos <= Len(arrayStr)
        Dim char As String
        char = Mid$(arrayStr, pos, 1)
        
        If char = "{" Then
            depth = depth + 1
        ElseIf char = "}" Then
            depth = depth - 1
        ElseIf char = "," And depth = 0 Then
            ' Found element boundary
            elements(count) = Mid$(arrayStr, startPos, pos - startPos)
            count = count + 1
            startPos = pos + 1
        End If
        
        pos = pos + 1
    Loop
    
    ' Get last element
    If startPos <= Len(arrayStr) Then
        elements(count) = Mid$(arrayStr, startPos)
        count = count + 1
    End If
    
    ' Return requested element
    If index >= 0 And index < count Then
        ExtractArrayElement = Trim$(elements(index))
    Else
        ExtractArrayElement = ""
    End If
End Function

' Find matching brace/bracket
Private Function FindMatchingBrace(jsonString As String, startPos As Long, openChar As String, closeChar As String) As Long
    Dim depth As Long
    depth = 1
    Dim pos As Long
    pos = startPos + 1
    
    Do While pos <= Len(jsonString) And depth > 0
        Dim char As String
        char = Mid$(jsonString, pos, 1)
        
        If char = openChar Then
            depth = depth + 1
        ElseIf char = closeChar Then
            depth = depth - 1
        End If
        
        pos = pos + 1
    Loop
    
    If depth = 0 Then
        FindMatchingBrace = pos
    Else
        FindMatchingBrace = 0
    End If
End Function

' Parse sector data JSON into structured format for VBA
Public Function ParseSectorDataJSON(jsonString As String) As Object
    On Error GoTo ErrorHandler
    
    Dim dict As Object
    Set dict = CreateObject("Scripting.Dictionary")
    
    ' Extract sector
    dict("sector") = GetJSONValue(jsonString, "sector")
    
    ' Extract quarters (array)
    Dim quartersStr As String
    quartersStr = GetJSONValue(jsonString, "quarters")
    ' Parse array: ["Sep-22","Dec-22",...]
    quartersStr = Replace$(quartersStr, "[", "")
    quartersStr = Replace$(quartersStr, "]", "")
    quartersStr = Replace$(quartersStr, """", "")
    quartersStr = Replace$(quartersStr, " ", "")
    dict("quarters") = Split(quartersStr, ",")
    
    ' Store full JSON for company parsing
    dict("json_string") = jsonString
    
    Set ParseSectorDataJSON = dict
    
    Exit Function
    
ErrorHandler:
    Set ParseSectorDataJSON = Nothing
End Function

