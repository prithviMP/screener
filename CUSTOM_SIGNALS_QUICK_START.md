# Custom Signals - Quick Start Guide

## What's New? 🎉

You can now create your own custom signal types with your own formulas! No more being limited to just BUY/SELL/HOLD/OTHER.

### Examples of Custom Signals You Can Create
- **STRONG_BUY**: Exceptional growth + strong margins
- **MOMENTUM**: Strong quarter-over-quarter growth
- **VALUE**: Undervalued with good fundamentals
- **QUALITY**: Consistent growth with high margins
- **GROWTH**: Rapid revenue expansion
- **DEFENSIVE**: Stable, low-volatility stocks
- **TURNAROUND**: Recovering from decline

...and anything else you can think of!

## How It Works

### 1. **Create Custom Signal** (via GUI or code)
Define:
- **Signal Name**: e.g., "MOMENTUM"
- **Formula**: e.g., `sales_qoq > 10 and eps_qoq > 10`
- **Description**: What this signal means
- **Priority**: Order of evaluation (lower = higher priority)
- **Color**: Display color (optional)

### 2. **Formula Evaluation**
The system automatically:
- Calculates metrics from quarterly data
- Evaluates your formula for each company
- Returns matching companies

### 3. **Display in ALL SIGNALS Sheet**
Each custom signal gets its own section showing:
- Signal Name (with your chosen color)
- Company Name
- Ticker
- Reason (with actual metric values)

## Available Variables

### Growth Metrics (%)
- `sales_yoy` - Year-over-Year Sales growth
- `eps_yoy` - Year-over-Year EPS growth
- `sales_qoq` - Quarter-over-Quarter Sales growth
- `eps_qoq` - Quarter-over-Quarter EPS growth
- `net_profit_yoy` - Year-over-Year Net Profit growth
- `net_profit_qoq` - Quarter-over-Quarter Net Profit growth

### Margin Metrics (%)
- `opm` - Operating Profit Margin (latest quarter)
- `opm_yoy` - OPM change Year-over-Year
- `opm_qoq` - OPM change Quarter-over-Quarter

### Absolute Values
- `sales` - Latest quarter sales
- `eps` - Latest quarter EPS in Rs
- `net_profit` - Latest quarter net profit
- `operating_profit` - Latest quarter operating profit

### Aliases
- `revenue_growth` = `sales_qoq`
- `profit_growth` = `net_profit_qoq`

## Formula Examples

### 1. STRONG_BUY
```python
sales_yoy > 20 and eps_yoy > 15 and opm > 15
```
**Description**: Exceptional growth with strong margins

### 2. MOMENTUM
```python
sales_qoq > 10 and eps_qoq > 10
```
**Description**: Strong quarter-over-quarter momentum

### 3. VALUE
```python
eps > 10 and opm > 10 and sales_yoy > 5
```
**Description**: Good fundamentals with moderate growth

### 4. QUALITY
```python
sales_yoy > 10 and eps_yoy > 10 and opm > 15
```
**Description**: Quality companies with consistent performance

### 5. GROWTH_STORY
```python
sales_yoy > 30 and sales_qoq > 15
```
**Description**: High growth trajectory

### 6. MARGIN_EXPANSION
```python
opm_yoy > 2 and opm > 12
```
**Description**: Improving profitability

### 7. TURNAROUND
```python
sales_qoq > 5 and eps_qoq > 10 and sales_yoy < 0
```
**Description**: Recovering from decline

### 8. CONSISTENT_PERFORMER
```python
sales_yoy > 5 and sales_yoy < 20 and eps_yoy > 5 and opm > 10
```
**Description**: Steady, predictable growth

### 9. HIGH_MARGIN_GROWER
```python
opm > 20 and sales_yoy > 15
```
**Description**: Premium businesses with strong growth

### 10. DIVIDEND_POTENTIAL
```python
net_profit > 1000 and eps > 20 and opm > 15
```
**Description**: Profitable companies with dividend capacity

## Formula Operators

### Comparison Operators
- `>` Greater than
- `<` Less than
- `>=` Greater than or equal
- `<=` Less than or equal
- `==` Equal to
- `!=` Not equal to

### Logical Operators
- `and` - Both conditions must be true
- `or` - At least one condition must be true
- `not` - Negate a condition

### Arithmetic Operators
- `+` Addition
- `-` Subtraction
- `*` Multiplication
- `/` Division
- `%` Modulo
- `**` Power

### Grouping
- `()` Parentheses for grouping

### Complex Example
```python
(sales_yoy > 15 or eps_yoy > 20) and opm > 12 and net_profit > 500
```

## How to Create a Custom Signal (Python)

```python
from settings_manager import SettingsManager

settings = SettingsManager()

# Add a custom signal
settings.add_custom_signal(
    signal_name="MOMENTUM",
    condition="sales_qoq > 10 and eps_qoq > 10",
    description="Strong quarter-over-quarter momentum",
    enabled=True,
    priority=3,
    color="#ffa500"  # Orange
)
```

## How to Test a Formula

```python
from signal_evaluator import SignalEvaluator

evaluator = SignalEvaluator()

# Test with default sample data
formula = "sales_yoy > 15 and eps_yoy > 10"
success, message = evaluator.test_formula(formula)
print(message)

# Test with custom variables
custom_vars = {
    'sales_yoy': 20.5,
    'eps_yoy': 15.2,
    'opm': 22.0,
}
success, message = evaluator.test_formula(
    "sales_yoy > 15 and opm > 20",
    custom_vars
)
print(message)
```

