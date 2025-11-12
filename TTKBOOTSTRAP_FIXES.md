# ttkbootstrap Widget Name Fixes

## Issue
When migrating from standard tkinter/ttk to ttkbootstrap, widget names have different capitalization.

## Common Fixes Applied

### 1. LabelFrame → Labelframe
```python
# ❌ WRONG
ttk.LabelFrame(parent, text="Title")

# ✅ CORRECT
ttk.Labelframe(parent, text="Title")
```

### 2. PanedWindow → Panedwindow
```python
# ❌ WRONG
ttk.PanedWindow(parent, orient=HORIZONTAL)

# ✅ CORRECT
ttk.Panedwindow(parent, orient=HORIZONTAL)
```

### 3. ToolTip Import (Deprecated)
```python
# ❌ DEPRECATED
from ttkbootstrap.tooltip import ToolTip

# ✅ CORRECT
from ttkbootstrap.widgets import ToolTip
```

### 4. Batch File Special Characters
```batch
REM ❌ WRONG - & causes command parsing issues
echo Starting Sector & Signal Manager...

REM ✅ CORRECT
echo Starting Sector and Signal Manager...
```

## Widget Names That Are Correct

These widgets are already correctly capitalized in ttkbootstrap:
- `ttk.Button` ✅
- `ttk.Entry` ✅
- `ttk.Label` ✅
- `ttk.Frame` ✅
- `ttk.Notebook` ✅
- `ttk.Combobox` ✅
- `ttk.Scrollbar` ✅
- `ttk.Checkbutton` ✅
- `ttk.Radiobutton` ✅
- `ttk.Spinbox` ✅
- `ttk.Treeview` ✅
- `ttk.Progressbar` ✅

## Pattern

In ttkbootstrap, compound widget names use **lowercase for the second word**:
- LabelFrame → **Labelframe**
- PanedWindow → **Panedwindow**
- ScrolledText → **Scrolledtext** (if used)

## Reference

Official ttkbootstrap documentation: https://ttkbootstrap.readthedocs.io/

---

**Fixed**: November 8, 2025  
**Status**: All issues resolved ✅

