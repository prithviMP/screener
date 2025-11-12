#!/usr/bin/env python3
"""
Modern Sector Sheet Updater GUI
Beautiful, modern interface with custom signal management
"""

import tkinter as tk
from tkinter import messagebox, scrolledtext
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from ttkbootstrap.widgets import ToolTip
from ttkbootstrap.dialogs import Messagebox
import threading
import sys
import os
from pathlib import Path
import logging
from datetime import datetime
import json
from typing import Any, Dict, List, Optional

# Add python_backend to path
sys.path.append(str(Path(__file__).parent / 'python_backend'))

from database_handler import ScreenerDatabase
from settings_manager import SettingsManager
from signal_evaluator import SignalEvaluator
from sector_view_service import SectorViewService

# ===== CUSTOM WIDGETS =====

class SearchableCombobox(ttk.Combobox):
    """
    A Combobox with autocomplete/search functionality
    User can type to filter options in real-time
    """
    def __init__(self, parent, values=None, **kwargs):
        # Remove readonly state if present
        if 'state' in kwargs and kwargs['state'] == 'readonly':
            del kwargs['state']
        
        super().__init__(parent, **kwargs)
        
        self._all_values = values if values else []
        self['values'] = self._all_values
        
        # Bind events for autocomplete
        self.bind('<KeyRelease>', self._on_keyrelease)
        self.bind('<FocusIn>', self._on_focus_in)
        self.bind('<<ComboboxSelected>>', self._on_select)
        
        # Store original value
        self._original_value = self.get()
    
    def set_values(self, values):
        """Update the available values"""
        self._all_values = values
        self['values'] = values
    
    def _on_keyrelease(self, event):
        """Handle key release for autocomplete"""
        # Ignore special keys
        if event.keysym in ('BackSpace', 'Left', 'Right', 'Up', 'Down', 
                            'Home', 'End', 'Delete', 'Return', 'Tab'):
            return
        
        # Get current text
        current_text = self.get().lower()
        
        if not current_text:
            # If empty, show all values
            self['values'] = self._all_values
        else:
            # Filter values that contain the typed text
            filtered = [
                value for value in self._all_values
                if current_text in value.lower()
            ]
            self['values'] = filtered
            
            # Auto-expand dropdown if there are matches
            if filtered:
                self.event_generate('<Down>')
    
    def _on_focus_in(self, event):
        """Handle focus in - show all values"""
        self['values'] = self._all_values
    
    def _on_select(self, event):
        """Handle selection"""
        self._original_value = self.get()
    
    def get_selected(self):
        """Get the selected value, ensuring it's valid"""
        current = self.get()
        if current in self._all_values:
            return current
        return self._original_value if self._original_value in self._all_values else None

# Configure logging with Unicode safety
class SafeConsoleHandler(logging.StreamHandler):
    """Stream handler that safely handles Unicode errors"""
    def emit(self, record):
        try:
            msg = self.format(record)
            stream = self.stream
            # Safely encode for console
            try:
                stream.write(msg + self.terminator)
            except UnicodeEncodeError:
                # Fallback to ASCII if console can't handle Unicode
                safe_msg = msg.encode('ascii', errors='replace').decode('ascii')
                stream.write(safe_msg + self.terminator)
            self.flush()
        except Exception:
            self.handleError(record)

# Set up logging
log_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

# File handler (supports UTF-8)
file_handler = logging.FileHandler('logs/sector_updater_modern_gui.log', encoding='utf-8')
file_handler.setFormatter(log_formatter)

# Console handler (safe for Windows cp1252)
console_handler = SafeConsoleHandler()
console_handler.setFormatter(log_formatter)

# Configure root logger
logging.basicConfig(
    level=logging.INFO,
    handlers=[file_handler, console_handler]
)
logger = logging.getLogger(__name__)


class ModernSectorUpdaterApp:
    """Modern, beautiful GUI for sector sheet updates and signal management"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Sector & Signal Manager - Modern Edition")
        self.root.geometry("1200x800")
        
        # Initialize database
        try:
            self.db = ScreenerDatabase()
            self.settings_manager = SettingsManager()
            self.signal_evaluator = SignalEvaluator()
            self.view_service = SectorViewService(
                db=self.db,
                settings=self.settings_manager
            )
            logger.info("Initialized successfully")
        except Exception as e:
            logger.error(f"Initialization failed: {e}")
            Messagebox.show_error("Failed to initialize: {}".format(e), "Error")
            sys.exit(1)
        
        # State variables
        self.available_sectors = []
        self.selected_signal = None
        self.signal_list_items = {}
        self.view_sector_var = tk.StringVar()
        self.view_quarter_var = tk.IntVar(value=12)
        self.view_summary_labels = {}
        self.view_cards_window = None
        self.dashboard_eval_mode = tk.StringVar(value="latest_n")
        self.dashboard_custom_quarters: List[str] = []
        self.dashboard_ticker_var = tk.StringVar()
        self.dashboard_custom_label_var = tk.StringVar(value="No custom quarters selected")
        self.dashboard_sector_var = tk.StringVar(value="All Sectors")
        self.dashboard_signal_var = tk.StringVar(value="All Signals")
        self.dashboard_quarter_var = tk.IntVar(value=4)
        self.dashboard_results: List[Dict[str, Any]] = []
        self.dashboard_summary_labels: Dict[str, ttk.Label] = {}
        self.dashboard_status_var = tk.StringVar(value="Ready")
        
        # Setup modern UI
        self.setup_modern_ui()
        self.load_data()
    
    def setup_modern_ui(self):
        """Setup modern, beautiful UI"""
        
        # ===== HEADER =====
        header_frame = ttk.Frame(self.root, bootstyle="primary")
        header_frame.pack(fill=X, padx=0, pady=0)
        
        # Title with icon
        title_frame = ttk.Frame(header_frame)
        title_frame.pack(fill=X, padx=20, pady=15)
        
        ttk.Label(
            title_frame,
            text="📊 Sector & Signal Manager",
            font=("Segoe UI", 24, "bold"),
            bootstyle="inverse-primary"
        ).pack(side=LEFT)
        
        ttk.Label(
            title_frame,
            text="v2.0 - Modern Edition",
            font=("Segoe UI", 10),
            bootstyle="inverse-primary"
        ).pack(side=LEFT, padx=10)
        
        # Status indicator
        self.status_label = ttk.Label(
            title_frame,
            text="● Ready",
            font=("Segoe UI", 10, "bold"),
            bootstyle="success"
        )
        self.status_label.pack(side=RIGHT)
        
        # ===== MAIN CONTENT =====
        content_frame = ttk.Frame(self.root)
        content_frame.pack(fill=BOTH, expand=YES, padx=15, pady=15)
        
        # Notebook with tabs
        self.notebook = ttk.Notebook(content_frame, bootstyle="primary")
        self.notebook.pack(fill=BOTH, expand=YES)
        
        # Tab 1: Sector Updates
        self.setup_sector_tab()
        
        # Tab 2: Add Companies
        self.setup_add_companies_tab()
        
        # Tab 3: Sector Views
        self.setup_views_tab()
        
        # Tab 4: Dashboard
        self.setup_dashboard_tab()
        
        # Tab 5: Custom Signals
        self.setup_signals_tab()
        
        # Tab 6: Settings
        self.setup_settings_tab()
        
        # ===== FOOTER =====
        footer_frame = ttk.Frame(self.root, bootstyle="secondary")
        footer_frame.pack(fill=X, side=BOTTOM)
        
        ttk.Label(
            footer_frame,
            text="Powered by Python • ttkbootstrap • xlwings",
            font=("Segoe UI", 9),
            bootstyle="secondary"
        ).pack(pady=8)
    
    def setup_sector_tab(self):
        """Setup modern sector update tab"""
        sector_tab = ttk.Frame(self.notebook)
        self.notebook.add(sector_tab, text="  📈 Sector Updates  ")
        
        # Main container
        main_container = ttk.Frame(sector_tab)
        main_container.pack(fill=BOTH, expand=YES, padx=20, pady=20)
        
        # ===== LEFT PANEL: Sector Selection =====
        left_frame = ttk.Labelframe(
            main_container,
            text="Select Sector",
            bootstyle="primary",
            padding=15
        )
        left_frame.pack(side=LEFT, fill=BOTH, expand=YES, padx=(0, 10))
        
        # Sector dropdown
        ttk.Label(
            left_frame,
            text="Choose sector to update:",
            font=("Segoe UI", 11)
        ).pack(anchor=W, pady=(0, 10))
        
        self.sector_var = tk.StringVar()
        self.sector_combo = SearchableCombobox(
            left_frame,
            textvariable=self.sector_var,
            font=("Segoe UI", 11),
            bootstyle="primary"
        )
        self.sector_combo.pack(fill=X, pady=(0, 15))
        
        # Company count
        self.company_count_label = ttk.Label(
            left_frame,
            text="Companies: 0",
            font=("Segoe UI", 10),
            bootstyle="info"
        )
        self.company_count_label.pack(anchor=W, pady=(0, 20))
        
        # Update button
        self.update_btn = ttk.Button(
            left_frame,
            text="🔄 Refresh All Companies",
            command=self.start_update,
            bootstyle="success",
            width=25
        )
        self.update_btn.pack(pady=10)
        
        # Quick actions
        quick_frame = ttk.Labelframe(
            left_frame,
            text="Quick Actions",
            padding=10
        )
        quick_frame.pack(fill=X, pady=(20, 0))
        
        ttk.Button(
            quick_frame,
            text="📊 View Data",
            command=self.view_sector_data,
            bootstyle="info-outline",
            width=20
        ).pack(pady=5)
        
        ttk.Button(
            quick_frame,
            text="📁 Open Excel",
            command=self.open_excel,
            bootstyle="secondary-outline",
            width=20
        ).pack(pady=5)
        
        # ===== RIGHT PANEL: Activity Log =====
        right_frame = ttk.Labelframe(
            main_container,
            text="Activity Log",
            bootstyle="secondary",
            padding=15
        )
        right_frame.pack(side=LEFT, fill=BOTH, expand=YES)
        
        # Log area
        self.log_text = scrolledtext.ScrolledText(
            right_frame,
            font=("Consolas", 10),
            wrap=tk.WORD,
            height=20
        )
        self.log_text.pack(fill=BOTH, expand=YES)
        
        # Log controls
        log_controls = ttk.Frame(right_frame)
        log_controls.pack(fill=X, pady=(10, 0))
        
        ttk.Button(
            log_controls,
            text="Clear Log",
            command=self.clear_log,
            bootstyle="warning-outline"
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            log_controls,
            text="Save Log",
            command=self.save_log,
            bootstyle="info-outline"
        ).pack(side=LEFT)
        
        # Progress bar (at bottom of sector tab)
        progress_frame = ttk.Labelframe(
            main_container,
            text="Progress",
            padding=10
        )
        progress_frame.pack(side=BOTTOM, fill=X, pady=(10, 0))
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            variable=self.progress_var,
            maximum=100,
            bootstyle="success-striped"
        )
        self.progress_bar.pack(fill=X, pady=5)
        
        self.progress_status_label = ttk.Label(
            progress_frame,
            text="Ready",
            font=("Segoe UI", 9)
        )
        self.progress_status_label.pack()
    
    def setup_add_companies_tab(self):
        """Setup add companies tab"""
        add_tab = ttk.Frame(self.notebook)
        self.notebook.add(add_tab, text="  ➕ Add Companies  ")
        
        container = ttk.Frame(add_tab)
        container.pack(fill=BOTH, expand=YES, padx=20, pady=20)
        
        # Header
        ttk.Label(
            container,
            text="Add New Company to Database",
            font=("Segoe UI", 16, "bold")
        ).pack(pady=(0, 10))
        
        ttk.Label(
            container,
            text="Scrape data from Screener.in and add to your sector sheet",
            font=("Segoe UI", 10),
            bootstyle="secondary"
        ).pack(pady=(0, 20))
        
        # Input form
        form_frame = ttk.Labelframe(
            container,
            text="Company Details",
            bootstyle="primary",
            padding=20
        )
        form_frame.pack(fill=X, pady=(0, 20))
        
        # Sector selection
        ttk.Label(
            form_frame,
            text="Sector:",
            font=("Segoe UI", 11, "bold")
        ).grid(row=0, column=0, sticky=W, pady=10, padx=(0, 15))
        
        self.add_sector_var = tk.StringVar()
        
        # Get screener sectors
        self.screener_sectors = self.get_screener_sectors()
        
        self.add_sector_combo = SearchableCombobox(
            form_frame,
            textvariable=self.add_sector_var,
            values=self.screener_sectors,
            font=("Segoe UI", 11),
            width=35
        )
        self.add_sector_combo.grid(row=0, column=1, sticky=W, pady=10)
        if self.screener_sectors:
            self.add_sector_combo.current(0)
        
        # Company ticker
        ttk.Label(
            form_frame,
            text="Company Ticker:",
            font=("Segoe UI", 11, "bold")
        ).grid(row=1, column=0, sticky=W, pady=10, padx=(0, 15))
        
        self.ticker_var = tk.StringVar()
        self.ticker_entry = ttk.Entry(
            form_frame,
            textvariable=self.ticker_var,
            font=("Segoe UI", 11),
            width=35
        )
        self.ticker_entry.grid(row=1, column=1, sticky=W, pady=10)
        
        # Add button
        self.add_company_btn = ttk.Button(
            form_frame,
            text="🔍 Scrape & Add Company",
            command=self.start_add_company,
            bootstyle="success",
            width=30
        )
        self.add_company_btn.grid(row=2, column=0, columnspan=2, pady=(20, 0))
        
        # Instructions
        instructions_frame = ttk.Labelframe(
            container,
            text="Instructions",
            bootstyle="info",
            padding=15
        )
        instructions_frame.pack(fill=X)
        
        instructions = """
1. Select the sector this company belongs to
2. Enter the company ticker symbol (e.g., RELIANCE, TCS, INFY)
3. Click "Scrape & Add Company" to fetch data from Screener.in
4. The company will be added to the database and the sector sheet will be updated