## How to Use in Signal Generation

The system will automatically:
1. Load all enabled signals
2. Sort by priority (lower number = higher priority)
3. Evaluate each signal for each company
4. Return the first matching signal
5. Display in ALL SIGNALS sheet

### Priority System
- **0**: Highest priority (evaluated first)
- **1-5**: High priority signals
- **6-10**: Medium priority signals  
- **11+**: Low priority signals
- **999**: Default priority (if not specified)

### Example Priority Setup
```python
# Higher priority signals
STRONG_BUY: priority=0
BUY: priority=1
MOMENTUM: priority=2
QUALITY: priority=3

# Medium priority
HOLD: priority=5
VALUE: priority=6

# Lower priority
SELL: priority=10
OTHER: priority=999
```

## Signal Display in ALL SIGNALS Sheet

### Layout
```
┌─────────────────────────────────────────────────────┐
│ STRONG_BUY                                          │
│ Company           | Ticker | Reason                 │
│ TCS               | TCS    | Exceptional growth... │
│ Infosys           | INFY   | Exceptional growth... │
│                                                     │
│ MOMENTUM                                            │
│ Company           | Ticker | Reason                 │
│ Wipro             | WIPRO  | Strong QoQ momentum...│
│                                                     │
│ BUY                                                 │
│ Company           | Ticker | Reason                 │
│ HCL Tech          | HCLTECH| Strong growth in...   │
└─────────────────────────────────────────────────────┘
```

## Best Practices

### 1. **Start Simple**
Begin with basic conditions and refine them over time.

### 2. **Test Your Formulas**
Use the test function before deploying.

### 3. **Use Meaningful Names**
Choose signal names that clearly describe the strategy.

### 4. **Set Appropriate Priorities**
Higher priority signals should be more selective/stronger.

### 5. **Add Good Descriptions**
Help yourself remember what each signal does.

### 6. **Monitor Performance**
Track which signals are working well.

### 7. **Iterate**
Refine formulas based on results.

## Safety Features

### Formula Evaluation is Safe
- Uses Python AST (Abstract Syntax Tree)
- No `eval()` or `exec()` - cannot execute arbitrary code
- Only mathematical and logical operators allowed
- Variables are pre-calculated from data
- All formulas are sandboxed

### What's NOT Allowed
- File operations
- Network calls
- System commands
- Importing modules
- Defining functions
- Complex data structures

### What IS Allowed
- Mathematical operations (+, -, *, /, %, **)
- Comparisons (>, <, >=, <=, ==, !=)
- Logical operations (and, or, not)
- Grouping with parentheses
- Using predefined variables

## Troubleshooting

### Formula Not Working?
1. Check variable names (case-sensitive)
2. Verify operator syntax
3. Test with sample data
4. Check for None values (variables default to 0 if None)

### Signal Not Showing?
1. Verify signal is enabled
2. Check if any companies match the criteria
3. Verify priority order
4. Check ALL SIGNALS sheet refresh

### Common Mistakes
```python
# Wrong: using undefined variable
profit_margin > 15  # ❌ (use 'opm' instead)

# Correct
opm > 15  # ✓

# Wrong: using = instead of ==
sales_yoy = 10  # ❌

# Correct
sales_yoy == 10  # ✓ (though > or < is usually better)

# Wrong: missing parentheses
sales_yoy > 10 and eps_yoy > 5 or opm > 15  # ❌ Ambiguous

# Correct
(sales_yoy > 10 and eps_yoy > 5) or opm > 15  # ✓
```

## Next Steps

1. ✅ **Signal Evaluator Created** - `signal_evaluator.py`
2. ✅ **Settings Manager Updated** - Custom signal methods added
3. ⏳ **GUI Enhancement** - Add custom signal management UI
4. ⏳ **Integration** - Connect to signal generation
5. ⏳ **Sheet Update** - Display custom signals in ALL SIGNALS

## Files Created

1. `signal_evaluator.py` - Safe formula evaluation engine
2. `CUSTOM_SIGNALS_IMPLEMENTATION_PLAN.md` - Detailed implementation plan
3. `CUSTOM_SIGNALS_QUICK_START.md` - This guide

## Example: Complete Workflow

```python
# 1. Create a custom signal
from settings_manager import SettingsManager
settings = SettingsManager()

settings.add_custom_signal(
    signal_name="MOMENTUM",
    condition="sales_qoq > 10 and eps_qoq > 10",
    description="Strong quarter-over-quarter momentum",
    priority=2,
    color="#ffa500"
)

# 2. Test the formula
from signal_evaluator import SignalEvaluator
evaluator = SignalEvaluator()

test_vars = {
    'sales_qoq': 12.5,
    'eps_qoq': 11.3,
}
success, message = evaluator.test_formula(
    "sales_qoq > 10 and eps_qoq > 10",
    test_vars
)
print(f"Test: {message}")  # Should return True

# 3. Use in signal generation
# (This will be integrated into trigger_scraping.py)
# The signal will automatically appear in ALL SIGNALS sheet
```

## Support

For questions or issues:
1. Check formula syntax
2. Test with sample data
3. Review this guide
4. Check implementation plan for details

---

**Status**: Core Engine Complete ✅  
**Next**: GUI Integration  
**Created**: November 8, 2025

