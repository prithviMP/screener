# Custom Signal Generation - Implementation Plan

## Overview

Enhance the existing signal system to allow users to create custom signal types with their own formulas and display them in the ALL SIGNALS sheet.

## Current System

### Existing Components
1. **Formula Storage**: `data/formulas.json` via `settings_manager.py`
2. **GUI**: Formulas Management tab in `sector_updater_desktop_gui.py`
3. **Signal Generation**: `_generate_signal()` in `trigger_scraping.py`
4. **ALL SIGNALS Sheet**: Populated by `PopulateBuySellSections()` in VBA

### Current Limitations
- Fixed signal types: BUY, SELL, HOLD, OTHER
- Simple formula system (hardcoded conditions)
- No support for custom signal names

## New Requirements

### 1. Custom Signal Types
- Allow creating signals like: "STRONG BUY", "MOMENTUM", "VALUE", "QUALITY", etc.
- Each signal has its own formula
- Each signal appears in its own section in ALL SIGNALS sheet

### 2. Formula System
**Variables Available**:
- `sales_yoy` - Year-over-Year Sales growth %
- `eps_yoy` - Year-over-Year EPS growth %
- `sales_qoq` - Quarter-over-Quarter Sales growth %
- `eps_qoq` - Quarter-over-Quarter EPS growth %
- `opm` - Operating Profit Margin %
- `net_profit` - Net Profit (latest quarter)
- `eps` - EPS in Rs (latest quarter)

**Formula Examples**:
```python
# STRONG BUY
sales_yoy > 20 and eps_yoy > 15 and opm > 15

# MOMENTUM
sales_qoq > 10 and eps_qoq > 10

# VALUE
eps > 10 and opm > 10

# QUALITY
sales_yoy > 10 and eps_yoy > 10 and opm > 15
```

### 3. Signal Sheet Integration
- Each custom signal gets its own section in ALL SIGNALS
- Layout: [Signal Name] | Company | Ticker | Reason
- Auto-adjust sheet layout based on number of signals

## Implementation Plan

### Phase 1: Enhanced Formula Storage

#### 1.1 Update `settings_manager.py`
Add methods:
- `get_all_signal_types()` - Get list of all signal types
- `add_custom_signal()` - Add new custom signal
- `delete_signal()` - Delete custom signal
- `get_formula(signal_type)` - Get formula for signal

#### 1.2 Formula Storage Format
**File**: `data/formulas.json`
```json
{
  "BUY": {
    "condition": "sales_yoy > 15 and eps_yoy > 10",
    "description": "Strong growth in both sales and EPS",
    "enabled": true,
    "color": "#00ff00",
    "priority": 1
  },
  "SELL": {
    "condition": "sales_yoy < -10 or eps_yoy < -10",
    "description": "Declining fundamentals",
    "enabled": true,
    "color": "#ff0000",
    "priority": 2
  },
  "STRONG_BUY": {
    "condition": "sales_yoy > 20 and eps_yoy > 15 and opm > 15",
    "description": "Exceptional growth with strong margins",
    "enabled": true,
    "color": "#006400",
    "priority": 0
  },
  "MOMENTUM": {
    "condition": "sales_qoq > 10 and eps_qoq > 10",
    "description": "Strong quarter-over-quarter momentum",
    "enabled": true,
    "color": "#ffa500",
    "priority": 3
  }
}
```

### Phase 2: Signal Evaluation Engine

#### 2.1 Create `signal_evaluator.py`
```python
class SignalEvaluator:
    def __init__(self):
        self.settings_manager = SettingsManager()
    
    def evaluate_company(self, company_data):
        """Evaluate all signals for a company"""
        # Returns: [(signal_type, matched, reason), ...]
    
    def parse_formula(self, formula, variables):
        """Safely evaluate formula with variables"""
        # Uses ast.literal_eval for safety
    
    def get_company_variables(self, company_data):
        """Extract variables from company data"""
        # Returns: dict of variables
```

#### 2.2 Safe Formula Evaluation
Use Python's `ast` module for safe evaluation:
```python
import ast
import operator

ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.And: operator.and_,
    ast.Or: operator.or_,
    ast.Gt: operator.gt,
    ast.Lt: operator.lt,
    ast.GtE: operator.ge,
    ast.LtE: operator.le,
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
}
```

### Phase 3: GUI Enhancements

#### 3.1 Update `sector_updater_desktop_gui.py`

**Add to Formulas Section**:
1. **Signal List** (left panel)
   - List all signal types
   - Checkbox to enable/disable
   - Priority order (drag to reorder)

2. **Signal Editor** (right panel)
   - Signal Name input
   - Formula editor (syntax highlighting)
   - Description input
   - Color picker
   - Test button (test formula on sample data)

3. **Buttons**:
   - Add New Signal
   - Delete Signal
   - Duplicate Signal
   - Import/Export Signals

**Mockup**:
```
┌─────────────────────────────────────────────────────────┐
│  Signal Management                                       │
├───────────────────┬─────────────────────────────────────┤
│ Signal Types      │  Signal Editor                      │
│                   │                                     │
│ ☑ STRONG_BUY (0)  │  Name: [STRONG_BUY_____________]   │
│ ☑ BUY (1)         │                                     │
│ ☑ HOLD (2)        │  Formula:                          │
│ ☑ SELL (3)        │  ┌──────────────────────────────┐  │
│ ☐ MOMENTUM (4)    │  │sales_yoy > 20 and            │  │
│                   │  │eps_yoy > 15 and              │  │
│ [+ Add Signal]    │  │opm > 15                      │  │
│ [- Delete]        │  └──────────────────────────────┘  │
│ [Copy]            │                                     │
│                   │  Description:                      │
│                   │  [Exceptional growth with          │
│                   │   strong margins]                  │
│                   │                                     │
│                   │  Color: [🎨] Priority: [0_]       │
│                   │                                     │
│                   │  [Test Formula]  [Save]  [Cancel]  │
└───────────────────┴─────────────────────────────────────┘
```