⚠️ Note: The ticker must be valid on Screener.in
"""
        ttk.Label(
            instructions_frame,
            text=instructions,
            font=("Segoe UI", 10),
            justify=LEFT
        ).pack(anchor=W)
    
    def setup_views_tab(self):
        """Setup the sector views tab for exploring data visually"""
        views_tab = ttk.Frame(self.notebook)
        self.notebook.add(views_tab, text="  🗂 Sector Views  ")
        
        filter_frame = ttk.Labelframe(
            views_tab,
            text="View Filters",
            bootstyle="info",
            padding=15
        )
        filter_frame.pack(fill=X, padx=20, pady=(20, 10))
        
        ttk.Label(
            filter_frame,
            text="Sector:",
            font=("Segoe UI", 11, "bold")
        ).pack(side=LEFT)
        
        self.views_sector_combo = SearchableCombobox(
            filter_frame,
            textvariable=self.view_sector_var,
            font=("Segoe UI", 11),
            width=35
        )
        self.views_sector_combo.pack(side=LEFT, padx=(8, 20))
        self.views_sector_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_sector_view())
        
        ttk.Label(
            filter_frame,
            text="Quarters:",
            font=("Segoe UI", 11, "bold")
        ).pack(side=LEFT)
        
        self.view_quarter_spin = ttk.Spinbox(
            filter_frame,
            from_=4,
            to=20,
            increment=1,
            width=6,
            textvariable=self.view_quarter_var,
            command=self.refresh_sector_view
        )
        self.view_quarter_spin.pack(side=LEFT, padx=8)
        
        self.view_refresh_btn = ttk.Button(
            filter_frame,
            text="Refresh View",
            bootstyle="info-outline",
            command=self.refresh_sector_view
        )
        self.view_refresh_btn.pack(side=LEFT, padx=(10, 0))
        
        self.view_status_label = ttk.Label(
            filter_frame,
            text="Select a sector to begin",
            font=("Segoe UI", 10),
            bootstyle="secondary"
        )
        self.view_status_label.pack(side=RIGHT)
        
        # Main content area
        content_frame = ttk.Frame(views_tab)
        content_frame.pack(fill=BOTH, expand=YES, padx=20, pady=(0, 20))
        
        # Company cards container (scrollable)
        cards_container = ttk.Frame(content_frame)
        cards_container.pack(side=LEFT, fill=BOTH, expand=YES)
        
        self.view_cards_canvas = tk.Canvas(cards_container, highlightthickness=0)
        self.view_cards_canvas.pack(side=LEFT, fill=BOTH, expand=YES)
        
        cards_scrollbar = ttk.Scrollbar(
            cards_container,
            orient=VERTICAL,
            command=self.view_cards_canvas.yview
        )
        cards_scrollbar.pack(side=RIGHT, fill=Y)
        self.view_cards_canvas.configure(yscrollcommand=cards_scrollbar.set)
        
        self.view_cards_inner = ttk.Frame(self.view_cards_canvas)
        self.view_cards_window = self.view_cards_canvas.create_window(
            (0, 0),
            window=self.view_cards_inner,
            anchor="nw"
        )
        
        self.view_cards_inner.bind("<Configure>", self._on_view_canvas_configure)
        self.view_cards_canvas.bind("<Configure>", self._sync_view_canvas_width)
        self.view_cards_canvas.bind("<Enter>", lambda e: self.view_cards_canvas.bind_all("<MouseWheel>", self._on_view_mousewheel))
        self.view_cards_canvas.bind("<Leave>", lambda e: self.view_cards_canvas.unbind_all("<MouseWheel>"))
        
        # Signal summary panel
        self.view_summary_frame = ttk.Labelframe(
            content_frame,
            text="Signal Summary",
            bootstyle="primary",
            padding=15
        )
        self.view_summary_frame.pack(side=RIGHT, fill=Y, padx=(15, 0), pady=(0, 5))
        
        self.view_summary_header = ttk.Label(
            self.view_summary_frame,
            text="No data loaded",
            font=("Segoe UI", 10, "italic"),
            bootstyle="secondary"
        )
        self.view_summary_header.pack(pady=(0, 10))
        
        self.view_summary_container = ttk.Frame(self.view_summary_frame)
        self.view_summary_container.pack(fill=BOTH, expand=YES)
        
        ttk.Label(
            self.view_summary_container,
            text="Signals will appear here after loading a sector.",
            font=("Segoe UI", 9),
            bootstyle="secondary",
            wraplength=200,
            justify=LEFT
        ).pack(anchor=W)

    def _set_view_status(self, message: str, style: str = "secondary"):
        """Update the status label for sector views tab."""
        self.view_status_label.config(text=message, bootstyle=style)

    def refresh_sector_view(self):
        """Refresh the sector view cards and summaries."""
        if not hasattr(self, "views_sector_combo"):
            return

        sector = self.view_sector_var.get()
        if not sector and self.available_sectors:
            sector = self.available_sectors[0]
            self.view_sector_var.set(sector)

        if not sector:
            self._set_view_status("No sectors available", "warning")
            self._render_view_company_cards({"companies": [], "quarters": []})
            self._render_view_signal_summary({"companies": []})
            return

        try:
            quarters = int(self.view_quarter_var.get())
        except (tk.TclError, ValueError):
            quarters = 12
            self.view_quarter_var.set(quarters)

        quarters = max(1, min(quarters, 20))
        self.view_quarter_var.set(quarters)

        self._set_view_status(f"Loading {sector} sector...", "info")
        self.view_refresh_btn.config(state="disabled")

        threading.Thread(
            target=self._load_sector_view_async,
            args=(sector, quarters),
            daemon=True
        ).start()

    def _load_sector_view_async(self, sector: str, quarters: int):
        """Background loader for sector overview data."""
        try:
            overview = self.view_service.get_sector_overview(
                sector=sector,
                quarters_limit=quarters,
                include_signals=True
            )
            self.root.after(0, lambda: self._update_sector_view_ui(sector, overview))
        except Exception as exc:
            logger.error("Failed to load sector view for %s: %s", sector, exc)
            self.root.after(0, lambda: self._handle_view_error(sector, exc))

    def _handle_view_error(self, sector: str, error: Exception):
        """Handle errors that occur while fetching sector view data."""
        self.view_refresh_btn.config(state="normal")
        self._set_view_status("Error loading sector view", "danger")
        self._render_view_company_cards({"companies": [], "quarters": []})
        self._render_view_signal_summary({"companies": []})
        self.log_message(f"[ERROR] Failed to load {sector} view: {error}", level="ERROR")

    def _update_sector_view_ui(self, sector: str, overview: Dict[str, Any]):
        """Render sector view data after it has been loaded."""
        self.view_refresh_btn.config(state="normal")

        companies = overview.get("companies", []) if overview else []
        quarters = overview.get("quarters", []) if overview else []

        if not companies:
            self._set_view_status(f"No companies found for {sector}", "warning")
        else:
            self._set_view_status(
                f"Showing {len(companies)} companies ({len(quarters)} quarters)",
                "success"
            )

        self._render_view_company_cards(overview)
        self._render_view_signal_summary(overview)

    def _render_view_company_cards(self, overview: Dict[str, Any]):
        """Render scrollable company cards for the selected sector."""
        for child in self.view_cards_inner.winfo_children():
            child.destroy()

        companies = overview.get("companies", []) if overview else []
        quarters = overview.get("quarters", []) if overview else []

        if not companies:
            ttk.Label(
                self.view_cards_inner,
                text="No data available for this sector.",
                font=("Segoe UI", 11, "italic"),
                bootstyle="secondary"
            ).pack(anchor=CENTER, pady=40)
            self.view_cards_canvas.yview_moveto(0)
            return

        for company in companies:
            self._create_company_card(company, quarters)

        self.view_cards_canvas.yview_moveto(0)

    def _create_company_card(self, company: Dict[str, Any], quarters: List[str]):
        """Create and pack a single company card widget."""
        signal = (company.get("signal") or "OTHER").upper()
        signal_style_map = {
            "BUY": "success",
            "SELL": "danger",
            "HOLD": "info",
            "OTHER": "secondary"
        }
        signal_style = signal_style_map.get(signal, "secondary")

        card = ttk.Frame(
            self.view_cards_inner,
            bootstyle="secondary",
            padding=15
        )
        card.pack(fill=X, expand=YES, pady=8, padx=(0, 10))

        header = ttk.Frame(card)
        header.pack(fill=X)

        ttk.Label(
            header,
            text=company.get("company_name", company.get("ticker", "Unknown")),
            font=("Segoe UI", 13, "bold")
        ).pack(side=LEFT)

        ttk.Label(
            header,
            text=company.get("ticker", ""),
            font=("Segoe UI", 11),
            bootstyle="secondary"
        ).pack(side=LEFT, padx=(10, 0))

        ttk.Label(
            header,
            text=signal,
            font=("Segoe UI", 10, "bold"),
            bootstyle=f"{signal_style}-inverse"
        ).pack(side=RIGHT)

        latest_quarter = company.get("latest_quarter") or "-"
        ttk.Label(
            card,
            text=f"Latest quarter: {latest_quarter}",
            font=("Segoe UI", 10),
            bootstyle="secondary"
        ).pack(anchor=W, pady=(5, 2))

        reason = company.get("signal_reason")
        if reason:
            ttk.Label(
                card,
                text=reason,
                font=("Segoe UI", 10),
                wraplength=700,
                justify=LEFT
            ).pack(anchor=W, pady=(0, 6))

        signal_summary = company.get("signal_summary", {})
        if signal_summary:
            summary_line = " • ".join(
                f"{key}: {self._format_metric_value(value)}"
                for key, value in signal_summary.items()
            )
            ttk.Label(
                card,
                text=f"Highlights: {summary_line}",
                font=("Segoe UI", 9, "italic"),
                bootstyle="info",
                wraplength=750,
                justify=LEFT
            ).pack(anchor=W, pady=(0, 6))

        metrics = company.get("metrics", {})
        metric_frame = ttk.Frame(card)
        metric_frame.pack(fill=X, pady=(4, 0))

        key_metrics = [
            ("Sales", "Sales"),
            ("Net Profit", "Net Profit"),
            ("EPS in Rs", "EPS"),
            ("Sales Growth(YoY) %", "Sales Growth (YoY)"),
            ("EPS Growth(YoY) %", "EPS Growth (YoY)"),
            ("OPM %", "OPM %"),
            ("Financing Margin %", "Financing Margin %")
        ]

        lines_rendered = 0
        for metric_key, label in key_metrics:
            metric_line = self._format_metric_line(
                label,
                metrics.get(metric_key, {}),
                quarters
            )
            if metric_line:
                ttk.Label(
                    metric_frame,
                    text=metric_line,
                    font=("Consolas", 9),
                    justify=LEFT
                ).pack(anchor=W)
                lines_rendered += 1

            if lines_rendered >= 6:
                break

        if lines_rendered == 0:
            ttk.Label(
                metric_frame,
                text="No metric data available.",
                font=("Segoe UI", 9),
                bootstyle="secondary"
            ).pack(anchor=W)

    def _render_view_signal_summary(self, overview: Dict[str, Any]):
        """Render the signal summary badges and lists."""
        for child in self.view_summary_container.winfo_children():
            child.destroy()

        companies = overview.get("companies", []) if overview else []
        if not companies:
            self.view_summary_header.config(text="No data loaded", bootstyle="secondary")
            ttk.Label(
                self.view_summary_container,
                text="Load a sector to see signal distribution.",
                font=("Segoe UI", 9),
                bootstyle="secondary",
                wraplength=200,
                justify=LEFT
            ).pack(anchor=W)
            return

        counts: Dict[str, int] = {}
        tickers_by_signal: Dict[str, List[str]] = {}

        for company in companies:
            signal = (company.get("signal") or "OTHER").upper()
            counts[signal] = counts.get(signal, 0) + 1
            tickers_by_signal.setdefault(signal, []).append(company.get("ticker", ""))

        total = sum(counts.values())
        self.view_summary_header.config(
            text=f"Total companies: {total}",
            bootstyle="info"
        )

        order = ["BUY", "HOLD", "SELL", "OTHER"]
        style_map = {
            "BUY": "success",
            "SELL": "danger",
            "HOLD": "info",
            "OTHER": "secondary"
        }

        for signal in order:
            count = counts.get(signal, 0)
            if count == 0 and signal != "OTHER":
                continue

            wrapper = ttk.Frame(
                self.view_summary_container,
                bootstyle=style_map.get(signal, "secondary"),
                padding=10
            )
            wrapper.pack(fill=X, pady=5)

            ttk.Label(
                wrapper,
                text=f"{signal} — {count}",
                font=("Segoe UI", 11, "bold"),
                bootstyle=f"{style_map.get(signal, 'secondary')}-inverse"
            ).pack(anchor=W)

            tickers = tickers_by_signal.get(signal, [])
            if tickers:
                ticker_text = ", ".join(tickers[:6])
                if len(tickers) > 6:
                    ticker_text += f", +{len(tickers) - 6} more"
                ttk.Label(
                    wrapper,
                    text=ticker_text,
                    font=("Segoe UI", 9),
                    wraplength=200,
                    justify=LEFT
                ).pack(anchor=W, pady=(2, 0))

    def setup_dashboard_tab(self):
        """Setup the dashboard tab for signal exploration and custom formulas"""
        dashboard_tab = ttk.Frame(self.notebook)
        self.notebook.add(dashboard_tab, text="  📊 Signals Dashboard  ")

        # Filter bar
        filter_frame = ttk.Labelframe(
            dashboard_tab,
            text="Filters",
            bootstyle="info",
            padding=15
        )
        filter_frame.pack(fill=X, padx=20, pady=(20, 10))

        ttk.Label(
            filter_frame,
            text="Sector:",
            font=("Segoe UI", 11, "bold")
        ).pack(side=LEFT)

        self.dashboard_sector_combo = SearchableCombobox(
            filter_frame,
            textvariable=self.dashboard_sector_var,
            font=("Segoe UI", 11),
            width=30
        )
        self.dashboard_sector_combo.pack(side=LEFT, padx=(8, 20))

        ttk.Label(
            filter_frame,
            text="Signal:",
            font=("Segoe UI", 11, "bold")
        ).pack(side=LEFT)

        self.dashboard_signal_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.dashboard_signal_var,
            values=["All Signals", "BUY", "HOLD", "SELL", "OTHER"],
            width=18,
            state="readonly"
        )
        self.dashboard_signal_combo.pack(side=LEFT, padx=(8, 20))
        self.dashboard_signal_combo.current(0)

        ttk.Label(
            filter_frame,
            text="Quarters:",
            font=("Segoe UI", 11, "bold")
        ).pack(side=LEFT)

        self.dashboard_quarter_spin = ttk.Spinbox(
            filter_frame,
            from_=1,
            to=20,
            increment=1,
            width=6,
            textvariable=self.dashboard_quarter_var,
            command=self._on_dashboard_quarter_change
        )
        self.dashboard_quarter_spin.pack(side=LEFT, padx=(8, 20))

        self.dashboard_scan_btn = ttk.Button(
            filter_frame,
            text="Scan Signals",
            bootstyle="primary-outline",
            width=16,
            command=self._run_signal_scan
        )
        self.dashboard_scan_btn.pack(side=LEFT)

        self.dashboard_status_label = ttk.Label(
            filter_frame,
            textvariable=self.dashboard_status_var,
            font=("Segoe UI", 10),
            bootstyle="secondary"
        )
        self.dashboard_status_label.pack(side=RIGHT)

        # Summary cards
        summary_frame = ttk.Frame(dashboard_tab)
        summary_frame.pack(fill=X, padx=20, pady=(0, 10))

        summary_specs = [
            ("BUY", "success"),
            ("HOLD", "info"),
            ("SELL", "danger"),
            ("OTHER", "secondary"),
            ("CUSTOM", "warning")
        ]

        for name, style in summary_specs:
            card = ttk.Frame(
                summary_frame,
                bootstyle=style,
                padding=10
            )
            card.pack(side=LEFT, padx=5, pady=5, fill=X, expand=YES)

            ttk.Label(
                card,
                text=name,
                font=("Segoe UI", 10, "bold"),
                bootstyle=f"{style}-inverse"
            ).pack(anchor=W)

            value_label = ttk.Label(
                card,
                text="0",
                font=("Segoe UI", 16, "bold")
            )
            value_label.pack(anchor=W)

            self.dashboard_summary_labels[name] = value_label

        # Results table
        table_frame = ttk.Frame(dashboard_tab)
        table_frame.pack(fill=BOTH, expand=YES, padx=20, pady=(5, 10))

        columns = ("company", "ticker", "sector", "signal", "latest_quarter", "details", "custom")
        self.dashboard_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=18,
            bootstyle="secondary"
        )
        for col, heading in zip(columns, ["Company", "Ticker", "Sector", "Signal", "Latest Quarter", "Summary / Reason", "Formula Result"]):
            self.dashboard_tree.heading(col, text=heading)

        self.dashboard_tree.column("company", width=200, anchor=W)
        self.dashboard_tree.column("ticker", width=90, anchor=W)
        self.dashboard_tree.column("sector", width=140, anchor=W)
        self.dashboard_tree.column("signal", width=80, anchor=CENTER)
        self.dashboard_tree.column("latest_quarter", width=110, anchor=CENTER)
        self.dashboard_tree.column("details", width=320, anchor=W)
        self.dashboard_tree.column("custom", width=120, anchor=W)

        tree_scrollbar = ttk.Scrollbar(
            table_frame,
            orient=VERTICAL,
            command=self.dashboard_tree.yview
        )
        self.dashboard_tree.configure(yscrollcommand=tree_scrollbar.set)

        self.dashboard_tree.pack(side=LEFT, fill=BOTH, expand=YES)
        tree_scrollbar.pack(side=RIGHT, fill=Y)

        # Custom formula panel
        formula_frame = ttk.Labelframe(
            dashboard_tab,
            text="Custom Formula Tester",
            bootstyle="primary",
            padding=15
        )
        formula_frame.pack(fill=BOTH, expand=YES, padx=20, pady=(0, 20))

        ttk.Label(
            formula_frame,
            text="Write a formula using available variables (e.g., sales_yoy_percent > 10 and eps_yoy_percent > 5)",
            font=("Segoe UI", 10),
            bootstyle="secondary",
            wraplength=800,
            justify=LEFT
        ).pack(anchor=W, pady=(0, 8))

        self.dashboard_formula_textbox = tk.Text(
            formula_frame,
            height=4,
            font=("Consolas", 10),
            wrap=tk.WORD
        )
        self.dashboard_formula_textbox.pack(fill=X, pady=(0, 10))

        mode_frame = ttk.Labelframe(
            formula_frame,
            text="Evaluation Mode",
            bootstyle="info",
            padding=10
        )
        mode_frame.pack(fill=X, pady=(0, 10))

        ttk.Radiobutton(
            mode_frame,
            text="Latest quarter only",
            value="latest_1",
            variable=self.dashboard_eval_mode,
            command=self._on_dashboard_mode_change
        ).pack(side=LEFT, padx=(0, 15))

        ttk.Radiobutton(
            mode_frame,
            text="Last N quarters",
            value="latest_n",
            variable=self.dashboard_eval_mode,
            command=self._on_dashboard_mode_change
        ).pack(side=LEFT, padx=(0, 15))

        ttk.Radiobutton(
            mode_frame,
            text="Custom quarters",
            value="custom",
            variable=self.dashboard_eval_mode,
            command=self._on_dashboard_mode_change
        ).pack(side=LEFT, padx=(0, 15))

        self.dashboard_select_quarters_btn = ttk.Button(
            mode_frame,
            text="Select Quarters",
            bootstyle="secondary-outline",
            command=self._open_custom_quarter_dialog
        )
        self.dashboard_select_quarters_btn.pack(side=LEFT)

        ttk.Label(
            formula_frame,
            textvariable=self.dashboard_custom_label_var,
            font=("Segoe UI", 9),
            bootstyle="secondary",
            wraplength=820,
            justify=LEFT
        ).pack(anchor=W, pady=(0, 8))

        ticker_frame = ttk.Frame(formula_frame)
        ticker_frame.pack(fill=X, pady=(0, 10))

        ttk.Label(
            ticker_frame,
            text="Restrict to tickers (comma separated, optional):",
            font=("Segoe UI", 10)
        ).pack(side=LEFT)

        self.dashboard_ticker_entry = ttk.Entry(
            ticker_frame,
            textvariable=self.dashboard_ticker_var,
            width=60
        )
        self.dashboard_ticker_entry.pack(side=LEFT, padx=(10, 0))

        control_frame = ttk.Frame(formula_frame)
        control_frame.pack(fill=X)

        self.dashboard_formula_btn = ttk.Button(
            control_frame,
            text="Apply Formula",
            bootstyle="success",
            width=18,
            command=self._apply_custom_formula
        )
        self.dashboard_formula_btn.pack(side=LEFT)

        ttk.Button(
            control_frame,
            text="Clear",
            bootstyle="warning-outline",
            command=lambda: self.dashboard_formula_textbox.delete("1.0", tk.END)
        ).pack(side=LEFT, padx=(10, 0))

        ttk.Button(
            control_frame,
            text="Sample Formula",
            bootstyle="info-outline",
            command=self._insert_sample_formula
        ).pack(side=LEFT, padx=(10, 0))

        self.dashboard_export_btn = ttk.Button(
            control_frame,
            text="Update Excel Signal Sheet",
            bootstyle="primary",
            command=self._export_dashboard_to_excel
        )
        self.dashboard_export_btn.pack(side=RIGHT)
        self.dashboard_export_btn.config(state="disabled")

        ttk.Label(
            formula_frame,
            text="Tip: Use the Sector Signals tab to explore available metrics and signals. The latest variables list is shown there.",
            font=("Segoe UI", 9),
            bootstyle="secondary",
            wraplength=820,
            justify=LEFT
        ).pack(anchor=W, pady=(10, 0))
        
        # Initialize dashboard state
        self._populate_dashboard_table([])
        self._update_dashboard_summary([], mode="signals")
        self._set_dashboard_status("Ready", "secondary")
        self._on_dashboard_mode_change()

    def _set_dashboard_status(self, message: str, style: str = "secondary"):
        """Update dashboard status label."""
        self.dashboard_status_var.set(message)
        self.dashboard_status_label.config(bootstyle=style)

    def _on_dashboard_mode_change(self):
        """Handle evaluation mode toggling for dashboard."""
        mode = self.dashboard_eval_mode.get()
        if mode == "latest_1":
            self.dashboard_quarter_spin.config(state="disabled")
            self.dashboard_select_quarters_btn.config(state="disabled")
            self.dashboard_quarter_var.set(1)
            self.dashboard_custom_label_var.set("Using latest quarter only.")
        elif mode == "latest_n":
            self.dashboard_quarter_spin.config(state="normal")
            self.dashboard_select_quarters_btn.config(state="disabled")
            current = self.dashboard_quarter_var.get()
            if current <= 0:
                self.dashboard_quarter_var.set(4)
            self.dashboard_custom_label_var.set(f"Using last {self.dashboard_quarter_var.get()} quarter(s).")
        else:
            self.dashboard_quarter_spin.config(state="disabled")
            self.dashboard_select_quarters_btn.config(state="normal")
            if self.dashboard_custom_quarters:
                self.dashboard_custom_label_var.set(
                    "Custom quarters: " + ", ".join(self.dashboard_custom_quarters)
                )
            else:
                self.dashboard_custom_label_var.set("No custom quarters selected.")
        self._set_dashboard_status("Evaluation mode updated", "info")

    def _on_dashboard_quarter_change(self):
        """Handle updates from the quarter spinbox."""
        try:
            value = int(self.dashboard_quarter_var.get())
        except (ValueError, tk.TclError):
            value = 4
            self.dashboard_quarter_var.set(value)

        value = max(1, min(value, 20))
        self.dashboard_quarter_var.set(value)

        if self.dashboard_eval_mode.get() == "latest_n":
            self.dashboard_custom_label_var.set(f"Using last {value} quarter(s).")
        self._set_dashboard_status("Quarter window updated", "info")

    def _open_custom_quarter_dialog(self):
        """Open dialog to choose custom quarters."""
        if self.dashboard_eval_mode.get() != "custom":
            self.dashboard_eval_mode.set("custom")
            self._on_dashboard_mode_change()

        sector_value = self.dashboard_sector_var.get()
        sector_filter = None if sector_value in ("", "All Sectors") else sector_value
        quarters = self.view_service.get_available_quarters(sector_filter)
        if not quarters:
            Messagebox.show_warning("No quarters available for selection.", "Warning")
            return

        quarters_sorted = list(reversed(quarters))

        dialog = tk.Toplevel(self.root)
        dialog.title("Select Quarters")
        dialog.geometry("320x400")
        dialog.transient(self.root)
        dialog.grab_set()

        ttk.Label(
            dialog,
            text="Select the quarters to evaluate:\n(Latest quarters listed first)",
            font=("Segoe UI", 10),
            wraplength=280
        ).pack(pady=10)

        listbox = tk.Listbox(
            dialog,
            selectmode=tk.MULTIPLE,
            font=("Segoe UI", 10)
        )
        listbox.pack(fill=BOTH, expand=YES, padx=15, pady=(0, 10))

        for idx, quarter in enumerate(quarters_sorted):
            listbox.insert(tk.END, quarter)
            if quarter in self.dashboard_custom_quarters:
                listbox.selection_set(idx)

        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=X, padx=15, pady=(0, 10))

        def on_confirm():
            selection = listbox.curselection()
            selected = [quarters_sorted[idx] for idx in selection]
            if not selected:
                Messagebox.show_warning("Select at least one quarter.", "Warning")
                return
            self.dashboard_custom_quarters = selected
            self.dashboard_custom_label_var.set(
                "Custom quarters: " + ", ".join(self.dashboard_custom_quarters)
            )
            self._set_dashboard_status(
                f"Selected {len(self.dashboard_custom_quarters)} custom quarter(s)",
                "info"
            )
            dialog.destroy()

        ttk.Button(
            button_frame,
            text="Apply",
            bootstyle="success",
            command=on_confirm
        ).pack(side=LEFT)

        ttk.Button(
            button_frame,
            text="Cancel",
            bootstyle="secondary",
            command=dialog.destroy
        ).pack(side=RIGHT)

    def _toggle_dashboard_buttons(self, enabled: bool):
        """Enable or disable dashboard action buttons."""
        state = "normal" if enabled else "disabled"
        if hasattr(self, "dashboard_scan_btn"):
            self.dashboard_scan_btn.config(state=state)
        if hasattr(self, "dashboard_formula_btn"):
            self.dashboard_formula_btn.config(state=state)
        if hasattr(self, "dashboard_export_btn"):
            self.dashboard_export_btn.config(state=state if self.dashboard_results else "disabled")

    def _run_signal_scan(self):
        """Trigger default signal scan."""
        if not self.available_sectors:
            Messagebox.show_warning("No sectors available to scan.", "Warning")
            return

        try:
            quarters = int(self.dashboard_quarter_var.get())
        except (ValueError, tk.TclError):
            quarters = 4
            self.dashboard_quarter_var.set(quarters)

        quarters = max(1, min(quarters, 20))
        self.dashboard_quarter_var.set(quarters)

        selected_sector = self.dashboard_sector_var.get()
        if selected_sector and selected_sector != "All Sectors":
            sectors = [selected_sector]
        else:
            sectors = list(self.available_sectors)

        if not sectors:
            Messagebox.show_warning("No sectors available to scan.", "Warning")
            return

        signal_filter = self.dashboard_signal_var.get()

        self._set_dashboard_status("Scanning signals...", "info")
        self._toggle_dashboard_buttons(False)

        thread = threading.Thread(
            target=self._run_signal_scan_async,
            args=(sectors, signal_filter, quarters),
            daemon=True
        )
        thread.start()

    def _run_signal_scan_async(self, sectors: List[str], signal_filter: str, quarters: int):
        """Background task to scan signals."""
        try:
            results: List[Dict[str, Any]] = []

            for sector in sectors:
                overview = self.view_service.get_sector_overview(
                    sector=sector,
                    quarters_limit=quarters,
                    include_signals=True
                )

                for company in overview.get("companies", []):
                    signal = (company.get("signal") or "OTHER").upper()
                    if signal_filter != "All Signals" and signal != signal_filter:
                        continue

                    results.append({
                        "company_name": company.get("company_name", company.get("ticker", "")),
                        "ticker": company.get("ticker", ""),
                        "sector": sector,
                        "signal": signal,
                        "latest_quarter": company.get("latest_quarter", ""),
                        "reason": company.get("signal_reason", ""),
                        "formula_result": "",
                        "mode": "signals"
                    })

            self.root.after(0, lambda: self._update_dashboard_results(results, mode="signals"))
        except Exception as exc:
            logger.error("Signal scan failed: %s", exc)
            self.root.after(0, lambda: self._handle_dashboard_error(exc))

    def _apply_custom_formula(self):
        """Evaluate a custom formula across sectors."""
        formula = self.dashboard_formula_textbox.get("1.0", tk.END).strip()
        if not formula:
            Messagebox.show_warning("Enter a formula to evaluate.", "Warning")
            return

        if not self.available_sectors:
            Messagebox.show_warning("No sectors available to evaluate.", "Warning")
            return

        try:
            quarters = int(self.dashboard_quarter_var.get())
        except (ValueError, tk.TclError):
            quarters = 4
            self.dashboard_quarter_var.set(quarters)

        quarters = max(1, min(quarters, 20))
        self.dashboard_quarter_var.set(quarters)

        selected_sector = self.dashboard_sector_var.get()
        sector_filter = None if selected_sector == "All Sectors" else selected_sector

        mode = self.dashboard_eval_mode.get()
        evaluation_mode = "latest_n"
        custom_quarters = None

        if mode == "latest_1":
            evaluation_mode = "latest_1"
            quarters = 1
        elif mode == "custom":
            if not self.dashboard_custom_quarters:
                Messagebox.show_warning("Select custom quarters before running the formula.", "Warning")
                self._open_custom_quarter_dialog()
                if not self.dashboard_custom_quarters:
                    return
            evaluation_mode = "custom"
            custom_quarters = list(self.dashboard_custom_quarters)

        ticker_text = self.dashboard_ticker_var.get().strip()
        tickers = None
        if ticker_text:
            tickers = [ticker.strip().upper() for ticker in ticker_text.split(",") if ticker.strip()]
            if not tickers:
                tickers = None

        self._set_dashboard_status("Evaluating formula...", "info")
        self._toggle_dashboard_buttons(False)

        thread = threading.Thread(
            target=self._apply_custom_formula_async,
            args=(formula, sector_filter, quarters, evaluation_mode, custom_quarters, tickers),
            daemon=True
        )
        thread.start()

    def _apply_custom_formula_async(
        self,
        formula: str,
        sector: Optional[str],
        quarters: int,
        evaluation_mode: str,
        custom_quarters: Optional[List[str]],
        tickers: Optional[List[str]],
    ):
        """Background evaluation of custom formula."""
        try:
            data = self.view_service.evaluate_custom_formula(
                formula=formula,
                sector=sector,
                quarters_limit=quarters,
                evaluation_mode=evaluation_mode,
                custom_quarters=custom_quarters,
                tickers=tickers
            )

            results: List[Dict[str, Any]] = []
            for item in data.get("results", []):
                variables = item.get("variables", {})
                var_preview_items = list(variables.items())[:4]
                var_preview = ", ".join(
                    f"{key}={self._format_metric_value(value)}"
                    for key, value in var_preview_items
                )

                passed = bool(item.get("passed", False))
                results.append({
                    "company_name": item.get("company_name", item.get("ticker", "")),
                    "ticker": item.get("ticker", ""),
                    "sector": item.get("sector", sector or ""),
                    "signal": "PASS" if passed else "FAIL",
                    "latest_quarter": item.get("latest_quarter", ""),
                    "reason": var_preview if var_preview else "No variables available",
                    "formula_result": "PASS" if passed else "FAIL",
                    "mode": "custom",
                    "passed": passed
                })

            self.root.after(0, lambda: self._update_dashboard_results(results, mode="custom", formula=formula))
        except Exception as exc:
            logger.error("Custom formula evaluation failed: %s", exc)
            self.root.after(0, lambda: self._handle_dashboard_error(exc))

    def _update_dashboard_results(self, results: List[Dict[str, Any]], mode: str = "signals", formula: Optional[str] = None):
        """Update dashboard table and summary with new results."""
        self.dashboard_results = results
        self._populate_dashboard_table(results)
        self._update_dashboard_summary(results, mode)
        self._toggle_dashboard_buttons(True)
        if hasattr(self, "dashboard_export_btn"):
            self.dashboard_export_btn.config(state="normal" if results else "disabled")

        total = len(results)
        if mode == "signals":
            self._set_dashboard_status(f"Signal scan complete — {total} companies", "success" if total else "warning")
            self.log_message(f"[DASHBOARD] Signal scan completed with {total} results")
        else:
            passes = sum(1 for item in results if item.get("formula_result") == "PASS")
            fail = total - passes
            self._set_dashboard_status(f"Formula evaluated — {passes} pass, {fail} fail", "success" if passes else "warning")
            self.log_message(f"[DASHBOARD] Custom formula evaluated ({passes} pass / {total} total)")

    def _populate_dashboard_table(self, results: List[Dict[str, Any]]):
        """Populate the dashboard treeview with results."""
        if not hasattr(self, "dashboard_tree"):
            return

        for item in self.dashboard_tree.get_children():
            self.dashboard_tree.delete(item)

        for entry in results:
            self.dashboard_tree.insert(
                "",
                "end",
                values=(
                    entry.get("company_name", ""),
                    entry.get("ticker", ""),
                    entry.get("sector", ""),
                    entry.get("signal", ""),
                    entry.get("latest_quarter", ""),
                    entry.get("reason", ""),
                    entry.get("formula_result", "")
                )
            )

    def _update_dashboard_summary(self, results: List[Dict[str, Any]], mode: str):
        """Update summary cards based on results."""
        summary_values = {
            "BUY": 0,
            "HOLD": 0,
            "SELL": 0,
            "OTHER": 0
        }
        custom_total = 0
        custom_pass = 0

        for entry in results:
            signal = (entry.get("signal") or "OTHER").upper()
            if signal in summary_values:
                summary_values[signal] += 1
            else:
                summary_values["OTHER"] += 1

            if entry.get("mode") == "custom":
                custom_total += 1
                if entry.get("formula_result") == "PASS":
                    custom_pass += 1

        for key in summary_values:
            label = self.dashboard_summary_labels.get(key)
            if label:
                label.config(text=str(summary_values[key]))

        custom_label = self.dashboard_summary_labels.get("CUSTOM")
        if custom_label:
            if custom_total:
                custom_label.config(text=f"{custom_pass}/{custom_total}")
            else:
                custom_label.config(text="0")

    def _handle_dashboard_error(self, error: Exception):
        """Handle errors during dashboard operations."""
        self._toggle_dashboard_buttons(True)
        self._set_dashboard_status("Error encountered. Check logs for details.", "danger")
        self.log_message(f"[ERROR] Dashboard operation failed: {error}", level="ERROR")
        Messagebox.show_error(f"Dashboard operation failed:\n{error}", "Error")

    def _insert_sample_formula(self):
        """Insert a sample formula into the textbox."""
        sample = "sales_yoy_percent > 10 and eps_yoy_percent > 5"
        self.dashboard_formula_textbox.delete("1.0", tk.END)
        self.dashboard_formula_textbox.insert("1.0", sample)
        self._set_dashboard_status("Sample formula inserted", "info")

    def _export_dashboard_to_excel(self):
        """Trigger export of dashboard results to Excel."""
        if not self.dashboard_results:
            Messagebox.show_warning("Run a scan or formula before exporting to Excel.", "Warning")
            return

        self._set_dashboard_status("Exporting results to Excel...", "info")
        self._toggle_dashboard_buttons(False)

        formula_text = self.dashboard_formula_textbox.get("1.0", tk.END).strip()
        tickers_text = self.dashboard_ticker_var.get().strip()
        tickers = [t.strip().upper() for t in tickers_text.split(",") if t.strip()] if tickers_text else []

        metadata = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "sector_filter": self.dashboard_sector_var.get() or "All Sectors",
            "signal_filter": self.dashboard_signal_var.get() or "All Signals",
            "evaluation_mode": self.dashboard_eval_mode.get(),
            "quarters": self.dashboard_quarter_var.get(),
            "custom_quarters": list(self.dashboard_custom_quarters),
            "formula": formula_text,
            "tickers": tickers,
            "result_mode": self.dashboard_results[0].get("mode", "signals") if self.dashboard_results else "signals",
        }

        thread = threading.Thread(
            target=self._export_dashboard_to_excel_async,
            args=(metadata,),
            daemon=True
        )
        thread.start()

    def _export_dashboard_to_excel_async(self, metadata: Dict[str, Any]):
        """Background export to Excel."""
        try:
            export_info = self.view_service.export_dashboard_results_to_excel(
                self.dashboard_results,
                metadata
            )
            self.root.after(0, lambda: self._on_dashboard_export_success(export_info))
        except Exception as exc:
            logger.error("Dashboard export failed: %s", exc)
            self.root.after(0, lambda: self._handle_dashboard_error(exc))

    def _on_dashboard_export_success(self, export_info: Dict[str, Any]):
        """Handle successful export to Excel."""
        self._toggle_dashboard_buttons(True)
        workbook = export_info.get("workbook", "Excel workbook")
        sheet = export_info.get("sheet", "ALL SIGNALS")
        rows = export_info.get("rows_written", 0)
        self._set_dashboard_status(f"Excel sheet updated ({rows} rows)", "success")
        self.log_message(f"[EXPORT] Updated {sheet} in {workbook} with {rows} rows")
        Messagebox.show_info(
            f"Updated '{sheet}' in Excel ({rows} rows written).\nWorkbook: {workbook}",
            "Export Complete"
        )

    def _format_metric_line(self, label: str, metric_values: Dict[str, Any], quarters: List[str], limit: int = 4) -> Optional[str]:
        """Format a metric dictionary into a displayable string."""
        if not metric_values:
            return None

        display_quarters = quarters[-limit:] if quarters else list(metric_values.keys())[-limit:]
        if not display_quarters:
            return None

        parts = []
        for quarter in reversed(display_quarters):
            if quarter in metric_values and metric_values[quarter] is not None:
                parts.append(f"{quarter}: {self._format_metric_value(metric_values[quarter])}")

        if not parts:
            return None

        return f"{label}: " + " | ".join(parts)

    def _format_metric_value(self, value: Any) -> str:
        """Format metric values for display in the UI."""
        try:
            if value is None:
                return "-"
            if isinstance(value, (int, float)):
                if abs(value) >= 1_000_000:
                    return f"{value / 1_000_000:.1f}M"
                if abs(value) >= 1_000:
                    return f"{value / 1_000:.1f}k"
                return f"{value:.2f}"
            return str(value)
        except Exception:
            return str(value)

    def _on_view_canvas_configure(self, event):
        """Update canvas scrollregion when inner frame resizes."""
        self.view_cards_canvas.configure(scrollregion=self.view_cards_canvas.bbox("all"))

    def _sync_view_canvas_width(self, event):
        """Ensure the inner frame matches the canvas width."""
        if self.view_cards_window is not None:
            self.view_cards_canvas.itemconfigure(self.view_cards_window, width=event.width)

    def _on_view_mousewheel(self, event):
        """Scroll the company cards with mouse wheel."""
        if event is None:
            return
        delta = -1 * (event.delta // 120)
        self.view_cards_canvas.yview_scroll(delta, "units")
    
    def setup_signals_tab(self):
        """Setup modern custom signals management tab"""
        signals_tab = ttk.Frame(self.notebook)
        self.notebook.add(signals_tab, text="  ⚡ Custom Signals  ")
        
        # Main container with paned window
        paned = ttk.Panedwindow(signals_tab, orient=HORIZONTAL)
        paned.pack(fill=BOTH, expand=YES, padx=20, pady=20)
        
        # ===== LEFT PANEL: Signal List =====
        left_panel = ttk.Frame(paned)
        paned.add(left_panel, weight=1)
        
        # Header
        list_header = ttk.Frame(left_panel)
        list_header.pack(fill=X, pady=(0, 10))
        
        ttk.Label(
            list_header,
            text="Signal Types",
            font=("Segoe UI", 14, "bold")
        ).pack(side=LEFT)
        
        ttk.Button(
            list_header,
            text="➕ New",
            command=self.add_new_signal,
            bootstyle="success",
            width=8
        ).pack(side=RIGHT, padx=2)
        
        # Signal list with checkboxes
        list_frame = ttk.Labelframe(
            left_panel,
            text="Available Signals (Click to Edit)",
            padding=10
        )
        list_frame.pack(fill=BOTH, expand=YES)
        
        # Scrollable frame for signals
        self.signal_canvas = tk.Canvas(list_frame, highlightthickness=0)
        signal_scrollbar = ttk.Scrollbar(
            list_frame,
            orient=VERTICAL,
            command=self.signal_canvas.yview
        )
        self.signal_list_frame = ttk.Frame(self.signal_canvas)
        
        self.signal_canvas.configure(yscrollcommand=signal_scrollbar.set)
        signal_scrollbar.pack(side=RIGHT, fill=Y)
        self.signal_canvas.pack(side=LEFT, fill=BOTH, expand=YES)
        
        self.signal_canvas.create_window(
            (0, 0),
            window=self.signal_list_frame,
            anchor=NW
        )
        self.signal_list_frame.bind(
            "<Configure>",
            lambda e: self.signal_canvas.configure(
                scrollregion=self.signal_canvas.bbox("all")
            )
        )
        
        # ===== RIGHT PANEL: Signal Editor =====
        right_panel = ttk.Frame(paned)
        paned.add(right_panel, weight=2)
        
        # Editor header
        editor_header = ttk.Frame(right_panel)
        editor_header.pack(fill=X, pady=(0, 15))
        
        ttk.Label(
            editor_header,
            text="Signal Editor",
            font=("Segoe UI", 14, "bold")
        ).pack(side=LEFT)
        
        self.signal_name_label = ttk.Label(
            editor_header,
            text="(No signal selected)",
            font=("Segoe UI", 11),
            bootstyle="secondary"
        )
        self.signal_name_label.pack(side=LEFT, padx=15)
        
        # Editor content
        editor_content = ttk.Frame(right_panel)
        editor_content.pack(fill=BOTH, expand=YES)
        
        # Signal name
        name_frame = ttk.Labelframe(
            editor_content,
            text="Signal Name",
            padding=10
        )
        name_frame.pack(fill=X, pady=(0, 10))
        
        self.signal_name_entry = ttk.Entry(
            name_frame,
            font=("Segoe UI", 11),
            bootstyle="primary"
        )
        self.signal_name_entry.pack(fill=X)
        
        # Formula section
        formula_frame = ttk.Labelframe(
            editor_content,
            text="Formula",
            padding=10
        )
        formula_frame.pack(fill=BOTH, expand=YES, pady=(0, 10))
        
        # Variables reference (collapsible)
        vars_frame = ttk.Frame(formula_frame)
        vars_frame.pack(fill=X, pady=(0, 10))
        
        vars_btn = ttk.Button(
            vars_frame,
            text="📖 Show Available Variables",
            command=self.toggle_variables,
            bootstyle="info-link"
        )
        vars_btn.pack(anchor=W)
        
        self.vars_text = tk.Text(
            formula_frame,
            height=4,
            font=("Consolas", 9),
            wrap=tk.WORD,
            bg="#f8f9fa",
            fg="#495057"
        )
        self.vars_text.pack(fill=X, pady=(0, 10))
        self.vars_text.insert("1.0", 
            "sales_yoy, eps_yoy, sales_qoq, eps_qoq, opm, opm_yoy, opm_qoq\n"
            "net_profit, net_profit_yoy, net_profit_qoq, eps, sales, operating_profit\n"
            "Operators: >, <, >=, <=, ==, !=, and, or, not, +, -, *, /, %, **\n"
            "Example: sales_yoy > 15 and eps_yoy > 10 and opm > 12"
        )
        self.vars_text.config(state="disabled")
        self.vars_text.pack_forget()  # Hide initially
        
        # Formula editor
        self.formula_text = scrolledtext.ScrolledText(
            formula_frame,
            height=6,
            font=("Consolas", 11),
            wrap=tk.WORD
        )
        self.formula_text.pack(fill=BOTH, expand=YES)
        
        # Test button
        test_btn = ttk.Button(
            formula_frame,
            text="🧪 Test Formula",
            command=self.test_formula,
            bootstyle="warning"
        )
        test_btn.pack(anchor=E, pady=(5, 0))
        
        # Description
        desc_frame = ttk.Labelframe(
            editor_content,
            text="Description",
            padding=10
        )
        desc_frame.pack(fill=X, pady=(0, 10))
        
        self.description_text = tk.Text(
            desc_frame,
            height=3,
            font=("Segoe UI", 10),
            wrap=tk.WORD
        )
        self.description_text.pack(fill=X)
        
        # Settings row
        settings_frame = ttk.Frame(editor_content)
        settings_frame.pack(fill=X, pady=(0, 15))
        
        # Priority
        priority_frame = ttk.Frame(settings_frame)
        priority_frame.pack(side=LEFT, padx=(0, 20))
        
        ttk.Label(
            priority_frame,
            text="Priority:",
            font=("Segoe UI", 10)
        ).pack(side=LEFT, padx=(0, 5))
        
        self.priority_spin = ttk.Spinbox(
            priority_frame,
            from_=0,
            to=999,
            width=8,
            bootstyle="primary"
        )
        self.priority_spin.pack(side=LEFT)
        self.priority_spin.set(999)
        
        ToolTip(self.priority_spin, text="Lower = Higher priority")
        
        # Color
        color_frame = ttk.Frame(settings_frame)
        color_frame.pack(side=LEFT, padx=(0, 20))
        
        ttk.Label(
            color_frame,
            text="Color:",
            font=("Segoe UI", 10)
        ).pack(side=LEFT, padx=(0, 5))
        
        self.color_entry = ttk.Entry(
            color_frame,
            width=10,
            bootstyle="primary"
        )
        self.color_entry.pack(side=LEFT)
        self.color_entry.insert(0, "#000000")
        
        # Enabled checkbox
        self.enabled_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            settings_frame,
            text="Enabled",
            variable=self.enabled_var,
            bootstyle="success-round-toggle"
        ).pack(side=LEFT)
        
        # Action buttons
        action_frame = ttk.Frame(editor_content)
        action_frame.pack(fill=X)
        
        ttk.Button(
            action_frame,
            text="💾 Save Signal",
            command=self.save_signal,
            bootstyle="success",
            width=15
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            action_frame,
            text="🗑️ Delete",
            command=self.delete_signal,
            bootstyle="danger",
            width=15
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            action_frame,
            text="📋 Duplicate",
            command=self.duplicate_signal,
            bootstyle="info",
            width=15
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            action_frame,
            text="🔄 Reset",
            command=self.reset_signal_editor,
            bootstyle="secondary",
            width=15
        ).pack(side=LEFT, padx=5)
    
    def setup_settings_tab(self):
        """Setup settings tab with nested sections"""
        settings_tab = ttk.Frame(self.notebook)
        self.notebook.add(settings_tab, text="  ⚙️ Settings  ")
        
        # Create nested notebook for settings sections
        settings_notebook = ttk.Notebook(settings_tab, bootstyle="secondary")
        settings_notebook.pack(fill=BOTH, expand=YES, padx=10, pady=10)
        
        # Section 1: Sector Mapping
        self.setup_sector_mapping_section(settings_notebook)
        
        # Section 2: Formulas Management (legacy - for BUY/SELL/HOLD/OTHER)
        self.setup_formulas_section(settings_notebook)
        
        # Section 3: Sectors Management
        self.setup_sectors_section(settings_notebook)
        
        # Section 4: Visible Metrics
        self.setup_visible_metrics_section(settings_notebook)
        
        # Section 5: Signal Settings
        self.setup_signal_settings_section(settings_notebook)
        
        # Section 6: Sector Signal Config (NEW - Advanced)
        self.setup_sector_signal_config_section(settings_notebook)
    
    def setup_sector_mapping_section(self, parent):
        """Setup Sector Mapping section"""
        sector_mapping_tab = ttk.Frame(parent)
        parent.add(sector_mapping_tab, text="Sector Mapping")
        
        container = ttk.Frame(sector_mapping_tab)
        container.pack(fill=BOTH, expand=YES, padx=15, pady=15)
        
        # Header
        ttk.Label(
            container,
            text="Sector Mapping: Screener.in ↔ Workbook Sheets",
            font=("Segoe UI", 14, "bold")
        ).pack(anchor=W, pady=(0, 5))
        
        ttk.Label(
            container,
            text="Map Screener.in sector names to your Excel workbook sheet names",
            font=("Segoe UI", 10),
            bootstyle="secondary"
        ).pack(anchor=W, pady=(0, 15))
        
        # Mapping list frame
        list_frame = ttk.Labelframe(container, text="Current Mappings", padding=10)
        list_frame.pack(fill=BOTH, expand=YES, pady=(0, 10))
        
        # Treeview for mappings
        columns = ("Screener Sector", "Workbook Sheet")
        self.mapping_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=12)
        self.mapping_tree.heading("Screener Sector", text="Screener.in Sector")
        self.mapping_tree.heading("Workbook Sheet", text="Workbook Sheet")
        self.mapping_tree.column("Screener Sector", width=300)
        self.mapping_tree.column("Workbook Sheet", width=300)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.mapping_tree.yview)
        self.mapping_tree.configure(yscrollcommand=scrollbar.set)
        
        self.mapping_tree.pack(side=LEFT, fill=BOTH, expand=YES)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        # Buttons frame
        buttons_frame = ttk.Frame(container)
        buttons_frame.pack(fill=X, pady=5)
        
        ttk.Button(
            buttons_frame,
            text="➕ Add Mapping",
            command=self.add_sector_mapping,
            bootstyle="success"
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            buttons_frame,
            text="✏️ Edit Mapping",
            command=self.edit_sector_mapping,
            bootstyle="info"
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            buttons_frame,
            text="🗑️ Delete Mapping",
            command=self.delete_sector_mapping,
            bootstyle="danger"
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            buttons_frame,
            text="🔄 Refresh",
            command=self.refresh_sector_mappings,
            bootstyle="secondary"
        ).pack(side=LEFT, padx=5)
        
        # Load mappings
        self.refresh_sector_mappings()
    
    def setup_formulas_section(self, parent):
        """Setup legacy formulas section for BUY/SELL/HOLD/OTHER"""
        formulas_tab = ttk.Frame(parent)
        parent.add(formulas_tab, text="Legacy Formulas")
        
        container = ttk.Frame(formulas_tab)
        container.pack(fill=BOTH, expand=YES, padx=15, pady=15)
        
        # Header
        ttk.Label(
            container,
            text="Legacy Signal Generation Formulas",
            font=("Segoe UI", 14, "bold")
        ).pack(anchor=W, pady=(0, 5))
        
        ttk.Label(
            container,
            text="Edit formulas for BUY/SELL/HOLD/OTHER signals (use Custom Signals tab for more control)",
            font=("Segoe UI", 10),
            bootstyle="secondary"
        ).pack(anchor=W, pady=(0, 15))
        
        # Formula selection
        selection_frame = ttk.Labelframe(container, text="Select Signal Type", padding=10)
        selection_frame.pack(fill=X, pady=(0, 10))
        
        ttk.Label(selection_frame, text="Signal Type:", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky=W, padx=5, pady=5)
        self.formula_signal_var = tk.StringVar(value="BUY")
        formula_combo = SearchableCombobox(
            selection_frame,
            textvariable=self.formula_signal_var,
            values=["BUY", "SELL", "HOLD", "OTHER"],
            width=20
        )
        formula_combo.grid(row=0, column=1, padx=5, pady=5)
        formula_combo.bind("<<ComboboxSelected>>", lambda e: self.load_formula_for_signal())
        
        # Formula editor
        editor_frame = ttk.Labelframe(container, text="Formula", padding=10)
        editor_frame.pack(fill=BOTH, expand=YES, pady=(0, 10))
        
        ttk.Label(editor_frame, text="Condition:", font=("Segoe UI", 10, "bold")).pack(anchor=W, pady=(0, 5))
        self.formula_condition_text = scrolledtext.ScrolledText(editor_frame, height=5, font=("Consolas", 10))
        self.formula_condition_text.pack(fill=BOTH, expand=YES, pady=(0, 10))
        
        ttk.Label(editor_frame, text="Description:", font=("Segoe UI", 10, "bold")).pack(anchor=W, pady=(0, 5))
        self.formula_description_text = scrolledtext.ScrolledText(editor_frame, height=3, font=("Segoe UI", 10))
        self.formula_description_text.pack(fill=BOTH, expand=YES)
        
        # Buttons
        buttons_frame = ttk.Frame(container)
        buttons_frame.pack(fill=X)
        
        ttk.Button(
            buttons_frame,
            text="💾 Save Formula",
            command=self.save_formula,
            bootstyle="success"
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            buttons_frame,
            text="🔄 Reset to Default",
            command=self.reset_formula_to_default,
            bootstyle="warning"
        ).pack(side=LEFT, padx=5)
        
        # Load initial formula
        self.load_formula_for_signal()
    
    def setup_sectors_section(self, parent):
        """Setup Sectors Management section"""
        sectors_tab = ttk.Frame(parent)
        parent.add(sectors_tab, text="Sectors Management")
        
        container = ttk.Frame(sectors_tab)
        container.pack(fill=BOTH, expand=YES, padx=15, pady=15)
        
        # Header
        ttk.Label(
            container,
            text="Sectors Management",
            font=("Segoe UI", 14, "bold")
        ).pack(anchor=W, pady=(0, 5))
        
        ttk.Label(
            container,
            text="View and manage all sectors with company counts",
            font=("Segoe UI", 10),
            bootstyle="secondary"
        ).pack(anchor=W, pady=(0, 15))
        
        # Sectors list
        sectors_list_frame = ttk.Labelframe(container, text="Sectors", padding=10)
        sectors_list_frame.pack(fill=BOTH, expand=YES, pady=(0, 10))
        
        # Treeview for sectors
        sector_columns = ("Sector Name", "Companies", "Sheet Name")
        self.sectors_tree = ttk.Treeview(sectors_list_frame, columns=sector_columns, show="headings", height=12)
        self.sectors_tree.heading("Sector Name", text="Sector Name")
        self.sectors_tree.heading("Companies", text="Companies")
        self.sectors_tree.heading("Sheet Name", text="Sheet Name")
        self.sectors_tree.column("Sector Name", width=250)
        self.sectors_tree.column("Companies", width=100)
        self.sectors_tree.column("Sheet Name", width=250)
        
        # Scrollbar
        sector_scrollbar = ttk.Scrollbar(sectors_list_frame, orient=tk.VERTICAL, command=self.sectors_tree.yview)
        self.sectors_tree.configure(yscrollcommand=sector_scrollbar.set)
        
        self.sectors_tree.pack(side=LEFT, fill=BOTH, expand=YES)
        sector_scrollbar.pack(side=RIGHT, fill=Y)
        
        # Buttons
        sectors_buttons_frame = ttk.Frame(container)
        sectors_buttons_frame.pack(fill=X)
        
        ttk.Button(
            sectors_buttons_frame,
            text="🔄 Refresh",
            command=self.refresh_sectors_list,
            bootstyle="secondary"
        ).pack(side=LEFT, padx=5)
        
        # Load sectors
        self.refresh_sectors_list()
    
    def setup_visible_metrics_section(self, parent):
        """Setup Visible Metrics section"""
        metrics_tab = ttk.Frame(parent)
        parent.add(metrics_tab, text="Visible Metrics")
        
        container = ttk.Frame(metrics_tab)
        container.pack(fill=BOTH, expand=YES, padx=15, pady=15)
        
        # Header
        ttk.Label(
            container,
            text="Configure Visible Metrics",
            font=("Segoe UI", 14, "bold")
        ).pack(anchor=W, pady=(0, 5))
        
        ttk.Label(
            container,
            text="Select which metrics to display in Excel sector sheets",
            font=("Segoe UI", 10),
            bootstyle="secondary"
        ).pack(anchor=W, pady=(0, 15))
        
        # Info box
        info_frame = ttk.Frame(container, bootstyle="info")
        info_frame.pack(fill=X, pady=(0, 15))
        ttk.Label(
            info_frame,
            text="Note: By default, only key metrics are shown. Uncheck metrics to hide them from Excel sheets.",
            font=("Segoe UI", 9),
            bootstyle="info",
            wraplength=700
        ).pack(padx=10, pady=10)
        
        # Metrics list with checkboxes
        metrics_list_frame = ttk.Labelframe(container, text="Metrics Visibility", padding=10)
        metrics_list_frame.pack(fill=BOTH, expand=YES, pady=(0, 10))
        
        # Scrollable frame
        metrics_canvas = tk.Canvas(metrics_list_frame, height=350)
        metrics_scrollbar = ttk.Scrollbar(metrics_list_frame, orient=VERTICAL, command=metrics_canvas.yview)
        scrollable_frame = ttk.Frame(metrics_canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: metrics_canvas.configure(scrollregion=metrics_canvas.bbox("all"))
        )
        
        metrics_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        metrics_canvas.configure(yscrollcommand=metrics_scrollbar.set)
        
        metrics_canvas.pack(side=LEFT, fill=BOTH, expand=YES)
        metrics_scrollbar.pack(side=RIGHT, fill=Y)
        
        # Load metrics and create checkboxes
        self.metrics_checkboxes = {}
        all_metrics = self.settings_manager.get_all_metrics()
        visible_metrics_dict = self.settings_manager.load_visible_metrics()
        
        for metric in all_metrics:
            is_visible = visible_metrics_dict.get(metric, False)
            var = tk.BooleanVar(value=is_visible)
            
            metric_frame = ttk.Frame(scrollable_frame)
            metric_frame.pack(fill=X, pady=2, padx=5)
            
            chk = ttk.Checkbutton(
                metric_frame,
                text=metric,
                variable=var,
                bootstyle="success-round-toggle"
            )
            chk.pack(side=LEFT, padx=5, pady=5)
            
            self.metrics_checkboxes[metric] = var
        
        # Buttons
        buttons_frame = ttk.Frame(container)
        buttons_frame.pack(fill=X, pady=(10, 0))
        
        ttk.Button(
            buttons_frame,
            text="Save Metrics Configuration",
            command=self.save_metrics_configuration,
            bootstyle="success"
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            buttons_frame,
            text="Select All",
            command=self.select_all_metrics,
            bootstyle="secondary"
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            buttons_frame,
            text="Deselect All",
            command=self.deselect_all_metrics,
            bootstyle="secondary"
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            buttons_frame,
            text="Reset to Defaults",
            command=self.reset_metrics_to_default,
            bootstyle="warning"
        ).pack(side=LEFT, padx=5)
    
    def save_metrics_configuration(self):
        """Save metrics visibility configuration"""
        visible_metrics = {}
        for metric, var in self.metrics_checkboxes.items():
            visible_metrics[metric] = var.get()
        
        if self.settings_manager.save_visible_metrics(visible_metrics):
            visible_count = sum(1 for v in visible_metrics.values() if v)
            Messagebox.show_info(
                f"Metrics configuration saved!\n\n{visible_count} of {len(visible_metrics)} metrics will be shown in Excel.",
                "Success"
            )
            self.log_message(f"[SAVED] Metrics configuration updated - {visible_count}/{len(visible_metrics)} metrics visible")
        else:
            Messagebox.show_error("Failed to save metrics configuration", "Error")
    
    def select_all_metrics(self):
        """Select all metrics"""
        for var in self.metrics_checkboxes.values():
            var.set(True)
    
    def deselect_all_metrics(self):
        """Deselect all metrics"""
        for var in self.metrics_checkboxes.values():
            var.set(False)
    
    def reset_metrics_to_default(self):
        """Reset metrics to default configuration"""
        if Messagebox.okcancel(
            message="Reset to default metrics?\n\nThis will show only:\n- Sales Growth (YoY/QoQ)\n- EPS (in Rs.)\n- EPS Growth (YoY/QoQ)",
            title="Confirm Reset"
        ):
            default_metrics = {
                "Sales": False,
                "Sales Growth(YoY) %": True,
                "Sales Growth(QoQ) %": True,
                "Expenses": False,
                "Operating Profit": False,
                "OPM %": False,
                "Financing Profit": False,
                "Financing Margin %": False,
                "Other Income": False,
                "Interest": False,
                "Depreciation": False,
                "Profit before tax": False,
                "Tax %": False,
                "Net Profit": False,
                "EPS in Rs": True,
                "EPS Growth(YoY) %": True,
                "EPS Growth(QoQ) %": True,
                "Gross NPA %": False
            }
            
            # Update checkboxes
            for metric, is_visible in default_metrics.items():
                if metric in self.metrics_checkboxes:
                    self.metrics_checkboxes[metric].set(is_visible)
            
            # Save
            if self.settings_manager.save_visible_metrics(default_metrics):
                Messagebox.show_info("Metrics reset to defaults!", "Success")
                self.log_message("[RESET] Metrics configuration reset to defaults")
    
    def setup_signal_settings_section(self, parent):
        """Setup Signal Evaluation Settings section"""
        signal_settings_tab = ttk.Frame(parent)
        parent.add(signal_settings_tab, text="Signal Settings")
        
        container = ttk.Frame(signal_settings_tab)
        container.pack(fill=BOTH, expand=YES, padx=15, pady=15)
        
        # Header
        ttk.Label(
            container,
            text="Signal Evaluation Settings",
            font=("Segoe UI", 14, "bold")
        ).pack(anchor=W, pady=(0, 5))
        
        ttk.Label(
            container,
            text="Configure how signals are evaluated in the ALL SIGNALS sheet",
            font=("Segoe UI", 10),
            bootstyle="secondary"
        ).pack(anchor=W, pady=(0, 15))
        
        # Settings frame
        settings_frame = ttk.Labelframe(container, text="Evaluation Parameters", padding=15)
        settings_frame.pack(fill=X, pady=(0, 15))
        
        # Quarters to evaluate
        quarters_frame = ttk.Frame(settings_frame)
        quarters_frame.pack(fill=X, pady=10)
        
        ttk.Label(
            quarters_frame,
            text="Quarters to Evaluate:",
            font=("Segoe UI", 10, "bold")
        ).pack(side=LEFT, padx=(0, 10))
        
        self.quarters_var = tk.IntVar(value=self.settings_manager.get_quarters_to_evaluate())
        quarters_spinbox = ttk.Spinbox(
            quarters_frame,
            from_=1,
            to=8,
            textvariable=self.quarters_var,
            width=10
        )
        quarters_spinbox.pack(side=LEFT, padx=5)
        
        ttk.Label(
            quarters_frame,
            text="(Use data from last N quarters for signal evaluation)",
            font=("Segoe UI", 9),
            bootstyle="secondary"
        ).pack(side=LEFT, padx=10)
        
        # Info boxes
        info_frame1 = ttk.Frame(container, bootstyle="info")
        info_frame1.pack(fill=X, pady=(0, 10))
        ttk.Label(
            info_frame1,
            text="How Signals Work: The system evaluates each company's financial metrics against your custom formulas (configured in Formulas Management tab). Companies are assigned BUY/SELL/HOLD/OTHER signals based on which formula matches first.",
            font=("Segoe UI", 9),
            bootstyle="info",
            wraplength=700
        ).pack(padx=10, pady=10)
        
        info_frame2 = ttk.Frame(container, bootstyle="warning")
        info_frame2.pack(fill=X, pady=(0, 10))
        ttk.Label(
            info_frame2,
            text="Note: Signals are recalculated whenever you update a sector sheet. The ALL SIGNALS sheet shows the latest evaluation for all companies in your database.",
            font=("Segoe UI", 9),
            bootstyle="warning",
            wraplength=700
        ).pack(padx=10, pady=10)
        
        # Example formulas
        example_frame = ttk.Labelframe(container, text="Example Signal Formulas", padding=15)
        example_frame.pack(fill=BOTH, expand=YES, pady=(0, 15))
        
        # Generate examples with dynamic variables from database
        variables = self.get_available_variables()
        var_list = [var_name for _, var_name in variables[:10]]  # First 10 variables
        
        examples_text = """
