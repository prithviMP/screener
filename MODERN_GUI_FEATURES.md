# Modern GUI - Features & User Guide

## 🎨 What's New?

### Beautiful Modern Design
- ✨ **Modern Theme**: Using ttkbootstrap with professional "cosmo" theme
- 🎨 **Better Colors**: Clean, professional color scheme
- 📱 **Responsive Layout**: Resizable panels and windows
- 💫 **Smooth Animations**: Modern buttons and transitions
- 🔍 **Better Readability**: Larger fonts, better spacing

### Custom Signal Management
- ⚡ **Visual Signal List**: See all your custom signals at a glance
- ✏️ **Interactive Editor**: Click any signal to edit
- 🧪 **Formula Testing**: Test formulas before saving
- 🎨 **Color Coding**: Assign colors to each signal
- 📊 **Priority System**: Drag to reorder (visual indicators)
- ☑️ **Enable/Disable**: Toggle signals with switches

### Enhanced UX
- 💡 **Tooltips**: Helpful hints on hover
- 📋 **Quick Actions**: Common tasks easily accessible
- 📝 **Better Logging**: Clearer activity log with timestamps
- 🔄 **Real-time Updates**: See changes immediately
- ⚠️ **Better Errors**: Clear, helpful error messages

---

## 🚀 Launch the Modern GUI

```bash
cd screener
.\venv\Scripts\python.exe sector_updater_modern_gui.py
```

---

## 📱 Interface Overview

### Tab 1: 📈 Sector Updates
**Left Panel: Sector Selection**
- Dropdown with all custom sectors
- Company count display
- One-click update button
- Quick actions (View Data, Open Excel)

**Right Panel: Activity Log**
- Real-time updates
- Timestamps for all actions
- Save/Clear controls
- Color-coded messages

### Tab 2: ⚡ Custom Signals
**Left Panel: Signal List**
- All signals with checkboxes
- Enable/disable with toggle switches
- Priority indicators
- Click to edit
- ➕ New button to add signals

**Right Panel: Signal Editor**
- Signal name input
- Formula editor with syntax highlighting
- 📖 Variables reference (collapsible)
- Description editor
- Priority & color settings
- Enable/disable switch
- 🧪 Test Formula button
- 💾 Save, 🗑️ Delete, 📋 Duplicate buttons

### Tab 3: ⚙️ Settings
- Sector mappings management
- System settings
- Info and tips

---

## 🎯 How to Create a Custom Signal

### Method 1: Using the GUI (Recommended)

1. **Open the GUI**
   ```bash
   .\venv\Scripts\python.exe sector_updater_modern_gui.py
   ```

2. **Go to Custom Signals Tab** (⚡ tab)

3. **Click "➕ New"** button

4. **Fill in the Details**:
   - **Signal Name**: e.g., "MOMENTUM"
   - **Formula**: e.g., `sales_qoq > 10 and eps_qoq > 10`
   - **Description**: What this signal means
   - **Priority**: 0 = highest priority
   - **Color**: Choose display color (hex code)
   - **Enabled**: Check to activate

5. **Click "🧪 Test Formula"** to validate

6. **Click "💾 Save Signal"** to save

7. **Done!** Your signal is now active

### Method 2: Using Python Code

```python
from settings_manager import SettingsManager

settings = SettingsManager()

settings.add_custom_signal(
    signal_name="MOMENTUM",
    condition="sales_qoq > 10 and eps_qoq > 10",
    description="Strong quarter-over-quarter momentum",
    enabled=True,
    priority=2,
    color="#ffa500"
)
```

---

## 💡 Signal Editor Features

### Formula Editor
- **Syntax Highlighting**: Clear, readable code
- **Auto-Indentation**: Clean formatting
- **Error Detection**: Real-time validation
- **Quick Variables**: Click 📖 to see available variables

### Variables Reference
```
sales_yoy, eps_yoy, sales_qoq, eps_qoq
opm, opm_yoy, opm_qoq
net_profit, net_profit_yoy, net_profit_qoq
eps, sales, operating_profit
```