#### 3.2 Formula Syntax Validation
Add real-time validation:
- Check variable names
- Check syntax
- Show error messages

### Phase 4: Signal Generation Integration

#### 4.1 Update `trigger_scraping.py`
Modify `_generate_signal()`:
```python
from signal_evaluator import SignalEvaluator

def _generate_signal(company):
    """Generate signals based on custom formulas"""
    evaluator = SignalEvaluator()
    
    # Get all enabled signals
    signals = evaluator.evaluate_company(company)
    
    # Return highest priority matching signal
    for signal_type, matched, reason in signals:
        if matched:
            return signal_type, reason
    
    return "HOLD", "No signals matched"
```

#### 4.2 Update ALL SIGNALS Sheet Population
Modify VBA or Python to handle dynamic signals:
- Get list of enabled signals
- Create section for each signal
- Populate with matching companies

### Phase 5: ALL SIGNALS Sheet Update

#### 5.1 Python Implementation (Recommended)
Create `update_all_signals.py`:
```python
def update_all_signals_sheet(workbook_path):
    """Update ALL SIGNALS sheet with custom signals"""
    wb = xw.Book(workbook_path)
    ws = wb.sheets["ALL SIGNALS"]
    
    # Get all enabled signals
    settings = SettingsManager()
    formulas = settings.load_formulas()
    enabled_signals = [s for s, f in formulas.items() if f.get('enabled', True)]
    enabled_signals.sort(key=lambda s: formulas[s].get('priority', 999))
    
    # Get all companies
    db = ScreenerDatabase()
    companies = get_all_companies_with_data(db)
    
    # Evaluate signals for each company
    evaluator = SignalEvaluator()
    signal_companies = {signal: [] for signal in enabled_signals}
    
    for company in companies:
        signals = evaluator.evaluate_company(company)
        for signal_type, matched, reason in signals:
            if matched and signal_type in enabled_signals:
                signal_companies[signal_type].append({
                    'company': company.company_name,
                    'ticker': company.ticker,
                    'reason': reason
                })
    
    # Layout signals on sheet
    current_row = 2
    for signal_type in enabled_signals:
        # Write section header
        ws.range(f'A{current_row}').value = signal_type
        ws.range(f'A{current_row}').font.bold = True
        ws.range(f'A{current_row}').color = formulas[signal_type].get('color', '#000000')
        
        # Write companies
        companies_list = signal_companies[signal_type]
        if companies_list:
            for i, comp in enumerate(companies_list):
                row = current_row + 1 + i
                ws.range(f'B{row}').value = comp['company']
                ws.range(f'C{row}').value = comp['ticker']
                ws.range(f'D{row}').value = comp['reason']
        
        current_row += len(companies_list) + 3  # Add gap between sections
```

#### 5.2 VBA Implementation (Alternative)
Update `PopulateBuySellSections()` to call Python:
```vba
Sub PopulateAllSignals()
    ' Call Python script to update ALL SIGNALS
    Dim pythonPath As String
    pythonPath = ThisWorkbook.Path & "\venv\Scripts\python.exe"
    
    Dim scriptPath As String
    scriptPath = ThisWorkbook.Path & "\update_all_signals.py"
    
    Shell pythonPath & " " & scriptPath, vbHide
End Sub
```

### Phase 6: Testing & Documentation

#### 6.1 Test Cases
1. Create custom signal "MOMENTUM"
2. Test formula evaluation
3. Verify signal appears in ALL SIGNALS
4. Test with multiple companies
5. Test priority ordering
6. Test enable/disable signals

#### 6.2 User Documentation
Create `CUSTOM_SIGNALS_GUIDE.md`:
- How to create custom signals
- Formula syntax reference
- Examples for common strategies
- Troubleshooting

## Implementation Order

### Week 1: Core Engine
- [ ] Create `signal_evaluator.py`
- [ ] Update `settings_manager.py`
- [ ] Test formula evaluation

### Week 2: GUI
- [ ] Update formulas section in GUI
- [ ] Add signal list panel
- [ ] Add formula editor
- [ ] Add validation

### Week 3: Integration
- [ ] Update `_generate_signal()`
- [ ] Create `update_all_signals.py`
- [ ] Test end-to-end

### Week 4: Polish
- [ ] Add documentation
- [ ] Add examples
- [ ] Test with real data
- [ ] User feedback

## Example Usage

### Creating a "QUALITY" Signal
1. Open GUI → Settings → Formulas
2. Click "Add New Signal"
3. Name: "QUALITY"
4. Formula: `sales_yoy > 10 and eps_yoy > 10 and opm > 15`
5. Description: "Quality companies with consistent growth and strong margins"
6. Color: Green
7. Priority: 1
8. Save

### Viewing in ALL SIGNALS
1. Run signal generation
2. Open ALL SIGNALS sheet
3. See "QUALITY" section with matching companies

## Benefits

1. **Flexibility**: Create any signal type
2. **Customization**: Tailor formulas to your strategy
3. **Organization**: Each signal has its own section
4. **Automation**: Auto-generate signals for all companies
5. **Maintenance**: Easy to update formulas

## Security Considerations

- Formula evaluation uses AST (safe)
- No `eval()` or `exec()` used
- Only mathematical and logical operators allowed
- Input validation on all formulas

---

**Status**: Planning Phase  
**Next Action**: Create `signal_evaluator.py`