BUY Signal Example:
  Formula: sales_yoy_percent > 15 and eps_yoy_percent > 10
  Meaning: Company shows strong growth (Sales >15%, EPS >10%)

SELL Signal Example:
  Formula: sales_yoy_percent < 0 or eps_yoy_percent < 0
  Meaning: Company has negative growth

HOLD Signal Example:
  Formula: sales_yoy_percent > 0 and sales_yoy_percent < 15
  Meaning: Company has moderate growth

Available Variables (from database):
  - {}
        """.format('\n  - '.join(var_list))
        
        examples_label = ttk.Label(
            example_frame,
            text=examples_text.strip(),
            font=("Consolas", 9),
            justify=LEFT
        )
        examples_label.pack(fill=BOTH, expand=YES)
        
        # Buttons
        buttons_frame = ttk.Frame(container)
        buttons_frame.pack(fill=X, pady=(10, 0))
        
        ttk.Button(
            buttons_frame,
            text="Save Settings",
            command=self.save_signal_settings,
            bootstyle="success"
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            buttons_frame,
            text="Reset to Defaults",
            command=self.reset_signal_settings,
            bootstyle="warning"
        ).pack(side=LEFT, padx=5)
    
    def save_signal_settings(self):
        """Save signal evaluation settings"""
        quarters = self.quarters_var.get()
        
        if quarters < 1 or quarters > 8:
            Messagebox.show_warning("Please enter a value between 1 and 8", "Invalid Value")
            return
        
        if self.settings_manager.set_quarters_to_evaluate(quarters):
            Messagebox.show_info(
                f"Signal settings saved!\n\nQuarters to evaluate: {quarters}\n\nSignals will be re-evaluated on next sector update.",
                "Success"
            )
            self.log_message(f"[SAVED] Signal settings updated - evaluating {quarters} quarters")
        else:
            Messagebox.show_error("Failed to save signal settings", "Error")
    
    def reset_signal_settings(self):
        """Reset signal settings to defaults"""
        if Messagebox.okcancel(
            message="Reset signal settings to defaults?\n\nThis will set:\n- Quarters to evaluate: 2",
            title="Confirm Reset"
        ):
            self.quarters_var.set(2)
            if self.settings_manager.set_quarters_to_evaluate(2):
                Messagebox.show_info("Signal settings reset to defaults!", "Success")
    
    # =====================================================================
    # SECTOR SIGNAL CONFIGURATION (NEW - Advanced Feature)
    # =====================================================================
    
    def setup_sector_signal_config_section(self, parent):
        """Setup Sector-Specific Signal Configuration section (Overview Screen)"""
        sector_signal_tab = ttk.Frame(parent)
        parent.add(sector_signal_tab, text=" Sector Signals (Advanced)")
        
        # Main container with scrollbar
        main_container = ttk.Frame(sector_signal_tab)
        main_container.pack(fill=BOTH, expand=YES)
        
        # ===== HEADER =====
        header_frame = ttk.Frame(main_container)
        header_frame.pack(fill=X, padx=20, pady=(15, 10))
        
        ttk.Label(
            header_frame,
            text="Sector-Specific Signal Configuration",
            font=("Segoe UI", 16, "bold")
        ).pack(anchor=W)
        
        ttk.Label(
            header_frame,
            text="Configure custom signal formulas and quarters for each sector",
            font=("Segoe UI", 10),
            bootstyle="secondary"
        ).pack(anchor=W, pady=(5, 0))
        
        # ===== QUICK SUMMARY =====
        summary_frame = ttk.Labelframe(main_container, text="Quick Summary", padding=15)
        summary_frame.pack(fill=X, padx=20, pady=(0, 15))
        
        # Summary stats
        self.sector_signal_summary_frame = ttk.Frame(summary_frame)
        self.sector_signal_summary_frame.pack(fill=X)
        
        # ===== ACTION BUTTONS ROW =====
        action_buttons_frame = ttk.Frame(main_container)
        action_buttons_frame.pack(fill=X, padx=20, pady=(0, 15))
        
        ttk.Button(
            action_buttons_frame,
            text=" Apply Template",
            command=self.open_template_library,
            bootstyle="primary",
            width=18
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            action_buttons_frame,
            text=" Configure Multiple",
            command=self.open_bulk_config,
            bootstyle="info",
            width=18
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            action_buttons_frame,
            text=" Import Config",
            command=self.import_sector_config,
            bootstyle="secondary",
            width=18
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            action_buttons_frame,
            text=" Export Config",
            command=self.export_sector_config,
            bootstyle="secondary",
            width=18
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            action_buttons_frame,
            text=" Help",
            command=self.show_sector_signals_help,
            bootstyle="warning",
            width=15
        ).pack(side=RIGHT, padx=5)
        
        # ===== SECTOR LIST (Main Content) =====
        list_frame = ttk.Labelframe(main_container, text="Configured Sectors", padding=10)
        list_frame.pack(fill=BOTH, expand=YES, padx=20, pady=(0, 15))
        
        # Treeview for sector list
        columns = ("sector", "status", "quarters", "signals", "actions")
        self.sector_config_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings",
            height=15,
            bootstyle="primary"
        )
        
        # Column headings
        self.sector_config_tree.heading("sector", text="Sector")
        self.sector_config_tree.heading("status", text="Configuration")
        self.sector_config_tree.heading("quarters", text="Quarters")
        self.sector_config_tree.heading("signals", text="Signals Count")
        self.sector_config_tree.heading("actions", text="Status")
        
        # Column widths
        self.sector_config_tree.column("sector", width=200)
        self.sector_config_tree.column("status", width=150)
        self.sector_config_tree.column("quarters", width=150)
        self.sector_config_tree.column("signals", width=120)
        self.sector_config_tree.column("actions", width=100)
        
        # Scrollbar
        tree_scroll = ttk.Scrollbar(list_frame, orient=VERTICAL, command=self.sector_config_tree.yview)
        self.sector_config_tree.configure(yscrollcommand=tree_scroll.set)
        
        self.sector_config_tree.pack(side=LEFT, fill=BOTH, expand=YES)
        tree_scroll.pack(side=RIGHT, fill=Y)
        
        # Double-click to configure
        self.sector_config_tree.bind("<Double-Button-1>", self.on_sector_config_doubleclick)
        
        # Context menu
        self.sector_config_tree.bind("<Button-3>", self.show_sector_config_context_menu)
        
        # ===== BOTTOM ACTION BUTTONS =====
        bottom_buttons_frame = ttk.Frame(main_container)
        bottom_buttons_frame.pack(fill=X, padx=20, pady=(0, 15))
        
        ttk.Button(
            bottom_buttons_frame,
            text=" Configure Selected Sector",
            command=self.configure_selected_sector,
            bootstyle="success",
            width=25
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            bottom_buttons_frame,
            text=" Refresh List",
            command=self.refresh_sector_signal_list,
            bootstyle="info",
            width=18
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            bottom_buttons_frame,
            text=" Reset All to Defaults",
            command=self.reset_all_sector_configs,
            bootstyle="danger",
            width=20
        ).pack(side=RIGHT, padx=5)
        
        # ===== TIP =====
        tip_frame = ttk.Frame(main_container, bootstyle="info")
        tip_frame.pack(fill=X, padx=20, pady=(0, 15))
        ttk.Label(
            tip_frame,
            text="Tip: Double-click on any sector to configure its custom signals and quarters. Use templates for quick setup!",
            font=("Segoe UI", 9),
            bootstyle="info",
            wraplength=900
        ).pack(padx=10, pady=10)
        
        # Load initial data
        self.refresh_sector_signal_list()
    
    def refresh_sector_signal_list(self):
        """Refresh the sector signal configuration list"""
        try:
            # Clear existing items
            for item in self.sector_config_tree.get_children():
                self.sector_config_tree.delete(item)
            
            # Get all sectors from database
            db = ScreenerDatabase()
            sectors = db.get_all_custom_sectors()
            
            # Get all sector-specific configs
            sector_configs = self.settings_manager.get_all_sector_signal_configs()
            
            custom_count = 0
            default_count = 0
            total_signals = 0
            
            # Populate tree
            for sector in sectors:
                if sector in sector_configs and sector_configs[sector].get('enabled', False):
                    status = "Custom"
                    status_icon = "Active"
                    custom_count += 1
                    
                    config = sector_configs[sector]
                    quarters_config = config.get('quarters', {})
                    quarters_text = f"Latest {quarters_config.get('count', 2)}"
                    
                    signals = config.get('signals', {})
                    signals_count = len([s for s in signals.values() if s.get('enabled', True)])
                    total_signals += signals_count
                else:
                    status = "Global Default"
                    status_icon = "Default"
                    default_count += 1
                    
                    quarters_text = "Global"
                    signals_count = 3  # Default BUY/SELL/HOLD
                
                # Insert with color coding
                tag = "custom" if status == "Custom" else "default"
                self.sector_config_tree.insert(
                    "",
                    END,
                    values=(sector, status, quarters_text, signals_count, status_icon),
                    tags=(tag,)
                )
            
            # Apply tags
            self.sector_config_tree.tag_configure("custom", background="#e8f5e9")
            self.sector_config_tree.tag_configure("default", background="#f5f5f5")
            
            # Update summary
            self.update_sector_signal_summary(len(sectors), custom_count, default_count, total_signals)
            
            self.log_message(f"[LOADED] {len(sectors)} sectors - {custom_count} custom, {default_count} default")
            
        except Exception as e:
            logger.error(f"Error refreshing sector signal list: {e}")
            Messagebox.show_error(f"Error loading sector configurations:\n{e}", "Error")
    
    def update_sector_signal_summary(self, total, custom, default, signals):
        """Update the summary statistics"""
        # Clear existing
        for widget in self.sector_signal_summary_frame.winfo_children():
            widget.destroy()
        
        # Create stat cards
        stats = [
            (f"{total}", "Total Sectors", "info"),
            (f"{custom}", "Custom Configured", "success"),
            (f"{default}", "Using Defaults", "secondary"),
            (f"{signals}", "Total Custom Signals", "primary")
        ]
        
        for value, label, style in stats:
            card = ttk.Frame(self.sector_signal_summary_frame, bootstyle=style)
            card.pack(side=LEFT, padx=10, fill=X, expand=YES)
            
            ttk.Label(
                card,
                text=value,
                font=("Segoe UI", 20, "bold"),
                bootstyle=style
            ).pack(pady=(5, 0))
            
            ttk.Label(
                card,
                text=label,
                font=("Segoe UI", 9),
                bootstyle=f"{style}"
            ).pack(pady=(0, 5))
    
    def on_sector_config_doubleclick(self, event):
        """Handle double-click on sector in list"""
        selection = self.sector_config_tree.selection()
        if selection:
            item = selection[0]
            values = self.sector_config_tree.item(item, "values")
            sector_name = values[0]
            self.open_sector_config_editor(sector_name)
    
    def configure_selected_sector(self):
        """Configure the currently selected sector"""
        selection = self.sector_config_tree.selection()
        if not selection:
            Messagebox.show_warning("Please select a sector to configure", "No Selection")
            return
        
        item = selection[0]
        values = self.sector_config_tree.item(item, "values")
        sector_name = values[0]
        self.open_sector_config_editor(sector_name)
    
    def open_sector_config_editor(self, sector_name):
        """Open the configuration editor for a specific sector"""
        logger.info(f"[CONFIG] Opening editor for sector: {sector_name}")
        
        # Create dialog window
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Configure Signals for: {sector_name}")
        dialog.geometry("900x700")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Store sector name and original config
        dialog.sector_name = sector_name
        dialog.original_config = self.settings_manager.get_sector_signal_config(sector_name).copy()
        dialog.signals_modified = False
        
        # ===== HEADER =====
        header_frame = ttk.Frame(dialog)
        header_frame.pack(fill=X, padx=20, pady=(15, 10))
        
        ttk.Label(
            header_frame,
            text=f"Signal Configuration: {sector_name}",
            font=("Segoe UI", 16, "bold")
        ).pack(anchor=W)
        
        ttk.Label(
            header_frame,
            text="Configure custom signal formulas and evaluation quarters for this sector",
            font=("Segoe UI", 10),
            bootstyle="secondary"
        ).pack(anchor=W, pady=(5, 0))
        
        # ===== CONFIGURATION MODE =====
        mode_frame = ttk.Labelframe(dialog, text="Configuration Mode", padding=15)
        mode_frame.pack(fill=X, padx=20, pady=(0, 15))
        
        dialog.config_mode = tk.StringVar()
        
        # Check if sector has custom config
        sector_configs = self.settings_manager.get_all_sector_signal_configs()
        has_custom = sector_name in sector_configs and sector_configs[sector_name].get('enabled', False)
        dialog.config_mode.set("custom" if has_custom else "default")
        
        ttk.Radiobutton(
            mode_frame,
            text="Use Custom Signals for this Sector",
            variable=dialog.config_mode,
            value="custom",
            command=lambda: self.on_config_mode_change(dialog),
            bootstyle="success"
        ).pack(anchor=W, pady=5)
        
        ttk.Radiobutton(
            mode_frame,
            text="Use Global Default Signals",
            variable=dialog.config_mode,
            value="default",
            command=lambda: self.on_config_mode_change(dialog),
            bootstyle="info"
        ).pack(anchor=W, pady=5)
        
        # ===== CUSTOM CONFIG AREA =====
        dialog.custom_frame = ttk.Frame(dialog)
        dialog.custom_frame.pack(fill=BOTH, expand=YES, padx=20, pady=(0, 15))
        
        # Quarter Selection
        quarters_frame = ttk.Labelframe(dialog.custom_frame, text="Quarter Selection", padding=15)
        quarters_frame.pack(fill=X, pady=(0, 15))
        
        quarters_inner = ttk.Frame(quarters_frame)
        quarters_inner.pack(fill=X)
        
        ttk.Label(
            quarters_inner,
            text="Evaluate using latest",
            font=("Segoe UI", 10)
        ).pack(side=LEFT, padx=(0, 5))
        
        # Get current quarters config
        current_config = self.settings_manager.get_sector_signal_config(sector_name)
        current_quarters = current_config.get('quarters', {}).get('count', 2)
        
        dialog.quarters_var = tk.IntVar(value=current_quarters)
        quarters_spinbox = ttk.Spinbox(
            quarters_inner,
            from_=1,
            to=8,
            textvariable=dialog.quarters_var,
            width=10
        )
        quarters_spinbox.pack(side=LEFT, padx=5)
        
        ttk.Label(
            quarters_inner,
            text="quarters (averaged for signal evaluation)",
            font=("Segoe UI", 10)
        ).pack(side=LEFT, padx=5)
        
        # Preview
        dialog.quarters_preview = ttk.Label(
            quarters_frame,
            text="Preview: Will use most recent quarters",
            font=("Segoe UI", 9),
            bootstyle="secondary"
        )
        dialog.quarters_preview.pack(anchor=W, pady=(10, 0))
        
        # Signals Configuration
        signals_frame = ttk.Labelframe(dialog.custom_frame, text="Signal Formulas", padding=10)
        signals_frame.pack(fill=BOTH, expand=YES, pady=(0, 15))
        
        # Signal list controls
        list_controls = ttk.Frame(signals_frame)
        list_controls.pack(fill=X, pady=(0, 10))
        
        ttk.Button(
            list_controls,
            text="Add Signal",
            command=lambda: self.add_signal_to_sector(dialog),
            bootstyle="success",
            width=15
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            list_controls,
            text="Edit Signal",
            command=lambda: self.edit_signal_in_sector(dialog),
            bootstyle="info",
            width=15
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            list_controls,
            text="Delete Signal",
            command=lambda: self.delete_signal_from_sector(dialog),
            bootstyle="danger",
            width=15
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            list_controls,
            text="Test Signal",
            command=lambda: self.test_signal_in_sector(dialog),
            bootstyle="warning",
            width=15
        ).pack(side=LEFT, padx=5)
        
        # Signal treeview
        columns = ("name", "formula", "enabled", "priority")
        dialog.signal_tree = ttk.Treeview(
            signals_frame,
            columns=columns,
            show="headings",
            height=10,
            bootstyle="primary"
        )
        
        dialog.signal_tree.heading("name", text="Signal Name")
        dialog.signal_tree.heading("formula", text="Formula")
        dialog.signal_tree.heading("enabled", text="Enabled")
        dialog.signal_tree.heading("priority", text="Priority")
        
        dialog.signal_tree.column("name", width=100)
        dialog.signal_tree.column("formula", width=400)
        dialog.signal_tree.column("enabled", width=80)
        dialog.signal_tree.column("priority", width=80)
        
        # Scrollbar
        signal_scroll = ttk.Scrollbar(signals_frame, orient=VERTICAL, command=dialog.signal_tree.yview)
        dialog.signal_tree.configure(yscrollcommand=signal_scroll.set)
        
        dialog.signal_tree.pack(side=LEFT, fill=BOTH, expand=YES)
        signal_scroll.pack(side=RIGHT, fill=Y)
        
        # Double-click to edit
        dialog.signal_tree.bind("<Double-Button-1>", lambda e: self.edit_signal_in_sector(dialog))
        
        # ===== BOTTOM BUTTONS =====
        buttons_frame = ttk.Frame(dialog)
        buttons_frame.pack(fill=X, padx=20, pady=(0, 15))
        
        ttk.Button(
            buttons_frame,
            text="Save Configuration",
            command=lambda: self.save_sector_config(dialog),
            bootstyle="success",
            width=20
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            buttons_frame,
            text="Apply Template",
            command=lambda: self.apply_template_to_dialog_sector(dialog),
            bootstyle="primary",
            width=20
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            buttons_frame,
            text="Cancel",
            command=dialog.destroy,
            bootstyle="secondary",
            width=15
        ).pack(side=RIGHT, padx=5)
        
        # Load signals
        self.load_signals_for_dialog(dialog)
        
        # Update UI based on mode
        self.on_config_mode_change(dialog)
    
    def on_config_mode_change(self, dialog):
        """Handle configuration mode change (custom vs default)"""
        mode = dialog.config_mode.get()
        
        if mode == "custom":
            # Enable custom configuration
            for child in dialog.custom_frame.winfo_children():
                self.enable_widget_tree(child)
        else:
            # Disable custom configuration
            for child in dialog.custom_frame.winfo_children():
                self.disable_widget_tree(child)
    
    def enable_widget_tree(self, widget):
        """Recursively enable widget and its children"""
        try:
            widget.configure(state="normal")
        except:
            pass
        for child in widget.winfo_children():
            self.enable_widget_tree(child)
    
    def disable_widget_tree(self, widget):
        """Recursively disable widget and its children"""
        try:
            widget.configure(state="disabled")
        except:
            pass
        for child in widget.winfo_children():
            self.disable_widget_tree(child)
    
    def load_signals_for_dialog(self, dialog):
        """Load signals into the dialog treeview"""
        # Clear existing
        for item in dialog.signal_tree.get_children():
            dialog.signal_tree.delete(item)
        
        # Get signals for this sector
        config = self.settings_manager.get_sector_signal_config(dialog.sector_name)
        signals = config.get('signals', {})
        
        # Sort by priority
        sorted_signals = sorted(signals.items(), key=lambda x: x[1].get('priority', 999))
        
        for signal_name, signal_data in sorted_signals:
            formula = signal_data.get('formula', '')
            enabled = "Yes" if signal_data.get('enabled', True) else "No"
            priority = signal_data.get('priority', 0)
            
            # Truncate long formulas
            if len(formula) > 60:
                formula = formula[:57] + "..."
            
            dialog.signal_tree.insert(
                "",
                END,
                values=(signal_name, formula, enabled, priority)
            )
    
    def add_signal_to_sector(self, dialog):
        """Add a new signal to the sector"""
        if dialog.config_mode.get() != "custom":
            Messagebox.show_warning(
                "Please switch to 'Custom Signals' mode first",
                "Custom Mode Required"
            )
            return
        
        # Open signal editor for new signal
        self.open_signal_editor(dialog, mode="add")
    
    def edit_signal_in_sector(self, dialog):
        """Edit selected signal"""
        if dialog.config_mode.get() != "custom":
            Messagebox.show_warning(
                "Please switch to 'Custom Signals' mode first",
                "Custom Mode Required"
            )
            return
        
        selection = dialog.signal_tree.selection()
        if not selection:
            Messagebox.show_warning("Please select a signal to edit", "No Selection")
            return
        
        item = selection[0]
        values = dialog.signal_tree.item(item, "values")
        signal_name = values[0]
        
        # Open signal editor for existing signal
        self.open_signal_editor(dialog, mode="edit", signal_name=signal_name)
    
    def delete_signal_from_sector(self, dialog):
        """Delete selected signal"""
        if dialog.config_mode.get() != "custom":
            Messagebox.show_warning(
                "Please switch to 'Custom Signals' mode first",
                "Custom Mode Required"
            )
            return
        
        selection = dialog.signal_tree.selection()
        if not selection:
            Messagebox.show_warning("Please select a signal to delete", "No Selection")
            return
        
        item = selection[0]
        values = dialog.signal_tree.item(item, "values")
        signal_name = values[0]
        
        if Messagebox.okcancel(
            message=f"Delete signal '{signal_name}'?\n\nThis action cannot be undone.",
            title="Confirm Delete"
        ):
            # Get current config
            config = self.settings_manager.get_sector_signal_config(dialog.sector_name)
            if 'signals' in config and signal_name in config['signals']:
                del config['signals'][signal_name]
                dialog.signals_modified = True
                
                # Reload signals
                self.load_signals_for_dialog(dialog)
                logger.info(f"[DELETED] Signal '{signal_name}' from {dialog.sector_name}")
    
    def test_signal_in_sector(self, dialog):
        """Test selected signal with real data"""
        selection = dialog.signal_tree.selection()
        if not selection:
            Messagebox.show_warning("Please select a signal to test", "No Selection")
            return
        
        item = selection[0]
        values = dialog.signal_tree.item(item, "values")
        signal_name = values[0]
        
        # Get full formula
        config = self.settings_manager.get_sector_signal_config(dialog.sector_name)
        signal_data = config.get('signals', {}).get(signal_name, {})
        formula = signal_data.get('formula', '')
        
        if not formula:
            Messagebox.show_error("Signal has no formula", "Error")
            return
        
        # Test with sample data
        try:
            evaluator = SignalEvaluator()
            sample_vars = {
                "sales_yoy_percent": 15.5, "eps_yoy_percent": 12.3,
                "sales_qoq_percent": 8.2, "eps_qoq_percent": 6.7,
                "opm_percent": 18.5, "net_profit": 1000.0, "eps": 25.0,
                "sales": 50000.0, "expenses": 40000.0,
                "financing_margin_percent": 20.0, "gross_npa_percent": 2.5
            }
            
            result = evaluator.evaluate(formula, sample_vars)
            
            Messagebox.show_info(
                f"Signal: {signal_name}\n\n"
                f"Formula: {formula}\n\n"
                f"Test Result: {result}\n\n"
                f"Sample values used:\n"
                f"- Sales YoY%: 15.5\n"
                f"- EPS YoY%: 12.3\n"
                f"- OPM%: 18.5\n"
                f"- Financing Margin%: 20.0\n"
                f"- Gross NPA%: 2.5",
                "Signal Test Result"
            )
            
        except Exception as e:
            Messagebox.show_error(
                f"Formula evaluation failed:\n\n{str(e)}\n\n"
                "Please check the formula syntax.",
                "Test Failed"
            )
    
    def save_sector_config(self, dialog):
        """Save sector configuration"""
        mode = dialog.config_mode.get()
        
        if mode == "default":
            # Delete custom config (revert to default)
            if Messagebox.okcancel(
                message=f"Save '{dialog.sector_name}' with Global Default settings?\n\n"
                        "This will remove any custom configuration.",
                title="Confirm Save"
            ):
                if self.settings_manager.delete_sector_signal_config(dialog.sector_name):
                    Messagebox.show_info(
                        f"'{dialog.sector_name}' now uses Global Default signals!",
                        "Saved"
                    )
                    dialog.destroy()
                    self.refresh_sector_signal_list()
                else:
                    Messagebox.show_error("Failed to save configuration", "Error")
        else:
            # Save custom configuration
            quarters = dialog.quarters_var.get()
            
            if quarters < 1 or quarters > 8:
                Messagebox.show_warning("Quarters must be between 1 and 8", "Invalid Value")
                return
            
            # Get current signals from the working copy
            config = self.settings_manager.get_sector_signal_config(dialog.sector_name)
            
            # Build new config
            new_config = {
                "enabled": True,
                "quarters": {
                    "mode": "latest",
                    "count": quarters
                },
                "signals": config.get('signals', {})
            }
            
            # Validate we have at least one signal
            if not new_config['signals']:
                Messagebox.show_warning(
                    "Please add at least one signal before saving",
                    "No Signals"
                )
                return
            
            # Save
            if self.settings_manager.set_sector_signal_config(dialog.sector_name, new_config):
                Messagebox.show_info(
                    f"Configuration saved for '{dialog.sector_name}'!\n\n"
                    f"Quarters: {quarters}\n"
                    f"Signals: {len(new_config['signals'])}",
                    "Saved"
                )
                logger.info(f"[SAVED] Sector config for {dialog.sector_name}")
                dialog.destroy()
                self.refresh_sector_signal_list()
            else:
                Messagebox.show_error("Failed to save configuration", "Error")
    
    def apply_template_to_dialog_sector(self, dialog):
        """Apply a template to the sector being edited"""
        templates = self.settings_manager.get_templates()
        
        if not templates:
            Messagebox.show_warning("No templates available", "No Templates")
            return
        
        # Create template selection dialog
        template_dialog = tk.Toplevel(dialog)
        template_dialog.title("Select Template")
        template_dialog.geometry("500x400")
        template_dialog.transient(dialog)
        template_dialog.grab_set()
        
        ttk.Label(
            template_dialog,
            text="Choose a Template",
            font=("Segoe UI", 14, "bold")
        ).pack(padx=20, pady=(15, 10))
        
        # Template listbox
        list_frame = ttk.Frame(template_dialog)
        list_frame.pack(fill=BOTH, expand=YES, padx=20, pady=(0, 15))
        
        template_listbox = tk.Listbox(list_frame, font=("Segoe UI", 10))
        template_listbox.pack(side=LEFT, fill=BOTH, expand=YES)
        
        scroll = ttk.Scrollbar(list_frame, orient=VERTICAL, command=template_listbox.yview)
        template_listbox.configure(yscrollcommand=scroll.set)
        scroll.pack(side=RIGHT, fill=Y)
        
        # Populate templates
        template_keys = []
        for key, template in templates.items():
            name = template.get('name', key)
            desc = template.get('description', '')
            template_listbox.insert(END, f"{name} - {desc}")
            template_keys.append(key)
        
        # Preview frame
        preview_frame = ttk.Labelframe(template_dialog, text="Template Preview", padding=10)
        preview_frame.pack(fill=X, padx=20, pady=(0, 15))
        
        preview_text = tk.Text(preview_frame, height=6, font=("Consolas", 9), wrap=tk.WORD)
        preview_text.pack(fill=X)
        
        def show_preview(event):
            selection = template_listbox.curselection()
            if selection:
                idx = selection[0]
                key = template_keys[idx]
                template = templates[key]
                
                preview_text.delete("1.0", END)
                preview_text.insert("1.0", 
                    f"Quarters: Latest {template.get('quarters', {}).get('count', 2)}\n\n"
                    f"Signals:\n"
                )
                
                for sig_name, sig_data in template.get('signals', {}).items():
                    preview_text.insert(END, f"  {sig_name}: {sig_data.get('formula', '')[:50]}...\n")
        
        template_listbox.bind("<<ListboxSelect>>", show_preview)
        
        # Buttons
        btn_frame = ttk.Frame(template_dialog)
        btn_frame.pack(fill=X, padx=20, pady=(0, 15))
        
        def apply_template():
            selection = template_listbox.curselection()
            if not selection:
                Messagebox.show_warning("Please select a template", "No Selection")
                return
            
            idx = selection[0]
            key = template_keys[idx]
            
            if Messagebox.okcancel(
                message="Apply this template?\n\nThis will replace current signals.",
                title="Confirm"
            ):
                template = templates[key].copy()
                
                # Update dialog
                dialog.config_mode.set("custom")
                dialog.quarters_var.set(template.get('quarters', {}).get('count', 2))
                
                # Update settings
                config = {
                    "enabled": True,
                    "quarters": template.get('quarters', {}),
                    "signals": template.get('signals', {})
                }
                
                # Temporarily save to settings
                self.settings_manager.set_sector_signal_config(dialog.sector_name, config)
                
                # Reload signals in dialog
                self.load_signals_for_dialog(dialog)
                self.on_config_mode_change(dialog)
                
                template_dialog.destroy()
                Messagebox.show_info("Template applied successfully!", "Success")
        
        ttk.Button(
            btn_frame,
            text="Apply Template",
            command=apply_template,
            bootstyle="success"
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="Cancel",
            command=template_dialog.destroy,
            bootstyle="secondary"
        ).pack(side=RIGHT, padx=5)
    
    def open_signal_editor(self, parent_dialog, mode="add", signal_name=None):
        """Open signal editor dialog for adding or editing signals"""
        # Create editor dialog
        editor = tk.Toplevel(parent_dialog)
        editor.title(f"{'Edit' if mode == 'edit' else 'Add'} Signal")
        editor.geometry("700x600")
        editor.transient(parent_dialog)
        editor.grab_set()
        
        # Get current config
        config = self.settings_manager.get_sector_signal_config(parent_dialog.sector_name)
        
        if mode == "edit" and signal_name:
            signal_data = config.get('signals', {}).get(signal_name, {})
            current_formula = signal_data.get('formula', '')
            current_description = signal_data.get('description', '')
            current_enabled = signal_data.get('enabled', True)
            current_priority = signal_data.get('priority', 1)
        else:
            current_formula = ''
            current_description = ''
            current_enabled = True
            current_priority = 1
        
        # ===== HEADER =====
        header_frame = ttk.Frame(editor)
        header_frame.pack(fill=X, padx=20, pady=(15, 10))
        
        ttk.Label(
            header_frame,
            text=f"{'Edit' if mode == 'edit' else 'Add New'} Signal",
            font=("Segoe UI", 14, "bold")
        ).pack(anchor=W)
        
        # ===== BASIC INFO =====
        info_frame = ttk.Labelframe(editor, text="Basic Information", padding=15)
        info_frame.pack(fill=X, padx=20, pady=(0, 15))
        
        # Signal Name
        name_frame = ttk.Frame(info_frame)
        name_frame.pack(fill=X, pady=5)
        
        ttk.Label(name_frame, text="Signal Name:", width=15).pack(side=LEFT)
        
        if mode == "edit":
            editor.signal_name_var = tk.StringVar(value=signal_name)
            name_entry = ttk.Entry(name_frame, textvariable=editor.signal_name_var, state="disabled")
            name_entry.pack(side=LEFT, fill=X, expand=YES, padx=5)
            ttk.Label(name_frame, text="(Cannot change name)", font=("Segoe UI", 9), bootstyle="secondary").pack(side=LEFT)
        else:
            editor.signal_name_var = tk.StringVar()
            ttk.Entry(name_frame, textvariable=editor.signal_name_var).pack(side=LEFT, fill=X, expand=YES, padx=5)
        
        # Priority
        priority_frame = ttk.Frame(info_frame)
        priority_frame.pack(fill=X, pady=5)
        
        ttk.Label(priority_frame, text="Priority:", width=15).pack(side=LEFT)
        editor.priority_var = tk.IntVar(value=current_priority)
        ttk.Spinbox(priority_frame, from_=1, to=10, textvariable=editor.priority_var, width=10).pack(side=LEFT, padx=5)
        ttk.Label(priority_frame, text="(Lower = Higher priority, evaluated first)", font=("Segoe UI", 9), bootstyle="secondary").pack(side=LEFT)
        
        # Enabled
        enabled_frame = ttk.Frame(info_frame)
        enabled_frame.pack(fill=X, pady=5)
        
        editor.enabled_var = tk.BooleanVar(value=current_enabled)
        ttk.Checkbutton(
            enabled_frame,
            text="Signal Enabled (active in evaluation)",
            variable=editor.enabled_var,
            bootstyle="success"
        ).pack(anchor=W)
        
        # ===== FORMULA =====
        formula_frame = ttk.Labelframe(editor, text="Signal Formula", padding=15)
        formula_frame.pack(fill=BOTH, expand=YES, padx=20, pady=(0, 15))
        
        ttk.Label(
            formula_frame,
            text="Enter Python expression using available variables:",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor=W, pady=(0, 5))
        
        # Formula text area
        editor.formula_text = tk.Text(formula_frame, height=6, font=("Consolas", 10), wrap=tk.WORD)
        editor.formula_text.pack(fill=BOTH, expand=YES, pady=5)
        editor.formula_text.insert("1.0", current_formula)
        
        # Available variables hint - dynamically generated from database
        hint_frame = ttk.Frame(formula_frame, bootstyle="info")
        hint_frame.pack(fill=X, pady=(10, 0))
        
        # Generate hint text from database metrics
        variables = self.get_available_variables()
        var_names = [var_name for _, var_name in variables[:12]]  # Show first 12
        hint_lines = []
        for i in range(0, len(var_names), 3):
            hint_lines.append(", ".join(var_names[i:i+3]))
        
        hint_text = "Available Variables (from database):\n" + "\n".join(hint_lines)
        hint_text += "\n\nExample: sales_yoy_percent > 15 and eps_yoy_percent > 10"
        hint_text += "\n\nNote: Variable names are auto-generated from metric names"
        
        ttk.Label(
            hint_frame,
            text=hint_text,
            font=("Consolas", 8),
            bootstyle="info",
            justify=LEFT
        ).pack(padx=10, pady=10)
        
        # ===== DESCRIPTION =====
        desc_frame = ttk.Labelframe(editor, text="Description (Optional)", padding=15)
        desc_frame.pack(fill=X, padx=20, pady=(0, 15))
        
        editor.description_text = tk.Text(desc_frame, height=3, font=("Segoe UI", 10), wrap=tk.WORD)
        editor.description_text.pack(fill=X)
        editor.description_text.insert("1.0", current_description)
        
        # ===== TEST SECTION =====
        test_frame = ttk.Labelframe(editor, text="Test Formula", padding=15)
        test_frame.pack(fill=X, padx=20, pady=(0, 15))
        
        test_result = ttk.Label(test_frame, text="Click 'Test Formula' to validate", bootstyle="secondary")
        test_result.pack(anchor=W, pady=5)
        
        def test_formula():
            formula = editor.formula_text.get("1.0", "end-1c").strip()
            if not formula:
                test_result.config(text="Please enter a formula first", bootstyle="warning")
                return
            
            try:
                evaluator = SignalEvaluator()
                sample_vars = {
                    "sales_yoy_percent": 15.5, "eps_yoy_percent": 12.3,
                    "sales_qoq_percent": 8.2, "eps_qoq_percent": 6.7,
                    "opm_percent": 18.5, "net_profit": 1000.0, "eps": 25.0,
                    "sales": 50000.0, "expenses": 40000.0,
                    "financing_margin_percent": 20.0, "gross_npa_percent": 2.5
                }
                
                result = evaluator.evaluate(formula, sample_vars)
                test_result.config(
                    text=f"Formula Valid! Test result: {result}",
                    bootstyle="success"
                )
            except Exception as e:
                test_result.config(
                    text=f"Error: {str(e)}",
                    bootstyle="danger"
                )
        
        ttk.Button(
            test_frame,
            text="Test Formula",
            command=test_formula,
            bootstyle="warning"
        ).pack(pady=5)
        
        # ===== BUTTONS =====
        buttons_frame = ttk.Frame(editor)
        buttons_frame.pack(fill=X, padx=20, pady=(0, 15))
        
        def save_signal():
            # Validate
            sig_name = editor.signal_name_var.get().strip()
            formula = editor.formula_text.get("1.0", "end-1c").strip()
            description = editor.description_text.get("1.0", "end-1c").strip()
            priority = editor.priority_var.get()
            enabled = editor.enabled_var.get()
            
            if not sig_name:
                Messagebox.show_warning("Please enter a signal name", "Validation Error")
                return
            
            if not formula:
                Messagebox.show_warning("Please enter a formula", "Validation Error")
                return
            
            # Test formula
            try:
                evaluator = SignalEvaluator()
                evaluator.evaluate(formula, {"sales_yoy_percent": 10, "eps_yoy_percent": 10, "opm_percent": 10})
            except Exception as e:
                if not Messagebox.okcancel(
                    message=f"Formula validation failed:\n{str(e)}\n\nSave anyway?",
                    title="Validation Warning"
                ):
                    return
            
            # Check for duplicate name (only in add mode)
            if mode == "add":
                if sig_name in config.get('signals', {}):
                    Messagebox.show_error(
                        f"Signal '{sig_name}' already exists!\nPlease use a different name.",
                        "Duplicate Name"
                    )
                    return
            
            # Save to config
            if 'signals' not in config:
                config['signals'] = {}
            
            config['signals'][sig_name] = {
                'formula': formula,
                'description': description,
                'enabled': enabled,
                'priority': priority
            }
            
            # Update settings (temporary save)
            self.settings_manager.set_sector_signal_config(parent_dialog.sector_name, config)
            
            # Reload parent dialog
            self.load_signals_for_dialog(parent_dialog)
            
            editor.destroy()
            Messagebox.show_info(f"Signal '{sig_name}' {'updated' if mode == 'edit' else 'added'} successfully!", "Success")
        
        ttk.Button(
            buttons_frame,
            text="Save Signal",
            command=save_signal,
            bootstyle="success",
            width=15
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            buttons_frame,
            text="Cancel",
            command=editor.destroy,
            bootstyle="secondary",
            width=15
        ).pack(side=RIGHT, padx=5)
    
    def show_sector_config_context_menu(self, event):
        """Show context menu for sector"""
        # Select item under cursor
        item = self.sector_config_tree.identify_row(event.y)
        if item:
            self.sector_config_tree.selection_set(item)
            
            # Create context menu
            menu = tk.Menu(self.root, tearoff=0)
            menu.add_command(label="Configure Sector", command=self.configure_selected_sector)
            menu.add_command(label="Apply Template", command=self.apply_template_to_selected)
            menu.add_separator()
            menu.add_command(label="Reset to Default", command=self.reset_selected_sector)
            menu.add_separator()
            menu.add_command(label="Copy Configuration", command=self.copy_sector_config)
            menu.add_command(label="Paste Configuration", command=self.paste_sector_config)
            
            menu.post(event.x_root, event.y_root)
    
    def apply_template_to_selected(self):
        """Apply a template to the selected sector"""
        selection = self.sector_config_tree.selection()
        if not selection:
            Messagebox.show_warning("Please select a sector first", "No Selection")
            return
        
        # Will call open_template_library with pre-selected sector
        self.open_template_library()
    
    def reset_selected_sector(self):
        """Reset selected sector to global defaults"""
        selection = self.sector_config_tree.selection()
        if not selection:
            return
        
        item = selection[0]
        values = self.sector_config_tree.item(item, "values")
        sector_name = values[0]
        
        if Messagebox.okcancel(
            message=f"Reset '{sector_name}' to global defaults?\n\n"
                    "This will remove all custom signal configurations.",
            title="Confirm Reset"
        ):
            if self.settings_manager.delete_sector_signal_config(sector_name):
                Messagebox.show_info(f"'{sector_name}' reset to defaults!", "Success")
                self.refresh_sector_signal_list()
            else:
                Messagebox.show_error("Failed to reset configuration", "Error")
    
    def reset_all_sector_configs(self):
        """Reset all sectors to global defaults"""
        if Messagebox.okcancel(
            message="Reset ALL sectors to global defaults?\n\n"
                    "This will remove all custom configurations!\n"
                    "This action cannot be undone.",
            title="Confirm Reset All"
        ):
            try:
                # Clear all sector-specific configs
                mappings = self.settings_manager.load_sector_signal_mappings()
                mappings['sector_specific'] = {}
                if self.settings_manager.save_sector_signal_mappings(mappings):
                    Messagebox.show_info("All sectors reset to defaults!", "Success")
                    self.refresh_sector_signal_list()
                else:
                    Messagebox.show_error("Failed to reset configurations", "Error")
            except Exception as e:
                logger.error(f"Error resetting all configs: {e}")
                Messagebox.show_error(f"Error: {e}", "Error")
    
    def copy_sector_config(self):
        """Copy configuration from selected sector"""
        selection = self.sector_config_tree.selection()
        if not selection:
            return
        
        item = selection[0]
        values = self.sector_config_tree.item(item, "values")
        sector_name = values[0]
        
        config = self.settings_manager.get_sector_signal_config(sector_name)
        self.copied_sector_config = config.copy()
        
        Messagebox.show_info(f"Configuration copied from '{sector_name}'", "Copied")
        logger.info(f"[COPY] Copied config from {sector_name}")
    
    def paste_sector_config(self):
        """Paste configuration to selected sector"""
        if not hasattr(self, 'copied_sector_config'):
            Messagebox.show_warning("No configuration copied yet", "Nothing to Paste")
            return
        
        selection = self.sector_config_tree.selection()
        if not selection:
            Messagebox.show_warning("Please select a sector to paste to", "No Selection")
            return
        
        item = selection[0]
        values = self.sector_config_tree.item(item, "values")
        sector_name = values[0]
        
        if Messagebox.okcancel(
            message=f"Paste configuration to '{sector_name}'?\n\n"
                    "This will override existing configuration.",
            title="Confirm Paste"
        ):
            config = self.copied_sector_config.copy()
            config['enabled'] = True
            
            if self.settings_manager.set_sector_signal_config(sector_name, config):
                Messagebox.show_info(f"Configuration applied to '{sector_name}'!", "Success")
                self.refresh_sector_signal_list()
            else:
                Messagebox.show_error("Failed to apply configuration", "Error")
    
    def open_template_library(self):
        """Open template library dialog"""
        # Placeholder for template library - will be implemented in next phase
        templates = self.settings_manager.get_templates()
        
        template_names = [
            f"{key}: {tpl.get('name', key)}" 
            for key, tpl in templates.items()
        ]
        
        Messagebox.show_info(
            f"Template Library\n\n"
            f"Available templates:\n" + 
            "\n".join([f"- {name}" for name in template_names]) +
            "\n\nTemplate application dialog coming in next phase!",
            "Templates"
        )
    
    def open_bulk_config(self):
        """Open bulk configuration dialog"""
        Messagebox.show_info(
            "Bulk Configuration\n\n"
            "This feature will allow you to:\n"
            "- Select multiple sectors\n"
            "- Apply same template to all\n"
            "- Configure quarters for multiple sectors\n\n"
            "Coming in next implementation phase!",
            "Bulk Config"
        )
    
    def import_sector_config(self):
        """Import sector configuration from file"""
        Messagebox.show_info(
            "Import Configuration\n\n"
            "This will allow you to import sector signal\n"
            "configurations from a JSON file.\n\n"
            "Coming in next phase!",
            "Import"
        )
    
    def export_sector_config(self):
        """Export sector configuration to file"""
        Messagebox.show_info(
            "Export Configuration\n\n"
            "This will allow you to export your sector signal\n"
            "configurations to a JSON file for backup or sharing.\n\n"
            "Coming in next phase!",
            "Export"
        )
    
    def show_sector_signals_help(self):
        """Show help for sector-specific signals"""
        help_text = """
