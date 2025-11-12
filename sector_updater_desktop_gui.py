#!/usr/bin/env python3
"""
Sector Sheet Updater Desktop GUI
A desktop application for updating Excel sector sheets with data from Screener.in
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import sys
import os
from pathlib import Path
import logging
from datetime import datetime

# Add python_backend to path
sys.path.append(str(Path(__file__).parent / 'python_backend'))

from database_handler import ScreenerDatabase
from settings_manager import SettingsManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/sector_updater_desktop_gui.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SectorUpdaterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sector Sheet Updater - Screener.in Data")
        self.root.geometry("900x700")
        self.root.resizable(True, True)

        # Initialize database
        try:
            self.db = ScreenerDatabase()
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error("Failed to initialize database: {}".format(e))
            messagebox.showerror("Database Error", "Failed to connect to database: {}".format(e))
            sys.exit(1)

        # Initialize settings manager
        self.settings_manager = SettingsManager()

        # Available sectors
        self.available_sectors = []
        self.screener_sectors = self.get_screener_sectors()

        self.setup_ui()
        self.load_available_sectors()
        self.populate_sector_dropdown()

    def get_screener_sectors(self):
        """Get available sectors from Screener.in"""
        try:
            # Complete list of sectors from Screener.in
            sectors = [
                "Aerospace & Defense",
                "Agricultural Food & other Products",
                "Agricultural, Commercial & Construction Vehicles",
                "Auto Components",
                "Automobiles",
                "Banks",
                "Beverages",
                "Capital Markets",
                "Cement & Cement Products",
                "Chemicals & Petrochemicals",
                "Cigarettes & Tobacco Products",
                "Commercial Services & Supplies",
                "Construction",
                "Consumable Fuels",
                "Consumer Durables",
                "Diversified",
                "Diversified FMCG",
                "Diversified Metals",
                "Electrical Equipment",
                "Engineering Services",
                "Entertainment",
                "Ferrous Metals",
                "Fertilizers & Agrochemicals",
                "Finance",
                "Financial Technology (Fintech)",
                "Food Products",
                "Gas",
                "Healthcare Equipment & Supplies",
                "Healthcare Services",
                "Household Products",
                "Industrial Manufacturing",
                "Industrial Products",
                "Insurance",
                "IT - Hardware",
                "IT - Services",
                "IT - Software",
                "Leisure Services",
                "Media",
                "Metals & Minerals Trading",
                "Minerals & Mining",
                "Non - Ferrous Metals",
                "Oil",
                "Other Construction Materials",
                "Other Consumer Services",
                "Other Utilities",
                "Paper, Forest & Jute Products",
                "Personal Products",
                "Petroleum Products",
                "Pharmaceuticals & Biotechnology",
                "Power",
                "Printing & Publication",
                "Realty",
                "Retailing",
                "Telecom - Equipment & Accessories",
                "Telecom - Services",
                "Textiles & Apparels",
                "Transport Infrastructure",
                "Transport Services"
            ]
            logger.info("Loaded {} sectors from Screener.in".format(len(sectors)))
            return sectors
        except Exception as e:
            logger.error("Error loading Screener sectors: {}".format(e))
            return ["IT - Services", "Banks", "Oil", "Food Products", "Automobiles"]  # Fallback

    def populate_sector_dropdown(self):
        """Populate the add company sector dropdown"""
        if hasattr(self, 'add_sector_combo'):
            self.add_sector_combo['values'] = self.screener_sectors
            if self.screener_sectors:
                self.add_sector_combo.current(0)

    def setup_ui(self):
        """Setup the user interface"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = ttk.Label(
            main_frame,
            text="Sector Sheet Updater",
            font=("Arial", 18, "bold")
        )
        title_label.pack(pady=(0, 20))

        # Subtitle
        subtitle_label = ttk.Label(
            main_frame,
            text="Update Excel sector sheets with Screener.in data",
            font=("Arial", 10)
        )
        subtitle_label.pack(pady=(0, 30))

        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

        # Tab 1: Update Existing Sectors
        update_tab = ttk.Frame(self.notebook)
        self.notebook.add(update_tab, text="Update Sectors")

        # Sector selection frame in update tab
        sector_frame = ttk.LabelFrame(update_tab, text="Select Sector to Update", padding="15")
        sector_frame.pack(fill=tk.X, pady=(10, 20))

        # Sector dropdown
        ttk.Label(sector_frame, text="Sector:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.sector_var = tk.StringVar()
        self.sector_combo = ttk.Combobox(
            sector_frame,
            textvariable=self.sector_var,
            state="readonly",
            width=40,
            font=("Arial", 10)
        )
        self.sector_combo.grid(row=0, column=1, padx=(15, 0), pady=5)

        # Update button
        self.update_button = ttk.Button(
            sector_frame,
            text="Refresh All Companies",
            command=self.start_update,
            state=tk.DISABLED
        )
        self.update_button.grid(row=1, column=0, columnspan=2, pady=(15, 0), ipadx=20, ipady=5)

        # Tab 2: Add New Companies
        add_tab = ttk.Frame(self.notebook)
        self.notebook.add(add_tab, text="Add Companies")

        # Add company frame
        add_frame = ttk.LabelFrame(add_tab, text="Add New Company", padding="15")
        add_frame.pack(fill=tk.X, pady=(10, 20))

        # Sector selection for new company
        ttk.Label(add_frame, text="Sector:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.add_sector_var = tk.StringVar()
        self.add_sector_combo = ttk.Combobox(
            add_frame,
            textvariable=self.add_sector_var,
            state="readonly",
            width=25,
            font=("Arial", 10)
        )
        self.add_sector_combo.grid(row=0, column=1, padx=(15, 0), pady=5)

        # Company ticker input
        ttk.Label(add_frame, text="Company Ticker:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.ticker_var = tk.StringVar()
        self.ticker_entry = ttk.Entry(
            add_frame,
            textvariable=self.ticker_var,
            width=27,
            font=("Arial", 10)
        )
        self.ticker_entry.grid(row=1, column=1, padx=(15, 0), pady=5)

        # Add company button
        self.add_button = ttk.Button(
            add_frame,
            text="Scrape & Add Company",
            command=self.start_add_company,
            state=tk.NORMAL
        )
        self.add_button.grid(row=2, column=0, columnspan=2, pady=(15, 0), ipadx=20, ipady=5)

        # Tab 3: Settings
        settings_tab = ttk.Frame(self.notebook)
        self.notebook.add(settings_tab, text="Settings")
        self.setup_settings_tab(settings_tab)

        # Progress frame
        progress_frame = ttk.LabelFrame(main_frame, text="Progress", padding="15")
        progress_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            variable=self.progress_var,
            maximum=100,
            length=400
        )
        self.progress_bar.pack(fill=tk.X, pady=(0, 10))

        # Status label
        self.status_var = tk.StringVar(value="Ready - Select a sector to begin")
        self.status_label = ttk.Label(
            progress_frame,
            textvariable=self.status_var,
            font=("Arial", 10),
            wraplength=600
        )
        self.status_label.pack(anchor=tk.W, pady=(0, 10))

        # Company count label
        self.company_count_var = tk.StringVar(value="")
        self.company_count_label = ttk.Label(
            progress_frame,
            textvariable=self.company_count_var,
            font=("Arial", 9),
            foreground="blue"
        )
        self.company_count_label.pack(anchor=tk.W)

        # Log area
        log_frame = ttk.LabelFrame(main_frame, text="Activity Log", padding="15")
        log_frame.pack(fill=tk.BOTH, expand=True)

        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            height=12,
            font=("Consolas", 9),
            wrap=tk.WORD
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # Footer
        footer_frame = ttk.Frame(main_frame)
        footer_frame.pack(fill=tk.X, pady=(10, 0))

        footer_label = ttk.Label(
            footer_frame,
            text="Built with Python & xlwings • Direct Excel Integration",
            font=("Arial", 8),
            foreground="gray"
        )
        footer_label.pack(side=tk.RIGHT)

        # Configure logging to also go to the GUI
        gui_handler = TextHandler(self.log_text)
        gui_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        logger.addHandler(gui_handler)

    def setup_settings_tab(self, parent):
        """Setup the Settings tab with three sections"""
        # Create a nested notebook for settings sections
        settings_notebook = ttk.Notebook(parent)
        settings_notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Section 1: Sector Mapping
        sector_mapping_frame = ttk.Frame(settings_notebook)
        settings_notebook.add(sector_mapping_frame, text="Sector Mapping")
        self.setup_sector_mapping_section(sector_mapping_frame)

        # Section 2: Formulas Management
        formulas_frame = ttk.Frame(settings_notebook)
        settings_notebook.add(formulas_frame, text="Formulas")
        self.setup_formulas_section(formulas_frame)

        # Section 3: Sectors Management
        sectors_frame = ttk.Frame(settings_notebook)
        settings_notebook.add(sectors_frame, text="Sectors")
        self.setup_sectors_section(sectors_frame)

    def setup_sector_mapping_section(self, parent):
        """Setup Sector Mapping section"""
        # Header
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(
            header_frame,
            text="Sector Mapping: Screener.in ↔ Workbook Sheets",
            font=("Arial", 12, "bold")
        ).pack(side=tk.LEFT)

        # Instructions
        instructions = ttk.Label(
            parent,
            text="Map Screener.in sector names to your Excel workbook sheet names",
            font=("Arial", 9),
            foreground="gray"
        )
        instructions.pack(anchor=tk.W, padx=10, pady=(0, 10))

        # Mapping list frame
        list_frame = ttk.LabelFrame(parent, text="Current Mappings", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Treeview for mappings
        columns = ("Screener Sector", "Workbook Sheet")
        self.mapping_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)
        self.mapping_tree.heading("Screener Sector", text="Screener.in Sector")
        self.mapping_tree.heading("Workbook Sheet", text="Workbook Sheet")
        self.mapping_tree.column("Screener Sector", width=200)
        self.mapping_tree.column("Workbook Sheet", width=200)

        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.mapping_tree.yview)
        self.mapping_tree.configure(yscrollcommand=scrollbar.set)

        self.mapping_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Add/Edit/Delete buttons frame
        buttons_frame = ttk.Frame(parent)
        buttons_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(
            buttons_frame,
            text="Add Mapping",
            command=self.add_sector_mapping
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            buttons_frame,
            text="Edit Mapping",
            command=self.edit_sector_mapping
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            buttons_frame,
            text="Delete Mapping",
            command=self.delete_sector_mapping
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            buttons_frame,
            text="Refresh",
            command=self.refresh_sector_mappings
        ).pack(side=tk.LEFT, padx=5)

        # Load mappings
        self.refresh_sector_mappings()

    def setup_formulas_section(self, parent):
        """Setup Formulas Management section"""
        # Header
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(
            header_frame,
            text="Signal Generation Formulas",
            font=("Arial", 12, "bold")
        ).pack(side=tk.LEFT)

        # Instructions
        instructions = ttk.Label(
            parent,
            text="Edit formulas for BUY/SELL/HOLD/OTHER signal generation.",
            font=("Arial", 9),
            foreground="gray"
        )
        instructions.pack(anchor=tk.W, padx=10, pady=(0, 5))
        
        # Variables reference
        vars_frame = ttk.LabelFrame(parent, text="Available Variables", padding="5")
        vars_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        vars_text = "sales_yoy: Year-over-Year Sales growth %\neps_yoy: Year-over-Year EPS growth %\nsales_qoq: Quarter-over-Quarter Sales growth %\neps_qoq: Quarter-over-Quarter EPS growth %"
        ttk.Label(
            vars_frame,
            text=vars_text,
            font=("Consolas", 8),
            foreground="darkblue",
            justify=tk.LEFT
        ).pack(anchor=tk.W, padx=5, pady=2)

        # Formula selection frame
        selection_frame = ttk.LabelFrame(parent, text="Select Signal Type", padding="10")
        selection_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(selection_frame, text="Signal Type:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.formula_signal_var = tk.StringVar(value="BUY")
        formula_combo = ttk.Combobox(
            selection_frame,
            textvariable=self.formula_signal_var,
            values=["BUY", "SELL", "HOLD", "OTHER"],
            state="readonly",
            width=20
        )
        formula_combo.grid(row=0, column=1, padx=5, pady=5)
        formula_combo.bind("<<ComboboxSelected>>", lambda e: self.load_formula_for_signal())

        # Formula editor frame
        editor_frame = ttk.LabelFrame(parent, text="Formula", padding="10")
        editor_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        ttk.Label(editor_frame, text="Condition:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(0, 5))
        self.formula_condition_text = scrolledtext.ScrolledText(editor_frame, height=5, font=("Consolas", 10))
        self.formula_condition_text.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        ttk.Label(editor_frame, text="Description:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(0, 5))
        self.formula_description_text = scrolledtext.ScrolledText(editor_frame, height=3, font=("Arial", 10))
        self.formula_description_text.pack(fill=tk.BOTH, expand=True)

        # Buttons frame
        formula_buttons_frame = ttk.Frame(parent)
        formula_buttons_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(
            formula_buttons_frame,
            text="Save Formula",
            command=self.save_formula
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            formula_buttons_frame,
            text="Reset to Default",
            command=self.reset_formula_to_default
        ).pack(side=tk.LEFT, padx=5)

        # Load initial formula
        self.load_formula_for_signal()

    def setup_sectors_section(self, parent):
        """Setup Sectors Management section"""
        # Header
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(
            header_frame,
            text="Sectors Management",
            font=("Arial", 12, "bold")
        ).pack(side=tk.LEFT)

        # Instructions
        instructions = ttk.Label(
            parent,
            text="View and manage all sectors. Company counts are shown from the database.",
            font=("Arial", 9),
            foreground="gray"
        )
        instructions.pack(anchor=tk.W, padx=10, pady=(0, 10))

        # Sectors list frame
        sectors_list_frame = ttk.LabelFrame(parent, text="Sectors", padding="10")
        sectors_list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Treeview for sectors
        sector_columns = ("Sector Name", "Companies", "Sheet Name")
        self.sectors_tree = ttk.Treeview(sectors_list_frame, columns=sector_columns, show="headings", height=12)
        self.sectors_tree.heading("Sector Name", text="Sector Name")
        self.sectors_tree.heading("Companies", text="Companies")
        self.sectors_tree.heading("Sheet Name", text="Sheet Name")
        self.sectors_tree.column("Sector Name", width=200)
        self.sectors_tree.column("Companies", width=100)
        self.sectors_tree.column("Sheet Name", width=200)

        # Scrollbar
        sector_scrollbar = ttk.Scrollbar(sectors_list_frame, orient=tk.VERTICAL, command=self.sectors_tree.yview)
        self.sectors_tree.configure(yscrollcommand=sector_scrollbar.set)

        self.sectors_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sector_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Buttons frame
        sectors_buttons_frame = ttk.Frame(parent)
        sectors_buttons_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(
            sectors_buttons_frame,
            text="Add Sector",
            command=self.add_sector_dialog
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            sectors_buttons_frame,
            text="Refresh",
            command=self.refresh_sectors_list
        ).pack(side=tk.LEFT, padx=5)

        # Load sectors
        self.refresh_sectors_list()

    def load_available_sectors(self):
        """Load sectors that have data in the database"""
        try:
            # Get custom sectors that actually have companies
            cursor = self.db.conn.cursor()
            cursor.execute("""
                SELECT DISTINCT custom_sector, COUNT(DISTINCT ticker) as company_count
                FROM quarterly_data
                WHERE custom_sector IS NOT NULL AND custom_sector != ''
                GROUP BY custom_sector
                ORDER BY custom_sector
            """)
            sector_data = cursor.fetchall()

            if sector_data:
                self.available_sectors = [row[0] for row in sector_data]
                sector_display = [f"{row[0]} ({row[1]} companies)" for row in sector_data]
                self.sector_combo['values'] = sector_display
                self.sector_combo.current(0)
                self.update_button.config(state=tk.NORMAL)

                # Store company counts for display
                self.sector_company_counts = {row[0]: row[1] for row in sector_data}

                logger.info(f"Loaded {len(sector_data)} custom workbook sectors with data")
                self.log_message(f"Loaded {len(sector_data)} custom workbook sectors from database")

                # Update company count for selected sector
                self.update_company_count()
            else:
                self.log_message("Warning: No sectors found in database. Please scrape some data first.")
                self.sector_combo['values'] = ["No data available"]
                self.sector_combo.current(0)

        except Exception as e:
            logger.error(f"Error loading sectors: {e}")
            self.log_message(f"❌ Error: Failed to load sectors - {e}")
            messagebox.showerror("Load Error", f"Failed to load sectors: {e}")

    def update_company_count(self):
        """Update the company count display for selected sector"""
        sector_text = self.sector_var.get()
        if sector_text and "(" in sector_text:
            sector_name = sector_text.split(" (")[0]
            if sector_name in self.sector_company_counts:
                count = self.sector_company_counts[sector_name]
                self.company_count_var.set(f"{count} companies in {sector_name} sector")
            else:
                self.company_count_var.set("")

    def on_sector_change(self, *args):
        """Handle sector selection change"""
        self.update_company_count()

    def start_update(self):
        """Start the sector update process in a separate thread"""
        sector_text = self.sector_var.get()
        if not sector_text or sector_text == "No data available":
            messagebox.showwarning("Invalid Selection", "Please select a valid sector.")
            return

        # Extract sector name from display text (remove company count)
        sector_name = sector_text.split(" (")[0] if " (" in sector_text else sector_text

        # Confirm update
        company_count = self.sector_company_counts.get(sector_name, 0)
        confirm_msg = f"Refresh {sector_name} sector sheet?\n\nThis will perform a FULL REFRESH and update data for all {company_count} companies.\n\n⚠️ Existing formatting will be preserved, but all data will be rewritten."
        if not messagebox.askyesno("Confirm Full Refresh", confirm_msg):
            return

        # Disable the update button during processing
        self.update_button.config(state=tk.DISABLED)
        self.progress_var.set(0)
        self.status_var.set("Starting sector sheet update...")
        self.company_count_var.set("")

        # Clear log
        self.log_text.delete(1.0, tk.END)

        # Start update in background thread
        update_thread = threading.Thread(target=self.update_sector_sheet, args=(sector_name,))
        update_thread.daemon = True
        update_thread.start()

    def start_add_company(self):
        """Start the add company process"""
        sector = self.add_sector_var.get()
        ticker = self.ticker_var.get().strip().upper()

        if not sector:
            messagebox.showwarning("Invalid Selection", "Please select a sector.")
            return

        if not ticker:
            messagebox.showwarning("Invalid Input", "Please enter a company ticker.")
            return

        # Confirm adding the company
        confirm_msg = f"Add company '{ticker}' to sector '{sector}'?\n\nThis will:\n• Scrape data from Screener.in\n• Add to database\n• Update the sector sheet"
        if not messagebox.askyesno("Confirm Add Company", confirm_msg):
            return

        # Disable the add button during processing
        self.add_button.config(state=tk.DISABLED)
        self.progress_var.set(0)
        self.status_var.set("Starting company scraping and addition...")
        self.company_count_var.set("")

        # Clear log
        self.log_text.delete(1.0, tk.END)

        # Start add company in background thread
        add_thread = threading.Thread(target=self.add_company, args=(ticker, sector))
        add_thread.daemon = True
        add_thread.start()

    def add_company(self, ticker, sector):
        """Add a new company (runs in background thread)"""
        try:
            self.progress_var.set(5)
            self.status_var.set(f"Scraping data for {ticker} from Screener.in...")

            logger.info(f"Starting to add company {ticker} in sector {sector}")

            # Import the scraper
            from enhanced_screener_scraper import EnhancedScreenerScraper

            self.progress_var.set(15)
            self.status_var.set("Initializing scraper...")

            # Create scraper and scrape the company
            scraper = EnhancedScreenerScraper()

            self.progress_var.set(30)
            self.status_var.set(f"Scraping quarterly data for {ticker}...")

            # Scrape the company (pass sector override)
            scraped_data = scraper.get_company_data(ticker, sector_override=sector)

            if not scraped_data:
                raise Exception(f"Failed to scrape data for {ticker} - company not found or no data available")

            self.progress_var.set(50)
            self.status_var.set("Saving data to database...")

            # Add to database
            db = ScreenerDatabase()
            # insert_quarterly_data expects a list, so wrap the single object
            db.insert_quarterly_data([scraped_data])
            db.create_views()

            self.progress_var.set(70)
            self.status_var.set(f"Appending {ticker} to {sector} sector sheet...")

            # Update the sector sheet (append only the new company)
            from trigger_scraping import update_sector_sheet_direct
            success = update_sector_sheet_direct(sector, ticker=ticker)

            self.progress_var.set(95)

            if success:
                self.progress_var.set(100)
                self.status_var.set("Successfully added {} to {} sector!".format(ticker, sector))
                logger.info("Successfully added {} to {} sector (appended to existing sheet)".format(ticker, sector))

                # Log to activity log
                self.log_message("Added {} to {} sector (appended to existing companies)".format(ticker, sector))
                self.log_message("Updated ALL SIGNALS sheet with categorized BUY/SELL/HOLD signals")

                # Clear the input fields
                self.root.after(0, lambda: self.ticker_var.set(""))

                # Get company name safely
                company_name = ticker  # Default to ticker
                try:
                    if hasattr(scraped_data, 'company_name') and scraped_data.company_name:
                        company_name = scraped_data.company_name
                except:
                    pass

                self.root.after(0, lambda: messagebox.showinfo(
                    "Company Added",
                    f"Company '{ticker}' added successfully!\n\n"
                    f"Sector: {sector}\n"
                    f"Company: {company_name}\n\n"
                    f"You can now open your Excel file to see the updated data."
                ))

                # Refresh the available sectors list
                self.root.after(0, lambda: self.load_available_sectors())

            else:
                self.status_var.set(f"Added {ticker} to database but failed to update sheet")
                logger.warning(f"Added {ticker} to database but sheet update failed")
                self.root.after(0, lambda: messagebox.showwarning(
                    "Partial Success",
                    f"Company '{ticker}' was added to the database.\n\n"
                    f"However, the sector sheet update failed.\n\n"
                    f"You can try updating the sector manually from the 'Update Sectors' tab."
                ))

        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error adding company {ticker}: {error_msg}")
            self.status_var.set(f"Error: {error_msg}")
            self.progress_var.set(0)
            self.root.after(0, lambda: messagebox.showerror(
                "Error",
                f"Failed to add company '{ticker}':\n\n{error_msg}\n\n"
                f"Check the activity log for more details."
            ))

        finally:
            # Re-enable the add button
            self.root.after(0, lambda: self.add_button.config(state=tk.NORMAL))

    def update_sector_sheet(self, sector_name):
        """Update the sector sheet (runs in background thread)"""
        try:
            self.progress_var.set(5)
            self.status_var.set(f"Querying database for {sector_name} sector...")

            logger.info(f"Starting sector sheet update for {sector_name}")

            # Import the update function
            from trigger_scraping import update_sector_sheet_direct

            self.progress_var.set(20)
            self.status_var.set("Retrieving company data...")

            # Call the update function (full refresh)
            success = update_sector_sheet_direct(sector_name)

            self.progress_var.set(95)

            if success:
                self.progress_var.set(100)
                self.status_var.set("Successfully refreshed {} sector sheet!".format(sector_name))
                logger.info("Successfully refreshed {} sector sheet (full update)".format(sector_name))

                # Log to activity log
                self.log_message("Refreshed {} sector sheet (full update)".format(sector_name))
                self.log_message("Updated ALL SIGNALS sheet with categorized BUY/SELL/HOLD signals")

                self.root.after(0, lambda: messagebox.showinfo(
                    "Update Complete",
                    "{} sector sheet refreshed successfully!\n\n"
                    "All company data has been updated.\n\n"
                    "File: MYBINIYOGEXCEL.xlsm\n"
                    "Sheet: {}".format(sector_name, sector_name)
                ))
            else:
                self.status_var.set("Failed to update {} sector sheet".format(sector_name))
                logger.error("Failed to update {} sector sheet".format(sector_name))
                self.root.after(0, lambda: messagebox.showerror(
                    "Update Failed",
                    "Failed to update {} sector sheet.\n\n"
                    "Please check the activity log for details.".format(sector_name)
                ))

        except Exception as e:
            logger.error("Error updating sector sheet: {}".format(e))
            self.status_var.set("Error: {}".format(str(e)))
            self.progress_var.set(0)
            self.root.after(0, lambda: messagebox.showerror(
                "Error",
                "An error occurred while updating the sector sheet:\n\n{}\n\n"
                "Check the activity log for more details.".format(str(e))
            ))

        finally:
            # Re-enable the update button
            self.root.after(0, lambda: self.update_button.config(state=tk.NORMAL))

    # Settings Tab Methods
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

    def add_sector_mapping(self):
        """Add a new sector mapping"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Sector Mapping")
        dialog.geometry("400x180")
        dialog.transient(self.root)
        dialog.grab_set()

        ttk.Label(dialog, text="Screener.in Sector:", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        screener_var = tk.StringVar()
        screener_combo = ttk.Combobox(
            dialog,
            textvariable=screener_var,
            values=self.screener_sectors,
            width=27,
            state="readonly"
        )
        screener_combo.grid(row=0, column=1, padx=10, pady=10)
        if self.screener_sectors:
            screener_combo.current(0)

        ttk.Label(dialog, text="Workbook Sheet:", font=("Arial", 10, "bold")).grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
        workbook_entry = ttk.Entry(dialog, width=30)
        workbook_entry.grid(row=1, column=1, padx=10, pady=10)

        def save_mapping():
            screener = screener_var.get().strip()
            workbook = workbook_entry.get().strip()
            
            if not screener or not workbook:
                messagebox.showwarning("Invalid Input", "Please enter both Screener.in sector and Workbook sheet name.")
                return
            
            if self.settings_manager.add_sector_mapping(screener, workbook):
                messagebox.showinfo("Success", "Sector mapping added successfully!")
                self.refresh_sector_mappings()
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to add sector mapping.")

        ttk.Button(dialog, text="Save", command=save_mapping).grid(row=2, column=0, columnspan=2, pady=10)
        workbook_entry.focus()

    def edit_sector_mapping(self):
        """Edit selected sector mapping"""
        selected = self.mapping_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a mapping to edit.")
            return
        
        item = self.mapping_tree.item(selected[0])
        values = item['values']
        old_screener = values[0]
        old_workbook = values[1]

        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Sector Mapping")
        dialog.geometry("400x150")
        dialog.transient(self.root)
        dialog.grab_set()

        ttk.Label(dialog, text="Screener.in Sector:", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        screener_entry = ttk.Entry(dialog, width=30)
        screener_entry.insert(0, old_screener)
        screener_entry.grid(row=0, column=1, padx=10, pady=10)
        screener_entry.config(state="readonly")

        ttk.Label(dialog, text="Workbook Sheet:", font=("Arial", 10, "bold")).grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
        workbook_entry = ttk.Entry(dialog, width=30)
        workbook_entry.insert(0, old_workbook)
        workbook_entry.grid(row=1, column=1, padx=10, pady=10)

        def save_mapping():
            workbook = workbook_entry.get().strip()
            
            if not workbook:
                messagebox.showwarning("Invalid Input", "Please enter a workbook sheet name.")
                return
            
            # Delete old and add new
            self.settings_manager.delete_sector_mapping(old_screener)
            if self.settings_manager.add_sector_mapping(old_screener, workbook):
                messagebox.showinfo("Success", "Sector mapping updated successfully!")
                self.refresh_sector_mappings()
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to update sector mapping.")

        ttk.Button(dialog, text="Save", command=save_mapping).grid(row=2, column=0, columnspan=2, pady=10)
        workbook_entry.focus()

    def delete_sector_mapping(self):
        """Delete selected sector mapping"""
        selected = self.mapping_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a mapping to delete.")
            return
        
        item = self.mapping_tree.item(selected[0])
        screener_sector = item['values'][0]
        
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete the mapping for '{}'?".format(screener_sector)):
            if self.settings_manager.delete_sector_mapping(screener_sector):
                messagebox.showinfo("Success", "Sector mapping deleted successfully!")
                self.refresh_sector_mappings()
            else:
                messagebox.showerror("Error", "Failed to delete sector mapping.")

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
            messagebox.showwarning("Invalid Input", "Please enter a condition.")
            return
        
        if self.settings_manager.update_formula(signal_type, condition, description):
            messagebox.showinfo("Success", "Formula saved successfully!")
            self.log_message("Formula for {} signal updated".format(signal_type))
        else:
            messagebox.showerror("Error", "Failed to save formula.")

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
                SELECT DISTINCT sector, COUNT(DISTINCT ticker) as company_count
                FROM quarterly_data
                WHERE sector IS NOT NULL
                GROUP BY sector
                ORDER BY sector
            """)
            sectors_data = cursor.fetchall()
            
            # Get sector mappings
            mappings = self.settings_manager.load_sector_mappings()
            
            # Add to treeview
            for sector, company_count in sectors_data:
                sheet_name = mappings.get(sector, sector)
                self.sectors_tree.insert("", tk.END, values=(sector, company_count, sheet_name))
        except Exception as e:
            logger.error("Error refreshing sectors list: {}".format(e))
            messagebox.showerror("Error", "Failed to load sectors: {}".format(e))

    def add_sector_dialog(self):
        """Show dialog to add a new sector"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Sector")
        dialog.geometry("400x120")
        dialog.transient(self.root)
        dialog.grab_set()

        ttk.Label(dialog, text="Sector Name:", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        sector_entry = ttk.Entry(dialog, width=30)
        sector_entry.grid(row=0, column=1, padx=10, pady=10)

        def save_sector():
            sector_name = sector_entry.get().strip()
            
            if not sector_name:
                messagebox.showwarning("Invalid Input", "Please enter a sector name.")
                return
            
            if self.settings_manager.add_sector(sector_name):
                messagebox.showinfo("Success", "Sector added successfully!")
                self.refresh_sectors_list()
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to add sector or sector already exists.")

        ttk.Button(dialog, text="Save", command=save_sector).grid(row=1, column=0, columnspan=2, pady=10)
        sector_entry.focus()

    def log_message(self, message):
        """Add a message to the log"""
        logger.info(message)

class TextHandler(logging.Handler):
    """Custom logging handler that writes to a tkinter text widget"""

    def __init__(self, text_widget):
        super().__init__()
        self.text_widget = text_widget

    def emit(self, record):
        msg = self.format(record)
        self.text_widget.insert(tk.END, msg + '\n')
        self.text_widget.see(tk.END)  # Scroll to the end

def main():
    """Main entry point"""
    # Create logs directory
    Path('logs').mkdir(exist_ok=True)

    # Create the GUI application
    root = tk.Tk()
    app = SectorUpdaterApp(root)

    # Bind sector change event
    app.sector_var.trace_add("write", app.on_sector_change)

    # Start the GUI event loop
    root.mainloop()

if __name__ == "__main__":
    main()