### Operators Supported
```
Comparison: >, <, >=, <=, ==, !=
Logical: and, or, not
Arithmetic: +, -, *, /, %, **
Grouping: ()
```

### Example Formulas

**STRONG_BUY**:
```python
sales_yoy > 20 and eps_yoy > 15 and opm > 15
```

**MOMENTUM**:
```python
sales_qoq > 10 and eps_qoq > 10
```

**VALUE**:
```python
eps > 10 and opm > 10 and sales_yoy > 5
```

**QUALITY**:
```python
sales_yoy > 10 and eps_yoy > 10 and opm > 15
```

**GROWTH_STORY**:
```python
sales_yoy > 30 and sales_qoq > 15
```

---

## 🎨 UI Customization

### Available Themes
Change the theme by modifying the last line in `sector_updater_modern_gui.py`:

```python
# Light Themes
root = ttk.Window(themename="cosmo")     # Modern blue (default)
root = ttk.Window(themename="flatly")    # Flat design
root = ttk.Window(themename="litera")    # Clean & minimal
root = ttk.Window(themename="minty")     # Fresh green
root = ttk.Window(themename="lumen")     # Light & airy
root = ttk.Window(themename="sandstone") # Warm colors

# Dark Themes
root = ttk.Window(themename="darkly")    # Dark blue
root = ttk.Window(themename="cyborg")    # Dark cyan
root = ttk.Window(themename="superhero") # Dark purple
root = ttk.Window(themename="solar")     # Solarized dark
```

### Color Customization
Edit colors in the code for your brand:
- Header background
- Button colors
- Text colors
- Border colors

---

## ✨ Key Improvements Over Old GUI

### Visual Design
| Old GUI | New GUI |
|---------|---------|
| Plain tkinter | Modern ttkbootstrap |
| Basic gray theme | Professional color schemes |
| Small fonts | Larger, readable fonts |
| Cramped layout | Spacious, organized |
| No icons | Beautiful icons (📊 ⚡ ⚙️) |

### Usability
| Old GUI | New GUI |
|---------|---------|
| Text-only buttons | Icon + text buttons |
| No tooltips | Helpful tooltips everywhere |
| Basic errors | Clear, actionable errors |
| Manual refresh | Real-time updates |
| No status indicator | Live status display |

### Signal Management
| Old GUI | New GUI |
|---------|---------|
| Dropdown selector | Interactive list with checkboxes |
| Basic text editor | Syntax-highlighted editor |
| No testing | Built-in formula testing |
| No visual feedback | Color coding & icons |
| Limited signals | Unlimited custom signals |

---

## 🔧 Troubleshooting

### GUI Won't Start
**Solution**: Install ttkbootstrap
```bash
.\venv\Scripts\python.exe -m pip install ttkbootstrap
```

### Theme Not Loading
**Solution**: Check theme name spelling
```python
# Correct
root = ttk.Window(themename="cosmo")

# Wrong
root = ttk.Window(themename="Cosmo")  # Case-sensitive!
```

### Fonts Look Wrong
**Solution**: Install "Segoe UI" font (usually pre-installed on Windows)

### Colors Not Showing
**Solution**: Check color format (must be hex)
```python
# Correct
color = "#ff5733"

# Wrong
color = "red"  # Use hex instead
```

---

## 📊 Feature Comparison

### Old GUI Features
- ✅ Sector selection
- ✅ Basic update functionality
- ✅ Formula management (basic)
- ✅ Activity log

### New GUI Additions
- ✅ Modern, beautiful design
- ✅ Interactive signal list
- ✅ Visual signal editor
- ✅ Formula testing
- ✅ Color coding
- ✅ Enable/disable switches
- ✅ Priority management
- ✅ Duplicate signals
- ✅ Better error messages
- ✅ Status indicators
- ✅ Tooltips
- ✅ Quick actions
- ✅ Responsive layout
- ✅ Professional themes