SECTOR-SPECIFIC SIGNAL CONFIGURATION

This advanced feature allows you to configure different signal formulas
and evaluation quarters for each sector.

WHY USE THIS?
- Banking sectors need different metrics (NPA, Financing Margin)
- Tech sectors focus on high growth
- Cyclical sectors need QoQ metrics
- Different sectors need different quarter lookback periods

HOW TO USE:
1. Double-click a sector to configure it
2. Choose to use custom or global default signals
3. Set quarters to evaluate (e.g., latest 2 or 4)
4. Define BUY/SELL/HOLD formulas for that sector
5. Test formulas with real company data

TEMPLATES:
- Use pre-built templates for common sector types
- Banking Conservative, Tech Growth, Pharma Steady, etc.
- Apply templates and customize as needed

QUARTER SELECTION:
- Latest N: Use most recent N quarters
- Specific: Choose exact quarters (coming soon)
- Columns: Use specific column indices (coming soon)

For more help, check the documentation or contact support.
        """
        
        # Create help dialog
        help_dialog = tk.Toplevel(self.root)
        help_dialog.title("Sector Signals Help")
        help_dialog.geometry("600x500")
        
        text_widget = tk.Text(
            help_dialog,
            wrap=tk.WORD,
            font=("Segoe UI", 10),
            padx=15,
            pady=15
        )
        text_widget.pack(fill=BOTH, expand=YES, padx=10, pady=10)
        text_widget.insert("1.0", help_text.strip())
        text_widget.config(state=tk.DISABLED)
        
        ttk.Button(
            help_dialog,
            text="Close",
            command=help_dialog.destroy,
            bootstyle="primary"
        ).pack(pady=(0, 10))
    
    # ===== SIGNAL MANAGEMENT METHODS =====
    
    def load_signal_list(self):
        """Load and display all signals"""
        # Clear existing items
        for widget in self.signal_list_frame.winfo_children():
            widget.destroy()
        self.signal_list_items.clear()
        
        # Load formulas
        formulas = self.settings_manager.load_formulas()
        
        if not formulas:
            ttk.Label(
                self.signal_list_frame,
                text="No signals yet. Click '➕ New' to create one!",
                font=("Segoe UI", 10),
                bootstyle="secondary"
            ).pack(pady=20)
            return
        
        # Sort by priority
        sorted_signals = sorted(
            formulas.items(),
            key=lambda x: x[1].get('priority', 999)
        )
        
        # Display each signal
        for signal_name, signal_data in sorted_signals:
            self.create_signal_item(signal_name, signal_data)
    
    def create_signal_item(self, signal_name, signal_data):
        """Create a signal list item"""
        # Container frame
        item_frame = ttk.Frame(
            self.signal_list_frame,
            bootstyle="secondary" if not signal_data.get('enabled', True) else "primary"
        )
        item_frame.pack(fill=X, pady=5, padx=5)
        
        # Enabled checkbox
        enabled_var = tk.BooleanVar(value=signal_data.get('enabled', True))
        chk = ttk.Checkbutton(
            item_frame,
            variable=enabled_var,
            bootstyle="success-round-toggle",
            command=lambda: self.toggle_signal_enabled(signal_name, enabled_var.get())
        )
        chk.pack(side=LEFT, padx=(5, 10))
        
        # Signal info
        info_frame = ttk.Frame(item_frame)
        info_frame.pack(side=LEFT, fill=BOTH, expand=YES)
        
        # Name and priority
        name_frame = ttk.Frame(info_frame)
        name_frame.pack(fill=X)
        
        name_label = ttk.Label(
            name_frame,
            text=signal_name,
            font=("Segoe UI", 11, "bold")
        )
        name_label.pack(side=LEFT)
        
        priority_label = ttk.Label(
            name_frame,
            text=f"Priority: {signal_data.get('priority', 999)}",
            font=("Segoe UI", 9),
            bootstyle="secondary"
        )
        priority_label.pack(side=LEFT, padx=10)
        
        # Description (truncated)
        desc = signal_data.get('description', '')[:50]
        if len(signal_data.get('description', '')) > 50:
            desc += "..."
        
        ttk.Label(
            info_frame,
            text=desc,
            font=("Segoe UI", 9),
            bootstyle="secondary"
        ).pack(anchor=W)
        
        # Edit button
        edit_btn = ttk.Button(
            item_frame,
            text="✏️",
            command=lambda: self.edit_signal(signal_name),
            bootstyle="info-outline",
            width=3
        )
        edit_btn.pack(side=RIGHT, padx=5)
        
        # Store reference
        self.signal_list_items[signal_name] = {
            'frame': item_frame,
            'enabled_var': enabled_var
        }
        
        # Make clickable
        for widget in [item_frame, info_frame, name_frame, name_label, priority_label]:
            widget.bind("<Button-1>", lambda e, s=signal_name: self.edit_signal(s))
    
    def add_new_signal(self):
        """Add a new signal"""
        self.reset_signal_editor()
        self.selected_signal = None
        self.signal_name_label.config(text="(New Signal)")
        self.signal_name_entry.focus()
    
    def edit_signal(self, signal_name):
        """Edit an existing signal"""
        self.selected_signal = signal_name
        self.signal_name_label.config(text=f"Editing: {signal_name}")
        
        # Load formula data
        formula_data = self.settings_manager.get_formula(signal_name)
        if not formula_data:
            return
        
        # Populate editor
        self.signal_name_entry.delete(0, tk.END)
        self.signal_name_entry.insert(0, signal_name)
        
        self.formula_text.delete("1.0", tk.END)
        self.formula_text.insert("1.0", formula_data.get('condition', ''))
        
        self.description_text.delete("1.0", tk.END)
        self.description_text.insert("1.0", formula_data.get('description', ''))
        
        self.priority_spin.set(formula_data.get('priority', 999))
        
        self.color_entry.delete(0, tk.END)
        self.color_entry.insert(0, formula_data.get('color', '#000000'))
        
        self.enabled_var.set(formula_data.get('enabled', True))
    
    def save_signal(self):
        """Save the current signal"""
        # Get values
        signal_name = self.signal_name_entry.get().strip()
        condition = self.formula_text.get("1.0", tk.END).strip()
        description = self.description_text.get("1.0", tk.END).strip()
        priority = int(self.priority_spin.get())
        color = self.color_entry.get().strip()
        enabled = self.enabled_var.get()
        
        # Validate
        if not signal_name:
            Messagebox.show_error("Signal name is required", "Validation Error")
            return
        
        if not condition:
            Messagebox.show_error("Formula is required", "Validation Error")
            return
        
        # Test formula
        try:
            success, message = self.signal_evaluator.test_formula(condition)
            if not success:
                Messagebox.show_error(f"Invalid formula:\n{message}", "Formula Error")
                return
        except Exception as e:
            Messagebox.show_error(f"Formula error:\n{str(e)}", "Formula Error")
            return
        
        # Save
        try:
            self.settings_manager.add_custom_signal(
                signal_name,
                condition,
                description,
                enabled,
                priority,
                color
            )
            
            Messagebox.show_info(
                f"Signal '{signal_name}' saved successfully!",
                "Success"
            )
            
            # Reload list
            self.load_signal_list()
            self.reset_signal_editor()
            
        except Exception as e:
            Messagebox.show_error(f"Failed to save signal:\n{str(e)}", "Error")
    
    def delete_signal(self):
        """Delete the current signal"""
        if not self.selected_signal:
            Messagebox.show_warning("No signal selected", "Warning")
            return
        
        # Confirm
        result = Messagebox.show_question(
            f"Delete signal '{self.selected_signal}'?",
            "Confirm Delete"
        )
        
        if result == "Yes":
            try:
                self.settings_manager.delete_signal(self.selected_signal)
                Messagebox.show_info(f"Signal '{self.selected_signal}' deleted", "Success")
                
                self.load_signal_list()
                self.reset_signal_editor()
                
            except Exception as e:
                Messagebox.show_error(f"Failed to delete:\n{str(e)}", "Error")
    
    def duplicate_signal(self):
        """Duplicate the current signal"""
        if not self.selected_signal:
            Messagebox.show_warning("No signal selected", "Warning")
            return
        
        # Get current values
        signal_name = self.signal_name_entry.get().strip() + "_COPY"
        
        self.signal_name_entry.delete(0, tk.END)
        self.signal_name_entry.insert(0, signal_name)
        
        self.selected_signal = None
        self.signal_name_label.config(text="(Duplicated - Save to create)")
    
    def test_formula(self):
        """Test the current formula"""
        condition = self.formula_text.get("1.0", tk.END).strip()
        
        if not condition:
            Messagebox.show_warning("Formula is empty", "Warning")
            return
        
        try:
            success, message = self.signal_evaluator.test_formula(condition)
            
            if success:
                Messagebox.show_info(
                    f"✅ Formula is valid!\n\n{message}",
                    "Test Passed"
                )
            else:
                Messagebox.show_error(
                    f"❌ Formula has errors:\n\n{message}",
                    "Test Failed"
                )
        except Exception as e:
            Messagebox.show_error(
                f"Test error:\n{str(e)}",
                "Error"
            )
    
    def reset_signal_editor(self):
        """Reset the signal editor"""
        self.selected_signal = None
        self.signal_name_label.config(text="(No signal selected)")
        
        self.signal_name_entry.delete(0, tk.END)
        self.formula_text.delete("1.0", tk.END)
        self.description_text.delete("1.0", tk.END)
        self.priority_spin.set(999)
        self.color_entry.delete(0, tk.END)
        self.color_entry.insert(0, "#000000")
        self.enabled_var.set(True)
    
    def toggle_signal_enabled(self, signal_name, enabled):
        """Toggle signal enabled state"""
        try:
            formula_data = self.settings_manager.get_formula(signal_name)
            if formula_data:
                self.settings_manager.add_custom_signal(
                    signal_name,
                    formula_data['condition'],
                    formula_data['description'],
                    enabled,
                    formula_data.get('priority', 999),
                    formula_data.get('color', '#000000')
                )
                logger.info(f"Signal '{signal_name}' {'enabled' if enabled else 'disabled'}")
        except Exception as e:
            logger.error(f"Failed to toggle signal: {e}")
    
    def toggle_variables(self):
        """Show/hide variables reference"""
        if self.vars_text.winfo_viewable():
            self.vars_text.pack_forget()
        else:
            self.vars_text.pack(fill=X, pady=(0, 10))
    
    # ===== SECTOR UPDATE METHODS =====
    
    def load_data(self):
        """Load sectors and signals"""
        self.load_available_sectors()
        self.load_signal_list()
    
    def load_available_sectors(self):
        """Load available sectors"""
        try:
            sectors = self.db.get_all_custom_sectors()
            
            if sectors:
                self.available_sectors = sectors
                self.sector_combo.set_values(sectors)
                self.sector_combo.current(0)
                self.update_company_count()
                self.log_message(f"[LOADED] Loaded {len(sectors)} sectors")
                
                if hasattr(self, "views_sector_combo"):
                    self.views_sector_combo.set_values(sectors)
                    if self.view_sector_var.get() not in sectors:
                        if sectors:
                            self.view_sector_var.set(sectors[0])
                    self.refresh_sector_view()
                
                if hasattr(self, "dashboard_sector_combo"):
                    dashboard_options = ["All Sectors"] + sectors
                    self.dashboard_sector_combo.configure(values=dashboard_options)
                    current_sector = self.dashboard_sector_var.get()
                    if current_sector not in dashboard_options:
                        self.dashboard_sector_var.set("All Sectors")
                    if dashboard_options and not self.dashboard_sector_var.get():
                        self.dashboard_sector_var.set("All Sectors")
                    # Initialize table only once if empty
                    if not self.dashboard_results:
                        self._set_dashboard_status("Ready", "secondary")
            else:
                self.log_message("[WARNING] No sectors found in database")
                
        except Exception as e:
            self.log_message(f"[ERROR] Error loading sectors: {e}", "ERROR")
    
    def update_company_count(self):
        """Update company count label"""
        sector = self.sector_var.get()
        if sector:
            try:
                companies = self.db.get_sector_all_companies(sector)
                count = len(companies)
                self.company_count_label.config(text=f"Companies: {count}")
            except Exception as e:
                logger.error(f"Error getting company count: {e}")
    
    def start_update(self):
        """Start sector update"""
        sector = self.sector_var.get()
        
        logger.info("=" * 60)
        logger.info("START_UPDATE - User initiated sector update")
        logger.info(f"Sector requested: {sector}")
        
        if not sector:
            logger.warning("Sector update aborted: No sector selected")
            Messagebox.show_warning("Please select a sector", "Warning")
            return
        
        logger.info(f"Validation passed - proceeding with {sector} update")
        self.log_message(f"[UPDATE] Starting full refresh for {sector} sector")
        self.status_label.config(text="● Updating...", bootstyle="warning")
        self.update_btn.config(state="disabled")
        
        logger.info("Starting background thread for sector update")
        # Run in thread
        thread = threading.Thread(target=self.update_sector_thread, args=(sector,))
        thread.daemon = True
        thread.start()
        logger.info("Background thread started for update_sector_thread")
    
    def update_sector_thread(self, sector):
        """Update sector in background thread"""
        logger.info("=" * 60)
        logger.info(f"UPDATE_SECTOR_THREAD - Started for {sector}")
        logger.info("=" * 60)
        
        try:
            self.progress_var.set(10)
            self.progress_status_label.config(text=f"Querying database for {sector}...")
            self.log_message(f"[UPDATE] Querying database for {sector} companies")
            
            logger.info("STEP 1: Importing trigger_scraping module")
            # Import the update function
            try:
                from trigger_scraping import update_sector_sheet_direct
                logger.info("Successfully imported update_sector_sheet_direct")
            except Exception as e:
                logger.error(f"Failed to import update function: {e}")
                raise Exception(f"Failed to import Excel update module: {e}")
            
            self.progress_var.set(30)
            self.progress_status_label.config(text="Updating sector sheet...")
            self.log_message(f"[UPDATE] Refreshing {sector} sheet in Excel")
            
            logger.info(f"STEP 2: Calling update_sector_sheet_direct(sector='{sector}', ticker=None)")
            logger.info("This will perform a full refresh of all companies in the sector")
            
            # Call the update function (full refresh)
            success = update_sector_sheet_direct(sector)
            
            logger.info(f"update_sector_sheet_direct returned: {success}")
            self.progress_var.set(95)
            
            if success:
                logger.info(f"STEP 3: Sector update successful for {sector}")
                self.progress_var.set(100)
                self.progress_status_label.config(text="Complete!")
                self.log_message(f"[SUCCESS] {sector} updated successfully")
                self.status_label.config(text="● Ready", bootstyle="success")
                logger.info("=" * 60)
                logger.info(f"UPDATE_SECTOR COMPLETE - {sector} successfully updated")
                logger.info("=" * 60)
                
                self.root.after(0, lambda: Messagebox.show_info(
                    f"{sector} sector sheet refreshed successfully!\n\nFile: MYBINIYOGEXCEL.xlsm\nSheet: {sector}",
                    "Update Complete"
                ))
            else:
                logger.warning(f"Sector update returned False for {sector}")
                self.progress_status_label.config(text="Failed")
                self.log_message(f"[ERROR] Failed to update {sector} sheet")
                self.status_label.config(text="● Error", bootstyle="danger")
                
                self.root.after(0, lambda: Messagebox.show_error(
                    f"Failed to update {sector} sector sheet.\nCheck the activity log for details.",
                    "Update Failed"
                ))
            
        except Exception as e:
            logger.error("=" * 60)
            logger.error(f"UPDATE_SECTOR FAILED - Exception occurred")
            logger.error(f"Sector: {sector}")
            logger.error(f"Error type: {type(e).__name__}")
            logger.error(f"Error message: {str(e)}")
            logger.error("=" * 60)
            import traceback
            logger.error("Full traceback:")
            logger.error(traceback.format_exc())
            
            self.progress_status_label.config(text="Error occurred")
            self.log_message(f"[ERROR] Error updating {sector}: {str(e)}")
            self.status_label.config(text="● Error", bootstyle="danger")
            self.root.after(0, lambda: Messagebox.show_error(f"Error updating sector:\n{str(e)}", "Error"))
            
        finally:
            logger.info("UPDATE_SECTOR thread cleanup - re-enabling button")
            self.root.after(0, lambda: self.update_btn.config(state="normal"))
            self.root.after(3000, lambda: self.progress_var.set(0))  # Reset progress after 3s
            logger.info("UPDATE_SECTOR thread exiting")
    
    def view_sector_data(self):
        """View sector data"""
        Messagebox.show_info("Feature coming soon!", "Info")
    
    def open_excel(self):
        """Open Excel file"""
        Messagebox.show_info("Feature coming soon!", "Info")
    
    # ===== UTILITY METHODS =====
    
    def log_message(self, message, level="INFO"):
        """Add message to log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {level}: {message}\n"
        
        self.log_text.insert(tk.END, formatted_message)
        self.log_text.see(tk.END)
        logger.info(message)
    
    def clear_log(self):
        """Clear the log"""
        self.log_text.delete("1.0", tk.END)
    
    def save_log(self):
        """Save log to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"logs/activity_log_{timestamp}.txt"
        
        try:
            with open(filename, 'w') as f:
                f.write(self.log_text.get("1.0", tk.END))
            Messagebox.show_info(f"Log saved to {filename}", "Success")
        except Exception as e:
            Messagebox.show_error(f"Failed to save log:\n{str(e)}", "Error")
    
    # ===== ADD COMPANY METHODS =====
    
    def get_screener_sectors(self):
        """Get available sectors from database (screener_sector column)"""
        try:
            # Get distinct screener sectors from database
            cursor = self.db.conn.cursor()
            cursor.execute("""
                SELECT DISTINCT screener_sector 
                FROM quarterly_data 
                WHERE screener_sector IS NOT NULL AND screener_sector != ''
                ORDER BY screener_sector
            """)
            sectors = [row[0] for row in cursor.fetchall()]
            
            if sectors:
                logger.info(f"Loaded {len(sectors)} sectors from database")
                return sectors
            else:
                # Fallback to some common sectors if database is empty
                logger.warning("No sectors found in database, using fallback list")
                return ["Banks", "IT - Services", "Pharmaceuticals & Biotechnology", "Automobiles"]
        except Exception as e:
            logger.error(f"Error loading sectors from database: {e}")
            return ["Banks", "IT - Services", "Pharmaceuticals & Biotechnology", "Automobiles"]
    
    def get_available_metrics_from_db(self):
        """Get available financial metrics from database"""
        try:
            cursor = self.db.conn.cursor()
            cursor.execute("""
                SELECT DISTINCT metric_name 
                FROM quarterly_data 
                WHERE metric_name IS NOT NULL AND metric_name != ''
                ORDER BY metric_name
            """)
            metrics = [row[0] for row in cursor.fetchall()]
            
            if metrics:
                logger.info(f"Loaded {len(metrics)} metrics from database")
                return metrics
            else:
                # Fallback list if database is empty
                return [
                    "Sales", "Sales Growth(YoY) %", "Sales Growth(QoQ) %",
                    "EPS in Rs", "EPS Growth(YoY) %", "EPS Growth(QoQ) %",
                    "OPM %", "Net Profit", "Operating Profit",
                    "Financing Margin %", "Gross NPA %"
                ]
        except Exception as e:
            logger.error(f"Error loading metrics from database: {e}")
            return [
                "Sales", "Sales Growth(YoY) %", "Sales Growth(QoQ) %",
                "EPS in Rs", "EPS Growth(YoY) %", "EPS Growth(QoQ) %",
                "OPM %", "Net Profit"
            ]
    
    def get_available_variables(self):
        """Convert metric names to variable names for formulas"""
        metrics = self.get_available_metrics_from_db()
        variables = []
        
        for metric in metrics:
            # Convert metric name to variable name
            var_name = metric.replace('Growth(YoY)', 'yoy').replace('Growth(QoQ)', 'qoq')\
                             .replace('(', '').replace(')', '').replace('%', 'percent')\
                             .replace(' in Rs', '').replace(' ', '_').lower()
            variables.append((metric, var_name))
        
        return variables
    
    def start_add_company(self):
        """Start adding a company"""
        sector = self.add_sector_var.get()
        ticker = self.ticker_var.get().strip().upper()
        
        logger.info("=" * 60)
        logger.info("START_ADD_COMPANY - User initiated add company")
        logger.info(f"Ticker requested: {ticker}")
        logger.info(f"Sector requested: {sector}")
        
        if not sector:
            logger.warning("Add company aborted: No sector selected")
            Messagebox.show_warning("Please select a sector", "Invalid Selection")
            return
        
        if not ticker:
            logger.warning("Add company aborted: No ticker entered")
            Messagebox.show_warning("Please enter a company ticker", "Invalid Input")
            return
        
        logger.info(f"Validation passed - proceeding with {ticker} in {sector}")
        
        # Confirm with OK/Cancel dialog
        result = Messagebox.okcancel(
            message=f"Add company '{ticker}' to sector '{sector}'?\n\n"
            "This will:\n• Scrape data from Screener.in\n• Add to database\n• Update the sector sheet",
            title="Confirm Add Company"
        )
        logger.info(f"User response to confirmation dialog: {result} (type: {type(result)})")
        
        # Check if user clicked Cancel (result will be "Cancel" or None)
        if not result or result == "Cancel":
            logger.info("Add company cancelled by user")
            return
        
        logger.info("User confirmed - starting background thread")
        self.add_company_btn.config(state="disabled")
        self.progress_var.set(0)
        self.progress_status_label.config(text="Starting company scraping...")
        self.status_label.config(text="● Adding...", bootstyle="warning")
        self.log_message(f"[ADD] Starting to add {ticker} to {sector} sector")
        
        # Run in thread
        thread = threading.Thread(target=self.add_company, args=(ticker, sector))
        thread.daemon = True
        thread.start()
        logger.info("Background thread started for add_company")
    
    def add_company(self, ticker, sector):
        """Add a new company (runs in background thread)"""
        logger.info("=" * 60)
        logger.info(f"ADD_COMPANY THREAD - Started for {ticker} in {sector}")
        logger.info("=" * 60)
        
        try:
            # Step 1: Import and initialize scraper
            logger.info("STEP 1: Importing enhanced_screener_scraper module")
            self.progress_var.set(5)
            self.progress_status_label.config(text=f"Scraping data for {ticker}...")
            self.log_message(f"[SCRAPE] Starting to scrape {ticker} from Screener.in")
            
            try:
                from enhanced_screener_scraper import EnhancedScreenerScraper
                logger.info("Successfully imported EnhancedScreenerScraper")
            except Exception as e:
                logger.error(f"Failed to import scraper: {e}")
                raise Exception(f"Failed to import scraper module: {e}")
            
            self.progress_var.set(15)
            self.progress_status_label.config(text="Initializing scraper...")
            logger.info("STEP 2: Initializing scraper instance")
            
            try:
                scraper = EnhancedScreenerScraper()
                logger.info("Scraper instance created successfully")
            except Exception as e:
                logger.error(f"Failed to create scraper instance: {e}")
                raise Exception(f"Failed to initialize scraper: {e}")
            
            self.progress_var.set(30)
            self.progress_status_label.config(text=f"Scraping quarterly data for {ticker}...")
            self.log_message(f"[SCRAPE] Fetching quarterly data for {ticker}")
            
            logger.info(f"STEP 3: Scraping data for ticker={ticker}, sector_override={sector}")
            logger.info(f"Calling scraper.get_company_data('{ticker}', sector_override='{sector}')")
            
            # Scrape the company (pass sector override)
            scraped_data = scraper.get_company_data(ticker, sector_override=sector)
            
            logger.info(f"Scraper returned: {type(scraped_data)}")
            
            if not scraped_data:
                logger.error(f"Scraper returned None/False for {ticker}")
                raise Exception(f"Failed to scrape data for {ticker} - company not found or no data available")
            
            logger.info(f"Successfully scraped data for {ticker}")
            logger.info(f"Company name: {scraped_data.company_name if hasattr(scraped_data, 'company_name') else 'N/A'}")
            logger.info(f"Sector from scraper: {scraped_data.sector if hasattr(scraped_data, 'sector') else 'N/A'}")
            logger.info(f"Number of quarters: {len(scraped_data.quarters) if hasattr(scraped_data, 'quarters') else 'N/A'}")
            
            self.progress_var.set(50)
            self.progress_status_label.config(text="Saving data to database...")
            self.log_message(f"[DATABASE] Saving {ticker} data to database")
            
            # Add to database
            logger.info("STEP 4: Inserting data into database")
            logger.info("Importing database_handler module")
            try:
                db = ScreenerDatabase()
                logger.info("Database connection established")
            except Exception as e:
                logger.error(f"Failed to connect to database: {e}")
                raise Exception(f"Database connection failed: {e}")
            
            logger.info(f"Calling db.insert_quarterly_data with 1 company data object")
            try:
                rows_inserted = db.insert_quarterly_data([scraped_data])
                logger.info(f"Successfully inserted {rows_inserted} rows into database")
            except Exception as e:
                logger.error(f"Failed to insert data: {e}")
                raise Exception(f"Database insertion failed: {e}")
            
            logger.info("Creating/updating database views")
            try:
                db.create_views()
                logger.info("Database views updated successfully")
            except Exception as e:
                logger.error(f"Failed to update views: {e}")
                raise Exception(f"Database view update failed: {e}")
            
            self.progress_var.set(70)
            self.progress_status_label.config(text=f"Appending {ticker} to {sector} sheet...")
            self.log_message(f"[EXCEL] Updating {sector} sheet in Excel")
            
            # Update the sector sheet (append only the new company)
            logger.info("STEP 5: Updating Excel sheet")
            logger.info("Importing trigger_scraping module")
            try:
                from trigger_scraping import update_sector_sheet_direct
                logger.info("Successfully imported update_sector_sheet_direct")
            except Exception as e:
                logger.error(f"Failed to import update function: {e}")
                raise Exception(f"Failed to import Excel update module: {e}")
            
            logger.info(f"Calling update_sector_sheet_direct(sector='{sector}', ticker='{ticker}')")
            success = update_sector_sheet_direct(sector, ticker=ticker)
            logger.info(f"update_sector_sheet_direct returned: {success}")
            
            self.progress_var.set(95)
            
            if success:
                logger.info(f"STEP 6: Excel update successful for {ticker}")
                self.progress_var.set(100)
                self.progress_status_label.config(text="Company added successfully!")
                self.log_message(f"[SUCCESS] Successfully added {ticker} to {sector} sector")
                self.status_label.config(text="● Ready", bootstyle="success")
                logger.info("=" * 60)
                logger.info(f"ADD_COMPANY COMPLETE - {ticker} successfully added")
                logger.info("=" * 60)
                
                # Clear input
                self.root.after(0, lambda: self.ticker_var.set(""))
                
                # Get company name
                company_name = ticker
                try:
                    if hasattr(scraped_data, 'company_name') and scraped_data.company_name:
                        company_name = scraped_data.company_name
                except:
                    pass
                
                # Check if this was a new sheet creation
                # (We can infer this from the workbook sheet list or log messages)
                success_msg = f"Company '{ticker}' added successfully!\n\n" \
                             f"Sector: {sector}\n" \
                             f"Company: {company_name}\n\n"
                
                # Add note about new sheet if applicable
                # The create_sector_sheet function in trigger_scraping.py logs this
                success_msg += "Note: If the sector sheet didn't exist, it was automatically created!\n\n"
                success_msg += "You can now open your Excel file to see the updated data."
                
                self.root.after(0, lambda: Messagebox.show_info(success_msg, "Company Added"))
                
                # Refresh sectors list
                self.root.after(0, lambda: self.load_available_sectors())
                
            else:
                logger.warning(f"Excel update returned False for {ticker}")
                logger.warning("Data was added to database but Excel sheet update failed")
                self.progress_status_label.config(text="Sheet update failed")
                self.log_message(f"[WARNING] Added {ticker} to database but sheet update failed")
                self.status_label.config(text="● Warning", bootstyle="warning")
                
                self.root.after(0, lambda: Messagebox.show_warning(
                    f"Company '{ticker}' was added to the database.\n\n"
                    f"However, the sector sheet update failed.\n\n"
                    f"You can try updating the sector manually from the 'Sector Updates' tab.",
                    "Partial Success"
                ))
            
        except Exception as e:
            error_msg = str(e)
            logger.error("=" * 60)
            logger.error(f"ADD_COMPANY FAILED - Exception occurred")
            logger.error(f"Ticker: {ticker}, Sector: {sector}")
            logger.error(f"Error type: {type(e).__name__}")
            logger.error(f"Error message: {error_msg}")
            logger.error("=" * 60)
            import traceback
            logger.error("Full traceback:")
            logger.error(traceback.format_exc())
            
            self.progress_status_label.config(text="Error occurred")
            self.progress_var.set(0)
            self.log_message(f"[ERROR] Failed to add {ticker}: {error_msg}")
            self.status_label.config(text="● Error", bootstyle="danger")
            
            self.root.after(0, lambda: Messagebox.show_error(
                f"Failed to add company '{ticker}':\n\n{error_msg}\n\n"
                f"Check the activity log for more details.",
                "Error"
            ))
        
        finally:
            logger.info("ADD_COMPANY thread cleanup - re-enabling button")
            self.root.after(0, lambda: self.add_company_btn.config(state="normal"))
            self.root.after(3000, lambda: self.progress_var.set(0))
            logger.info("ADD_COMPANY thread exiting")
    
    # ===== SETTINGS METHODS =====
    
    def refresh_sector_mappings(self):
        """Refresh the sector mappings treeview"""
        # Clear existing items
        for item in self.mapping_tree.get_children():
            self.mapping_tree.delete(item)
        
        # Load mappings from settings
        mappings = self.settings_manager.load_sector_mappings()
        
        # Add to treeview
        for screener_sector, workbook_sheet in sorted(mappings.items()):
            self.mapping_tree.insert("", tk.END, values=(screener_sector, workbook_sheet))
        
        self.log_message(f"[LOADED] Loaded {len(mappings)} sector mappings")
    
    def add_sector_mapping(self):
        """Add a new sector mapping"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Sector Mapping")
        dialog.geometry("450x200")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        ttk.Label(dialog, text="Screener.in Sector:", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, padx=15, pady=15, sticky=W)
        screener_var = tk.StringVar()
        screener_combo = SearchableCombobox(
            dialog,
            textvariable=screener_var,
            values=self.screener_sectors,
            width=30
        )
        screener_combo.grid(row=0, column=1, padx=15, pady=15)
        if self.screener_sectors:
            screener_combo.current(0)
        
        ttk.Label(dialog, text="Workbook Sheet:", font=("Segoe UI", 10, "bold")).grid(row=1, column=0, padx=15, pady=15, sticky=W)
        workbook_entry = ttk.Entry(dialog, width=33)
        workbook_entry.grid(row=1, column=1, padx=15, pady=15)
        
        def save_mapping():
            screener = screener_var.get().strip()
            workbook = workbook_entry.get().strip()
            
            if not screener or not workbook:
                Messagebox.show_warning("Please enter both Screener.in sector and Workbook sheet name.", "Invalid Input")
                return
            
            if self.settings_manager.add_sector_mapping(screener, workbook):
                Messagebox.show_info("Sector mapping added successfully!", "Success")
                self.refresh_sector_mappings()
                dialog.destroy()
            else:
                Messagebox.show_error("Failed to add sector mapping.", "Error")
        
        ttk.Button(dialog, text="💾 Save", command=save_mapping, bootstyle="success").grid(row=2, column=0, columnspan=2, pady=15)
        workbook_entry.focus()
    
    def edit_sector_mapping(self):
        """Edit selected sector mapping"""
        selected = self.mapping_tree.selection()
        if not selected:
            Messagebox.show_warning("Please select a mapping to edit.", "No Selection")
            return
        
        item = self.mapping_tree.item(selected[0])
        values = item['values']
        old_screener = values[0]
        old_workbook = values[1]
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Sector Mapping")
        dialog.geometry("450x180")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        ttk.Label(dialog, text="Screener.in Sector:", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, padx=15, pady=15, sticky=W)
        screener_entry = ttk.Entry(dialog, width=33)
        screener_entry.insert(0, old_screener)
        screener_entry.grid(row=0, column=1, padx=15, pady=15)
        screener_entry.config(state="readonly")
        
        ttk.Label(dialog, text="Workbook Sheet:", font=("Segoe UI", 10, "bold")).grid(row=1, column=0, padx=15, pady=15, sticky=W)
        workbook_entry = ttk.Entry(dialog, width=33)
        workbook_entry.insert(0, old_workbook)
        workbook_entry.grid(row=1, column=1, padx=15, pady=15)
        
        def save_mapping():
            workbook = workbook_entry.get().strip()
            
            if not workbook:
                Messagebox.show_warning("Please enter a workbook sheet name.", "Invalid Input")
                return
            
            # Delete old and add new
            self.settings_manager.delete_sector_mapping(old_screener)
            if self.settings_manager.add_sector_mapping(old_screener, workbook):
                Messagebox.show_info("Sector mapping updated successfully!", "Success")
                self.refresh_sector_mappings()
                dialog.destroy()
            else:
                Messagebox.show_error("Failed to update sector mapping.", "Error")
        
        ttk.Button(dialog, text="💾 Save", command=save_mapping, bootstyle="success").grid(row=2, column=0, columnspan=2, pady=15)
        workbook_entry.focus()
    
    def delete_sector_mapping(self):
        """Delete selected sector mapping"""
        selected = self.mapping_tree.selection()
        if not selected:
            Messagebox.show_warning("Please select a mapping to delete.", "No Selection")
            return
        
        item = self.mapping_tree.item(selected[0])
        screener_sector = item['values'][0]
        
        if Messagebox.show_question(f"Are you sure you want to delete the mapping for '{screener_sector}'?", "Confirm Delete"):
            if self.settings_manager.delete_sector_mapping(screener_sector):
                Messagebox.show_info("Sector mapping deleted successfully!", "Success")
                self.refresh_sector_mappings()
            else:
                Messagebox.show_error("Failed to delete sector mapping.", "Error")
    
    def load_formula_for_signal(self):
        """Load formula for selected signal type"""
        signal_type = self.formula_signal_var.get()
        formulas = self.settings_manager.load_formulas()
        
        if signal_type in formulas:
            formula = formulas[signal_type]
            self.formula_condition_text.delete(1.0, tk.END)
            self.formula_condition_text.insert(1.0, formula.get("condition", ""))
            self.formula_description_text.delete(1.0, tk.END)
            self.formula_description_text.insert(1.0, formula.get("description", ""))
    
    def save_formula(self):
        """Save the current formula"""
        signal_type = self.formula_signal_var.get()
        condition = self.formula_condition_text.get(1.0, tk.END).strip()
        description = self.formula_description_text.get(1.0, tk.END).strip()
        
        if not condition:
            Messagebox.show_warning("Please enter a condition.", "Invalid Input")
            return
        
        if self.settings_manager.update_formula(signal_type, condition, description):
            Messagebox.show_info("Formula saved successfully!", "Success")
            self.log_message(f"[SAVED] Formula for {signal_type} signal updated")
        else:
            Messagebox.show_error("Failed to save formula.", "Error")
    
    def reset_formula_to_default(self):
        """Reset formula to default"""
        signal_type = self.formula_signal_var.get()
        
        defaults = {
            "BUY": {
                "condition": "sales_yoy > 15 and eps_yoy > 10",
                "description": "Strong growth: Sales YoY > 15% AND EPS YoY > 10%"
            },
            "SELL": {
                "condition": "sales_yoy < -10 or eps_yoy < -10 or (sales_yoy < 0 and eps_yoy < 0)",
                "description": "Weak performance: Sales/EPS YoY < -10% OR both negative"
            },
            "HOLD": {
                "condition": "True",
                "description": "Default for moderate growth or insufficient data"
            },
            "OTHER": {
                "condition": "False",
                "description": "Uncategorized"
            }
        }
        
        if signal_type in defaults:
            default = defaults[signal_type]
            self.formula_condition_text.delete(1.0, tk.END)
            self.formula_condition_text.insert(1.0, default["condition"])
            self.formula_description_text.delete(1.0, tk.END)
            self.formula_description_text.insert(1.0, default["description"])
    
    def refresh_sectors_list(self):
        """Refresh the sectors list"""
        # Clear existing items
        for item in self.sectors_tree.get_children():
            self.sectors_tree.delete(item)
        
        # Get sectors from database
        try:
            cursor = self.db.conn.cursor()
            cursor.execute("""
                SELECT DISTINCT custom_sector, COUNT(DISTINCT ticker) as company_count
                FROM quarterly_data
                WHERE custom_sector IS NOT NULL
                GROUP BY custom_sector
                ORDER BY custom_sector
            """)
            sectors_data = cursor.fetchall()
            
            # Get sector mappings
            mappings = self.settings_manager.load_sector_mappings()
            
            # Add to treeview
            for sector, company_count in sectors_data:
                sheet_name = sector  # Custom sector is already the sheet name
                self.sectors_tree.insert("", tk.END, values=(sector, company_count, sheet_name))
            
            self.log_message(f"[LOADED] Loaded {len(sectors_data)} sectors")
        except Exception as e:
            logger.error(f"Error refreshing sectors list: {e}")
            Messagebox.show_error(f"Failed to load sectors: {e}", "Error")


def main():
    """Main entry point"""
    # Use modern theme
    root = ttk.Window(themename="cosmo")  # Options: cosmo, flatly, litera, minty, lumen, etc.
    app = ModernSectorUpdaterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