---

## 🎯 Quick Actions

### Create Your First Custom Signal

1. **Launch GUI**
   ```bash
   .\venv\Scripts\python.exe sector_updater_modern_gui.py
   ```

2. **Click "⚡ Custom Signals" tab**

3. **Click "➕ New"**

4. **Enter**:
   - Name: `STRONG_BUY`
   - Formula: `sales_yoy > 20 and eps_yoy > 15 and opm > 15`
   - Description: `Exceptional growth with strong margins`
   - Priority: `0`
   - Color: `#006400` (dark green)

5. **Click "🧪 Test Formula"** → Should show "✅ Formula is valid!"

6. **Click "💾 Save Signal"** → Done!

### Edit Existing Signal

1. **Click signal name** in the list (left panel)
2. **Modify** formula, description, etc.
3. **Click "🧪 Test Formula"** (optional)
4. **Click "💾 Save Signal"**

### Duplicate Signal

1. **Click signal name** to edit
2. **Click "📋 Duplicate"**
3. **Change name** (auto-adds "_COPY")
4. **Modify as needed**
5. **Click "💾 Save Signal"**

### Delete Signal

1. **Click signal name** to edit
2. **Click "🗑️ Delete"**
3. **Confirm** deletion
4. **Done!**

---

## 🚀 Next Steps

### Immediate Use
1. ✅ Launch modern GUI
2. ✅ Create custom signals
3. ✅ Test formulas
4. ✅ Enable/disable signals

### Future Enhancements (Planned)
- 🔄 Drag-and-drop priority reordering
- 📊 Signal performance metrics
- 📈 Visual formula builder
- 🎨 Custom color picker dialog
- 📁 Import/export signals
- 🔍 Signal search/filter
- 📱 Mobile-friendly view

---

## 📝 Tips & Tricks

### Productivity Tips

1. **Use Keyboard Shortcuts**
   - Tab: Navigate between fields
   - Ctrl+S: Save (when implemented)
   - Escape: Cancel edit

2. **Test Before Saving**
   - Always test formulas first
   - Use realistic test values
   - Check error messages

3. **Organize by Priority**
   - 0-5: Critical signals
   - 6-10: Important signals
   - 11+: Optional signals

4. **Use Descriptive Names**
   - Good: `STRONG_BUY`, `MOMENTUM`, `VALUE`
   - Bad: `SIG1`, `TEST`, `NEW`

5. **Document Formulas**
   - Use clear descriptions
   - Explain what each metric means
   - Note why this signal matters

---

## 🎨 Design Philosophy

### Modern & Clean
- Minimalist design
- Plenty of white space
- Clear visual hierarchy
- Professional color schemes

### User-Friendly
- Intuitive navigation
- Clear labeling
- Helpful tooltips
- Immediate feedback

### Powerful Yet Simple
- Advanced features available
- But not overwhelming
- Progressive disclosure
- Sensible defaults

---

## 📦 Files

```
screener/
├── sector_updater_modern_gui.py    🆕 Modern GUI application
├── sector_updater_desktop_gui.py   📜 Old GUI (still available)
├── signal_evaluator.py             ⚡ Signal evaluation engine
├── settings_manager.py             ⚙️ Settings management
├── database_handler.py             💾 Database operations
└── data/
    └── formulas.json               📝 Signal formulas
```

---

## 💬 Support

**Questions?** Check:
1. This guide
2. `CUSTOM_SIGNALS_QUICK_START.md`
3. `CUSTOM_SIGNALS_IMPLEMENTATION_PLAN.md`

**Issues?** Create a GitHub issue or contact support.

---

**Status**: ✅ Ready to Use  
**Version**: 2.0 - Modern Edition  
**Last Updated**: November 8, 2025  
**Theme**: Cosmo (Modern Blue)

---

## 🎉 Enjoy Your New Modern Interface!

The old school days are over. Welcome to modern, beautiful software! 🚀

