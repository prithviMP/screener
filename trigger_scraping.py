#!/usr/bin/env python3
"""
Trigger Scraping Script
This script is called by VBA when new tickers are added in Excel
"""

import sys
import os
import argparse
import logging
from pathlib import Path

# Add python_backend to path
sys.path.append(str(Path(__file__).parent / 'python_backend'))

from screener_scraper import ScreenerScraper
from enhanced_screener_scraper import EnhancedScreenerScraper
from enhanced_excel_integration import EnhancedExcelIntegration
from client_workbook_handler import ClientWorkbookHandler
from enhanced_client_workbook_handler import EnhancedClientWorkbookHandler
from database_handler import ScreenerDatabase
from python_backend.config import DATABASE_CONFIG
import xlwings as xw
import win32com.client as win32
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/trigger_scraping.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def scrape_new_tickers(tickers):
    """Scrape data for new tickers only"""
    
    logger.info("Triggered scraping for tickers: {}".format(tickers))
    
    # Check if we're working with client workbook
    client_workbook_path = Path("excel_frontend/MYBINIYOGEXCEL.xlsm")
    
    if client_workbook_path.exists():
        logger.info("Using client workbook integration")
        return scrape_for_client_workbook(tickers)
    else:
        logger.info("Using standard workbook integration")
        return scrape_for_standard_workbook(tickers)

def create_sector_sheet(workbook, sheet_name):
    """Create a new sector sheet with proper structure and headers
    
    Args:
        workbook: xlwings Workbook object
        sheet_name: Name for the new sheet
        
    Returns:
        xlwings Sheet object
    """
    logger.info("Creating new sector sheet: {}".format(sheet_name))
    
    # Add new sheet at the end
    ws = workbook.sheets.add(name=sheet_name, after=workbook.sheets[-1])
    
    # Set up headers and formatting
    # Row 1: Company header
    ws.range('A1').value = 'Company'
    ws.range('A1').font.bold = True
    ws.range('A1').color = (200, 220, 255)  # Light blue
    
    # Row 2: Quarter headers will be added dynamically when data is written
    ws.range('A2').value = 'Ticker'
    ws.range('A2').font.bold = True
    ws.range('A2').color = (200, 220, 255)
    
    # Set column widths
    ws.range('A:A').column_width = 25  # Company name column
    ws.range('B:Z').column_width = 12  # Data columns
    
    # Add metric labels (will be populated with actual data)
    metric_labels = [
        "Sales", "Sales Growth(YoY) %", "Sales Growth(QoQ) %",
        "Expenses", "Operating Profit", "OPM %", "Other Income", "Interest",
        "Depreciation", "Profit before tax", "Tax %", "Net Profit",
        "EPS in Rs", "EPS Growth(YoY) %", "EPS Growth(QoQ) %"
    ]
    
    # Freeze panes at B3 (freeze first 2 rows and first column)
    try:
        ws.activate()  # Make sure sheet is active
        ws.range('B3').select()  # Select cell B3
        workbook.app.api.ActiveWindow.FreezePanes = True
        logger.info("Freeze panes set successfully")
    except Exception as e:
        logger.warning(f"Could not set freeze panes: {e} (not critical, continuing...)")
    
    logger.info("Sector sheet '{}' created with {} metric types".format(sheet_name, len(metric_labels)))
    
    return ws


def _normalize_quarter_label(label):
    """Normalize quarter labels to a common format (e.g., 'Dec-21', 'Dec 2021' -> 'Dec-21')
    
    Args:
        label: Quarter label in various formats
        
    Returns:
        str: Normalized quarter label (e.g., 'Dec-21')
    """
    try:
        import re
        s = str(label).strip().replace('\u00a0', ' ').replace('/', '-').replace('–', '-').replace('--', '-')
        
        # Dictionary for month abbreviations
        months = {
            'JAN': 'Jan', 'FEB': 'Feb', 'MAR': 'Mar', 'APR': 'Apr', 'MAY': 'May', 'JUN': 'Jun',
            'JUL': 'Jul', 'AUG': 'Aug', 'SEP': 'Sep', 'SEPT': 'Sep', 'OCT': 'Oct', 'NOV': 'Nov', 'DEC': 'Dec'
        }
        
        # Split by space or hyphen
        parts = re.split(r'[\s-]+', s)
        mon = None
        yr = None
        
        for p in parts:
            up = p.upper()
            if up in months:
                mon = months[up]
            elif p.isdigit():
                y = int(p)
                # Handle 4-digit years (2021 -> 21) or 2-digit years (21 -> 21)
                yr = y % 100 if y > 100 else y
        
        if mon is not None and yr is not None:
            return f"{mon}-{yr:02d}"
    except Exception as e:
        logger.debug(f"Error normalizing quarter label '{label}': {e}")
    
    return str(label).strip()


def _col_num_to_letter(col_num):
    """Convert column number to Excel column letter (1->A, 2->B, ..., 27->AA, etc.)
    
    Args:
        col_num: Column number (1-based)
        
    Returns:
        str: Excel column letter(s)
    """
    result = ""
    while col_num > 0:
        col_num -= 1
        result = chr(ord('A') + (col_num % 26)) + result
        col_num //= 26
    return result


def _col_letter_to_num(col_letter):
    """Convert Excel column letter to column number (A->1, B->2, ..., AA->27, etc.)
    
    Args:
        col_letter: Excel column letter(s) (e.g., 'A', 'Z', 'AA', 'AB')
        
    Returns:
        int: Column number (1-based)
    """
    col_num = 0
    for char in col_letter:
        col_num = col_num * 26 + (ord(char) - ord('A') + 1)
    return col_num


def _get_quarter_column_mapping(ws):
    """Get mapping of normalized quarter labels to Excel column letters
    
    Reads quarter headers from row 2 and creates a mapping.
    
    Args:
        ws: xlwings Sheet object
        
    Returns:
        dict: Mapping of normalized quarter label -> column letter (e.g., {'Dec-21': 'C', 'Mar-22': 'D'})
    """
    quarter_to_column = {}
    try:
        # Read headers from row 2, starting from column C (column 3)
        for col_num in range(3, 100):  # Check columns C through CV (enough for many quarters)
            try:
                col_letter = _col_num_to_letter(col_num)
                header_val = ws.range(f'{col_letter}2').value
                
                if header_val is None or header_val == "":
                    # Stop if we hit an empty cell (assuming no gaps in headers)
                    # But continue a bit more in case there are gaps
                    continue
                
                # Normalize the header
                normalized = _normalize_quarter_label(header_val)
                quarter_to_column[normalized] = col_letter
                logger.debug(f"Mapped quarter header '{header_val}' (normalized: '{normalized}') to column {col_letter}")
            except Exception as e:
                logger.debug(f"Error reading column {col_num}: {e}")
                continue
    except Exception as e:
        logger.warning(f"Error creating quarter column mapping: {e}")
    
    return quarter_to_column


def _is_banking_sector(sector_name):
    """Check if a sector is a banking-related sector
    
    Args:
        sector_name: Name of the sector (case-insensitive check)
        
    Returns:
        bool: True if sector is banking-related, False otherwise
    """
    if not sector_name:
        return False
    
    sector_lower = sector_name.lower()
    banking_keywords = ['bank', 'banking', 'financial']
    
    return any(keyword in sector_lower for keyword in banking_keywords)


def _get_sector_specific_metrics(sector_name, settings_manager):
    """Get sector-specific visible metrics based on sector type
    
    For banking sectors, returns banking-specific metrics.
    For other sectors, returns global visible metrics configuration.
    
    Args:
        sector_name: Name of the sector
        settings_manager: SettingsManager instance
        
    Returns:
        List[str]: List of metric names to display
    """
    if _is_banking_sector(sector_name):
        # Banking-specific metrics configuration
        banking_metrics = [
            "Sales Growth(YoY) %",
            "Sales Growth(QoQ) %",
            "Financing Profit",  # Instead of Operating Profit
            "Financing Margin %",  # Instead of OPM %
            "EPS in Rs",
            "EPS Growth(YoY) %",
            "EPS Growth(QoQ) %",
            "Gross NPA %"  # Banking-specific metric
        ]
        logger.info("Using banking-specific metrics for sector: {}".format(sector_name))
        return banking_metrics
    else:
        # Use global visible metrics configuration for regular sectors
        try:
            visible_metrics_list = settings_manager.get_visible_metrics()
            logger.info("Using global visible metrics configuration for sector: {} ({} metrics)".format(
                sector_name, len(visible_metrics_list)))
            return visible_metrics_list
        except Exception as e:
            logger.warning("Failed to load visible metrics, using defaults: {}".format(e))
            # Default metrics for regular companies
            return ['Sales Growth(YoY) %', 'Sales Growth(QoQ) %', 'EPS in Rs', 
                   'EPS Growth(YoY) %', 'EPS Growth(QoQ) %']


def update_sector_sheet_direct(sector_name, ticker=None):
    """Simple, direct sector sheet update using xlwings

    Args:
        sector_name: Name of the sector (Screener.in sector name)
        ticker: Optional specific ticker to append. If None, updates entire sector.
    """
    if ticker:
        logger.info("Appending {} to {} sector sheet".format(ticker, sector_name))
    else:
        logger.info("Updating {} sector sheet directly".format(sector_name))

    try:
        # Initialize database
        db = ScreenerDatabase()
        
        # Get workbook sheet name from sector mapping
        try:
            from settings_manager import SettingsManager
            settings = SettingsManager()
            workbook_sheet_name = settings.get_sector_mapping(sector_name)
        except Exception as e:
            logger.debug("Failed to load sector mapping, using sector name as sheet name: {}".format(e))
            workbook_sheet_name = sector_name

        # Open Excel workbook
        wb = xw.Book('excel_frontend/MYBINIYOGEXCEL.xlsm')

        # Check if sector sheet exists, create if needed
        if workbook_sheet_name not in wb.sheet_names:
            logger.info("Sector sheet '{}' not found. Creating new sheet...".format(workbook_sheet_name))
            ws = create_sector_sheet(wb, workbook_sheet_name)
            logger.info("Created new sector sheet: {}".format(workbook_sheet_name))
        else:
            ws = wb.sheets[workbook_sheet_name]
            logger.info("Opened existing {} worksheet (mapped from {} sector)".format(workbook_sheet_name, sector_name))

        if ticker:
            # Append only the specific company
            raw_company_rows = db.get_sector_company_data(sector_name, ticker)
            if not raw_company_rows:
                logger.error("No data found for {} in {} sector".format(ticker, sector_name))
                return False

            logger.info("Retrieved {} data rows for {} in {}".format(len(raw_company_rows), ticker, sector_name))

            # Format the raw data into the expected structure (similar to get_sector_data_for_update)
            company_name = raw_company_rows[0].get('company_name', ticker)

            # Organize by metric
            metrics_dict = {}
            for row in raw_company_rows:
                metric_name = row.get('metric_name')
                quarter = row.get('quarter')
                metric_value = row.get('metric_value')

                if metric_name not in metrics_dict:
                    metrics_dict[metric_name] = {}

                metrics_dict[metric_name][quarter] = metric_value

            # Create formatted company data
            company_data = {
                'ticker': ticker,
                'company_name': company_name,
                'metrics': metrics_dict,
                'quarters': list(set(row.get('quarter') for row in raw_company_rows))
            }

            # Get visible metrics count to calculate proper row spacing
            try:
                from settings_manager import SettingsManager
                settings = SettingsManager()
                # Use sector-specific metrics
                visible_metrics_list = _get_sector_specific_metrics(sector_name, settings)
                visible_metrics_count = len(visible_metrics_list)
            except Exception:
                visible_metrics_count = 5  # Default: 5 key metrics
            
            # Find the next available row for a new company
            current_row = 3  # Start after headers
            company_block_size = visible_metrics_count + 2  # Visible metrics + 2 blank rows
            while True:
                existing_company_name = ws.range('A{}'.format(current_row)).value
                if existing_company_name is None or existing_company_name == "":
                    break  # Found empty row
                current_row += company_block_size  # Skip to next company block

            logger.info("Appending {} at row {}".format(ticker, current_row))

            # Set companies_list to just this single company
            companies_list = [company_data]
        else:
            # Update entire sector - clear and rewrite all
            # Get sector data
            sector_data = db.get_sector_data_for_update(sector_name)
            companies_list = sector_data.get('companies', [])
            logger.info("Retrieved {} companies for {}".format(len(companies_list), sector_name))

            # Clear existing data (keep headers)
            sheet_was_protected = False
            try:
                try:
                    if ws.api.ProtectContents:
                        logger.info("Sheet '%s' is protected; attempting to unprotect temporarily", workbook_sheet_name)
                        ws.api.Unprotect('')
                        sheet_was_protected = True
                except Exception as protect_error:
                    logger.warning("Could not verify/unprotect sheet '%s': %s", workbook_sheet_name, protect_error)
                ws.range('A3:ZZ1000').clear_contents()
                logger.info("Cleared existing data")
            except Exception as clear_error:
                logger.error(
                    "Failed to clear data range A3:ZZ1000 in sheet '%s' for sector '%s': %s",
                    workbook_sheet_name,
                    sector_name,
                    clear_error
                )
                raise
            finally:
                if sheet_was_protected:
                    try:
                        ws.api.Protect('')
                        logger.info("Re-protected sheet '%s' after clearing data", workbook_sheet_name)
                    except Exception as reprotect_error:
                        logger.warning("Could not re-protect sheet '%s': %s", workbook_sheet_name, reprotect_error)

            # Start from the beginning
            current_row = 3  # Start after headers

        # Write the company data (works for both single company append and multiple companies)
        for company_data in companies_list:
            ticker = company_data.get('ticker', '')
            company_name = company_data.get('company_name', '')
            metrics = company_data.get('metrics', {})

            logger.info("Writing data for {} at row {}".format(ticker, current_row))

            # Company name in column A
            ws.range('A{}'.format(current_row)).value = company_name

            # Get all quarters for this company
            quarters = []
            for metric_data in metrics.values():
                if isinstance(metric_data, dict):
                    quarters.extend(metric_data.keys())
            quarters = list(set(quarters))  # Remove duplicates
            quarters.sort()  # Sort chronologically
            logger.info("Found quarters in data: {}".format(quarters))
            
            # Get quarter column mapping from Excel headers (row 2)
            quarter_column_map = _get_quarter_column_mapping(ws)
            logger.info("Found {} quarter headers in Excel sheet".format(len(quarter_column_map)))
            
            # If no headers exist or some quarters are missing, create/update headers
            if not quarter_column_map or len(quarter_column_map) == 0:
                logger.info("No quarter headers found, creating them in row 2")
                # Start from column C (column 3)
                col_num = 3
                for quarter in quarters:
                    normalized = _normalize_quarter_label(quarter)
                    col_letter = _col_num_to_letter(col_num)
                    try:
                        ws.range('{}{}'.format(col_letter, 2)).value = quarter  # Write original format
                    except Exception as e:
                        logger.error(
                            "Failed to create quarter header '%s' (normalized '%s') at %s2 for sheet %s: %s",
                            quarter,
                            normalized,
                            col_letter,
                            workbook_sheet_name,
                            e
                        )
                        raise
                    quarter_column_map[normalized] = col_letter
                    logger.debug("Created header for quarter '{}' (normalized: '{}') in column {}".format(quarter, normalized, col_letter))
                    col_num += 1
            else:
                # Check if any quarters are missing and add them
                for quarter in quarters:
                    normalized = _normalize_quarter_label(quarter)
                    if normalized not in quarter_column_map:
                        # Find the next available column
                        # Convert existing column letters to numbers to find max
                        max_col_num = 2  # Start from column B (before C)
                        for col_letter in quarter_column_map.values():
                            col_num_val = _col_letter_to_num(col_letter)
                            max_col_num = max(max_col_num, col_num_val)
                        
                        col_num = max_col_num + 1
                        col_letter = _col_num_to_letter(col_num)
                        try:
                            ws.range('{}{}'.format(col_letter, 2)).value = quarter
                        except Exception as e:
                            logger.error(
                                "Failed to write quarter header '%s' (normalized '%s') at %s2 for sheet %s: %s",
                                quarter,
                                normalized,
                                col_letter,
                                workbook_sheet_name,
                                e
                            )
                            raise
                        quarter_column_map[normalized] = col_letter
                        logger.info("Added missing header for quarter '{}' (normalized: '{}') in column {}".format(quarter, normalized, col_letter))

            # Get sector-specific visible metrics
            try:
                from settings_manager import SettingsManager
                settings = SettingsManager()
                # Use sector-specific metrics (banking vs regular)
                visible_metrics_list = _get_sector_specific_metrics(sector_name, settings)
                logger.info("Using {} sector-specific metrics for {}".format(len(visible_metrics_list), sector_name))
            except Exception as e:
                logger.warning("Failed to load sector-specific metrics, using defaults: {}".format(e))
                # Fallback to default metrics
                if _is_banking_sector(sector_name):
                    visible_metrics_list = [
                        "Sales Growth(YoY) %", "Sales Growth(QoQ) %", "Financing Profit",
                        "Financing Margin %", "EPS in Rs", "EPS Growth(YoY) %",
                        "EPS Growth(QoQ) %", "Gross NPA %"
                    ]
                else:
                    visible_metrics_list = ['Sales Growth(YoY) %', 'Sales Growth(QoQ) %', 'EPS in Rs', 
                                         'EPS Growth(YoY) %', 'EPS Growth(QoQ) %']
            
            # Write metric data (only visible metrics)
            metric_row = current_row
            metrics_written = 0
            for metric_name in visible_metrics_list:
                if metric_name in metrics:
                    metric_data = metrics[metric_name]
                    if isinstance(metric_data, dict):
                        # Write metric name
                        ws.range('B{}'.format(metric_row)).value = metric_name

                        # Write data for each quarter - match with Excel column headers
                        for quarter in quarters:
                            if quarter in metric_data:
                                # Normalize the quarter to match with Excel headers
                                normalized_quarter = _normalize_quarter_label(quarter)
                                
                                # Find the correct column for this quarter
                                col_letter = quarter_column_map.get(normalized_quarter)
                                
                                if col_letter:
                                    value = metric_data[quarter]
                                    try:
                                        ws.range('{}{}'.format(col_letter, metric_row)).value = value
                                    except Exception as e:
                                        logger.error(
                                            "Failed writing value for sector %s, ticker %s, metric '%s', quarter '%s' at cell %s%s: %s",
                                            sector_name,
                                            ticker,
                                            metric_name,
                                            quarter,
                                            col_letter,
                                            metric_row,
                                            e
                                        )
                                        raise
                                    logger.debug("Wrote {} {}: {} to {}{}".format(metric_name, quarter, value, col_letter, metric_row))
                                else:
                                    logger.warning("No column found for quarter '{}' (normalized: '{}') in sheet headers".format(quarter, normalized_quarter))

                        metric_row += 1
                        metrics_written += 1

            logger.info("Wrote {} metrics for {}".format(metrics_written, company_name))
            
            # Move to next company (dynamic spacing based on visible metrics count)
            current_row += metrics_written + 2  # Visible metrics + 2 blank rows

        wb.save()
        logger.info("Successfully updated {} sector sheet (workbook sheet: {})".format(sector_name, workbook_sheet_name))

        # Also update ALL SIGNALS sheet with signal categorization
        try:
            _update_all_signals_sheet(wb)
            logger.info("Updated ALL SIGNALS sheet with categorized signals")
        except Exception as e:
            logger.warning("Failed to update ALL SIGNALS sheet: {}".format(e))

        return True

    except Exception as e:
        logger.error("Error updating {} sector sheet: {}".format(sector_name, e))
        return False

def _extract_metric_values(metrics_dict, metric_name, quarters_to_use=2):
    """Extract latest N quarters of a metric as list"""
    if metric_name not in metrics_dict:
        return []
    
    metric_data = metrics_dict[metric_name]
    if not isinstance(metric_data, dict):
        return []
    
    # Sort by quarter and get latest N values
    sorted_quarters = sorted(metric_data.keys(), reverse=True)
    values = []
    for quarter in sorted_quarters[:quarters_to_use]:
        if metric_data[quarter] is not None:
            values.append(metric_data[quarter])
    
    return values


def _evaluate_company_signals(company_data, settings_manager, evaluator, sector=None):
    """Evaluate signal formulas for a company and return signal type and details
    
    Uses sector-specific signal configurations if available, otherwise falls back to global defaults
    
    Args:
        company_data: Dict with company info and metrics
        settings_manager: SettingsManager instance
        evaluator: SignalEvaluator instance
        sector: Optional sector name for sector-specific configuration
        
    Returns:
        Tuple of (signal_type, reason, metrics_summary)
    """
    try:
        ticker = company_data.get('ticker', '')
        company_name = company_data.get('company_name', '')
        metrics = company_data.get('metrics', {})
        
        # Use sector from parameter or from company_data
        if not sector:
            sector = company_data.get('sector', '')
        
        # Get sector-specific configuration (falls back to global if no custom config)
        logger.debug("Loading signal configuration for sector: {}".format(sector if sector else 'global'))
        sector_config = settings_manager.get_sector_signal_config(sector) if sector else {}
        
        # Get quarters configuration (sector-specific or global)
        if sector_config and sector_config.get('enabled', False):
            quarters_config = sector_config.get('quarters', {})
            quarters_to_evaluate = quarters_config.get('count', 2)
            logger.info("Using sector-specific config for {}: {} quarters".format(sector, quarters_to_evaluate))
        else:
            # Fall back to global signal settings
            signal_settings = settings_manager.load_signal_settings()
            quarters_to_evaluate = signal_settings.get('quarters_to_evaluate', 2)
            logger.debug("Using global signal settings: {} quarters".format(quarters_to_evaluate))
        
        # Extract metrics for latest N quarters
        metrics_dict = {}
        
        # Growth metrics (use latest single value)
        metric_names = [
            'Sales Growth(YoY) %', 'Sales Growth(QoQ) %',
            'EPS Growth(YoY) %', 'EPS Growth(QoQ) %',
            'OPM %', 'Financing Margin %'
        ]
        
        for metric_name in metric_names:
            values = _extract_metric_values(metrics, metric_name, quarters_to_evaluate)
            if values:
                # Use average of last N quarters for evaluation
                avg_value = sum(values) / len(values)
                # Convert to simple variable name for formulas
                var_name = metric_name.replace('Growth(YoY)', 'yoy').replace('Growth(QoQ)', 'qoq')\
                                      .replace('(', '').replace(')', '').replace('%', 'percent')\
                                      .replace(' ', '_').lower()
                metrics_dict[var_name] = avg_value
        
        # Absolute metrics
        for metric_name in ['Sales', 'EPS in Rs', 'Net Profit', 'Operating Profit', 'Gross NPA %']:
            values = _extract_metric_values(metrics, metric_name, quarters_to_evaluate)
            if values:
                var_name = metric_name.replace(' in Rs', '').replace(' ', '_').lower()\
                                      .replace('_percent', '_percent').replace('gross_npa_%', 'gross_npa_percent')
                metrics_dict[var_name] = values[-1]  # Latest value
        
        # Check if we have minimum required metrics
        if not metrics_dict or len(metrics_dict) < 2:
            return 'OTHER', 'Insufficient data', {}
        
        logger.debug("Evaluating {} with metrics: {}".format(ticker, list(metrics_dict.keys())))
        
        # Get signals to evaluate - sector-specific or global
        signals_to_evaluate = []
        
        if sector_config and sector_config.get('enabled', False):
            # Use sector-specific signals
            sector_signals = sector_config.get('signals', {})
            
            # Sort by priority and filter enabled signals
            enabled_signals = [
                (name, data) for name, data in sector_signals.items()
                if data.get('enabled', True)
            ]
            enabled_signals.sort(key=lambda x: x[1].get('priority', 999))
            
            logger.info("Using {} sector-specific signals for {}".format(len(enabled_signals), sector))
            
            for signal_name, signal_data in enabled_signals:
                signals_to_evaluate.append({
                    'type': signal_name,
                    'formula': signal_data.get('formula', ''),
                    'description': signal_data.get('description', signal_data.get('formula', ''))
                })
        else:
            # Use global signals (legacy formulas)
            enabled_signal_types = settings_manager.get_enabled_signals()
            logger.debug("Using {} global signals".format(len(enabled_signal_types)))
            
            for signal_type in enabled_signal_types:
                formula_data = settings_manager.get_formula(signal_type)
                if formula_data:
                    signals_to_evaluate.append({
                        'type': signal_type,
                        'formula': formula_data.get('condition', ''),
                        'description': formula_data.get('description', '')
                    })
        
        # Evaluate each signal in priority order
        for signal_info in signals_to_evaluate:
            signal_type = signal_info['type']
            condition = signal_info['formula']
            description = signal_info['description']
            
            if not condition:
                continue
            
            try:
                # Evaluate formula with metrics
                result = evaluator.evaluate(condition, metrics_dict)
                
                if result:
                    # Signal triggered!
                    logger.info("Signal {} triggered for {}: {}".format(signal_type, ticker, description))
                    
                    # Prepare metrics summary for display
                    metrics_summary = {
                        'Sales Growth (YoY)': metrics_dict.get('sales_yoy_percent', 0),
                        'EPS Growth (YoY)': metrics_dict.get('eps_yoy_percent', 0),
                        'OPM %': metrics_dict.get('opm_percent', metrics_dict.get('financing_margin_percent', 0))
                    }
                    
                    return signal_type, description, metrics_summary
                    
            except Exception as e:
                logger.warning("Error evaluating formula for {} on {}: {}".format(signal_type, ticker, e))
                continue
        
        # No signal matched - return OTHER
        return 'OTHER', 'No matching criteria', {}
        
    except Exception as e:
        logger.error("Error evaluating signals for {}: {}".format(company_data.get('ticker', 'Unknown'), e))
        return 'OTHER', 'Evaluation error', {}


def _update_all_signals_sheet(wb):
    """Update ALL SIGNALS sheet with comprehensive signal evaluation"""
    try:
        logger.info("=" * 60)
        logger.info("UPDATING ALL SIGNALS SHEET - Starting comprehensive evaluation")
        logger.info("=" * 60)

        # Import required modules
        from settings_manager import SettingsManager
        from signal_evaluator import SignalEvaluator

        class _FormulaEvaluatorProxy:
            def __init__(self):
                self._inner = SignalEvaluator()

            def evaluate(self, formula, variables):
                return self._inner.evaluate_formula(formula, variables)
        
        settings_manager = SettingsManager()
        evaluator = _FormulaEvaluatorProxy()
        
        # Get all companies from all sectors in database
        db = ScreenerDatabase()
        
        # Get all sectors
        cursor = db.conn.cursor()
        cursor.execute("SELECT DISTINCT custom_sector FROM quarterly_data WHERE custom_sector IS NOT NULL")
        sectors = [row[0] for row in cursor.fetchall()]
        
        logger.info("Found {} sectors in database".format(len(sectors)))
        
        # Collect all companies from all sectors
        all_companies = []
        seen_tickers = set()
        
        for sector in sectors:
            sector_data = db.get_sector_data_for_update(sector)
            companies_list = sector_data.get('companies', [])
            
            for company_data in companies_list:
                ticker = company_data.get('ticker', '')
                # Avoid duplicates (same company in multiple sectors)
                if ticker and ticker not in seen_tickers:
                    company_data['sector'] = sector  # Add sector info
                    all_companies.append(company_data)
                    seen_tickers.add(ticker)

        if not all_companies:
            logger.warning("No companies found in database for signal evaluation")
            return

        logger.info("Evaluating signals for {} unique companies".format(len(all_companies)))

        # Evaluate signals for each company
        categorized_signals = {
            'BUY': [],
            'SELL': [],
            'HOLD': [],
            'OTHER': []
        }

        for company_data in all_companies:
            ticker = company_data.get('ticker', '')
            company_name = company_data.get('company_name', '')
            sector = company_data.get('sector', '')
            
            logger.debug("Evaluating {} (sector: {})...".format(ticker, sector))
            
            # Pass sector to use sector-specific signal configuration
            signal, reason, metrics = _evaluate_company_signals(company_data, settings_manager, evaluator, sector=sector)
            
            categorized_signals[signal].append({
                'company_name': company_name,
                'ticker': ticker,
                'sector': sector,
                'signal': signal,
                'reason': reason,
                'metrics': metrics
            })

        logger.info("Signal distribution: BUY={}, SELL={}, HOLD={}, OTHER={}".format(
            len(categorized_signals['BUY']),
            len(categorized_signals['SELL']),
            len(categorized_signals['HOLD']),
            len(categorized_signals['OTHER'])
        ))

        # Update ALL SIGNALS sheet
        if 'ALL SIGNALS' not in wb.sheet_names:
            logger.info("Creating ALL SIGNALS sheet...")
            ws = wb.sheets.add('ALL SIGNALS')
        else:
            ws = wb.sheets['ALL SIGNALS']

        # Clear existing data
        ws.range('A1:Z1000').clear_contents()
        
        # Write headers
        ws.range('A1').value = 'Signal'
        ws.range('B1').value = 'Company'
        ws.range('C1').value = 'Ticker'
        ws.range('D1').value = 'Sector'
        ws.range('E1').value = 'Reason'
        ws.range('F1').value = 'Sales Growth YoY%'
        ws.range('G1').value = 'EPS Growth YoY%'
        ws.range('H1').value = 'Margin %'
        
        # Format headers
        ws.range('A1:H1').font.bold = True
        ws.range('A1:H1').color = (200, 220, 255)
        
        current_row = 2

        # Write data for each signal category
        for signal_type in ['BUY', 'SELL', 'HOLD', 'OTHER']:
            companies = categorized_signals[signal_type]
            
            if companies:
                logger.info("Writing {} companies with {} signal".format(len(companies), signal_type))
                
                for company in companies:
                    ws.range('A{}'.format(current_row)).value = company['signal']
                    ws.range('B{}'.format(current_row)).value = company['company_name']
                    ws.range('C{}'.format(current_row)).value = company['ticker']
                    ws.range('D{}'.format(current_row)).value = company['sector']
                    ws.range('E{}'.format(current_row)).value = company['reason']
                    
                    # Write metrics if available
                    metrics = company.get('metrics', {})
                    if metrics:
                        ws.range('F{}'.format(current_row)).value = round(metrics.get('Sales Growth (YoY)', 0), 2)
                        ws.range('G{}'.format(current_row)).value = round(metrics.get('EPS Growth (YoY)', 0), 2)
                        ws.range('H{}'.format(current_row)).value = round(metrics.get('OPM %', 0), 2)
                    
                    current_row += 1

        # Set column widths
        ws.range('A:A').column_width = 10
        ws.range('B:B').column_width = 30
        ws.range('C:C').column_width = 15
        ws.range('D:D').column_width = 20
        ws.range('E:E').column_width = 40
        ws.range('F:H').column_width = 15
        
        # Freeze top row
        ws.range('A2').select()
        wb.app.api.ActiveWindow.FreezePanes = True

        logger.info("=" * 60)
        logger.info("ALL SIGNALS SHEET UPDATED SUCCESSFULLY")
        logger.info("Total companies: {}".format(len(all_companies)))
        logger.info("BUY: {}, SELL: {}, HOLD: {}, OTHER: {}".format(
            len(categorized_signals['BUY']),
            len(categorized_signals['SELL']),
            len(categorized_signals['HOLD']),
            len(categorized_signals['OTHER'])
        ))
        logger.info("=" * 60)

    except Exception as e:
        logger.error("Error updating ALL SIGNALS sheet: {}".format(e))
        import traceback
        logger.error("Full traceback:")
        logger.error(traceback.format_exc())
        raise

def scrape_for_client_workbook(tickers):
    """Scrape data for client workbook and database"""
    try:
        # Initialize components with enhanced scraper and handler
        scraper = EnhancedScreenerScraper()
        client_handler = EnhancedClientWorkbookHandler("excel_frontend/MYBINIYOGEXCEL.xlsm")
        
        # Initialize database if enabled
        db = None
        if DATABASE_CONFIG.get('enabled', False):
            try:
                db_path = DATABASE_CONFIG.get('database', 'screener_data.db')
                db = ScreenerDatabase(db_path)
                logger.info("Database initialized: {}".format(db_path))
            except Exception as e:
                logger.error("Failed to initialize database: {}".format(e))
        
        # Scrape data
        scraped_data = []
        for ticker in tickers:
            logger.info("Scraping data for {}".format(ticker))
            data = scraper.get_company_data(ticker)
            if data:
                scraped_data.append(data)
                logger.info("Successfully scraped data for {}".format(ticker))
            else:
                logger.warning("No data found for {}".format(ticker))
        
            if scraped_data:
                # Write to database first (primary storage)
                sectors_updated = set()
                if db:
                    try:
                        rows_inserted = db.insert_quarterly_data(scraped_data)
                        db.create_views()  # Create/update views for Excel queries
                        
                        # Collect sectors that need sheet updates
                        for data in scraped_data:
                            sector = data.sector if data.sector else db._get_sector(data.ticker)
                            sectors_updated.add(sector)
                        
                        db.close()
                        logger.info("Inserted {} rows into database".format(rows_inserted))
                    except Exception as e:
                        logger.error("Error writing to database: {}".format(e))
                        import traceback
                        logger.error(traceback.format_exc())
                
                # Write to Excel (dual-write mode for safety during transition)
                # Check if database is enabled - if yes, prefer database; still write to Excel as backup
                write_to_excel = True  # Keep Excel writing during transition period
                success = client_handler.process_scraped_data(
                    scraped_data, 
                    update_sector_sheets=False, 
                    update_dashboard=False,
                    write_to_database=False,  # Already wrote to DB above
                    write_to_excel=write_to_excel
                )
                
                if success:
                    logger.info("Client workbook updated (dual-write: DB + Excel)")
                    
                    # Trigger refresh of database connections in Excel
                    # Note: Sector sheets should now refresh from database via Power Query
                    try:
                        excel = win32.Dispatch("Excel.Application")
                        wb = None
                        for book in excel.Workbooks:
                            try:
                                if book.FullName.lower().endswith("excel_frontend\\mybiniyogexcel.xlsm"):
                                    wb = book
                                    break
                            except Exception:
                                continue
                        if wb is None:
                            wb = excel.Workbooks.Open(str(Path("excel_frontend/MYBINIYOGEXCEL.xlsm").resolve()))
                        
                        # Refresh database connections for Facts_Queries sheet (if using Power Query)
                        try:
                            wb.RefreshAll()
                            logger.info("Refreshed all database connections in Excel")
                        except Exception as e:
                            logger.debug("RefreshAll not needed or failed: {}".format(e))
                        
                        # Update sector sheets from database (incremental updates)
                        for sector in sectors_updated:
                            try:
                                excel.Run("PopulateSectorFromDatabase.UpdateSectorSheetFromDatabase", sector)
                                logger.info("Triggered incremental update for {} sector sheet from database".format(sector))
                            except Exception as e:
                                logger.warning("Could not update {} sector sheet via database: {}".format(sector, e))
                                # Fallback: Use old VBA method
                                try:
                                    for t in tickers:
                                        excel.Run("PopulateSectorFromFacts.PopulateSectorForTicker", t)
                                    logger.info("Used fallback VBA method for {}".format(sector))
                                except Exception as e2:
                                    logger.error("Fallback also failed: {}".format(e2))

                    except Exception as e:
                        logger.error("Unable to refresh Excel connections: {}".format(e))
                    return True
            else:
                logger.error("Failed to update client workbook")
                return False
        else:
            logger.warning("No data to process")
            return False
            
    except Exception as e:
        logger.error("Error in client workbook scraping: {}".format(e))
        import traceback
        logger.error(traceback.format_exc())
        return False

def scrape_for_standard_workbook(tickers):
    """Scrape data for standard workbook (original logic)"""
    
    # Initialize components
    scraper = ScreenerScraper()
    excel = EnhancedExcelIntegration()
    
    # Store excel instance globally for _write_data_to_open_workbook
    global excel_instance
    excel_instance = excel
    
    try:
        # Load Excel workbook
        if not excel.load_workbook():
            logger.error("Failed to load Excel workbook")
            return False
        
        # Scrape data for new tickers only
        scraped_data = scraper.scrape_multiple_companies(tickers)
        
        if scraped_data and len(scraped_data) > 0:
            logger.info("Successfully scraped {} tickers".format(len(scraped_data)))
            
            # Try to update open Excel workbook using xlwings
            try:
                logger.info("Attempting to update open Excel workbook...")
                app = xw.App()
                
                # Try to connect to existing workbook
                try:
                    wb = xw.Book('QuarterlyDataAutomation.xlsm')
                    logger.info("Connected to open Excel workbook")
                    
                    # Update Facts_Queries sheet
                    _write_data_to_open_workbook(wb, scraped_data)
                    
                    logger.info("Updated open Excel workbook successfully!")
                    
                except Exception as e:
                    logger.warning("Could not connect to open workbook: {}".format(e))
                    logger.info("Falling back to openpyxl method...")
                    
                    # Fallback to openpyxl (will fail if Excel is open)
                    excel.write_scraped_data(scraped_data)
                    excel.update_sector_sheets(scraped_data)
                    excel.update_dashboard(scraped_data)
                    excel.save_workbook()
                    
                finally:
                    app.quit()
                
                logger.info("Excel workbook updated successfully")
                return True
                
            except Exception as e:
                logger.error("Error updating Excel: {}".format(e))
                return False
        else:
            logger.warning("No data scraped for new tickers")
            return False
            
    except Exception as e:
        logger.error("Error in scrape_new_tickers: {}".format(e))
        return False

def _write_data_to_open_workbook(wb, scraped_data):
    """Write data directly to open Excel workbook using xlwings"""
    global excel_instance
    try:
        # Use the global excel instance for sector mapping
        # If not available, create a simple mapping
        if 'excel_instance' in globals() and excel_instance:
            def get_sector(ticker):
                return excel_instance.get_company_sector(ticker)
        else:
            # Fallback sector mapping
            sector_mapping = {
                'SWIGGY': 'FMCG', 'ZOMATO': 'FMCG', 'PAYTM': 'FinTech',
                'HDFCBANK': 'Banking', 'ICICIBANK': 'Banking', 'KOTAKBANK': 'Banking',
                'TCS': 'IT', 'INFY': 'IT', 'WIPRO': 'IT', 'HCLTECH': 'IT', 'TECHM': 'IT',
                'RELIANCE': 'Energy', 'ONGC': 'Energy',
                'HINDUNILVR': 'FMCG', 'ITC': 'FMCG', 'NESTLEIND': 'FMCG',
                'MARUTI': 'Auto', 'TATAMOTORS': 'Auto', 'ADANIENT': 'Energy'
            }
            
            def get_sector(ticker):
                return sector_mapping.get(ticker, 'Others')
        
        # Update Facts_Queries sheet
        if 'Facts_Queries' in wb.sheet_names:
            ws = wb.sheets['Facts_Queries']
            
            # Find the last row with data (start from row 1000 and go up)
            last_row = 2  # Default to row 2 (after header)
            for row_num in range(1000, 1, -1):
                if ws.range('A{}'.format(row_num)).value is not None:
                    last_row = row_num + 1
                    break

            logger.info("Found last row: {}. Appending new data...".format(last_row))
            
            # Write new data row by row, APPENDING to existing data
            current_row = last_row
            for data in scraped_data:
                # Write one row per quarter
                for i, quarter in enumerate(data.quarters):
                    # Check if this ticker/quarter combination already exists
                    exists = False
                    for check_row in range(2, current_row):
                        if (ws.range('A{}'.format(check_row)).value == data.ticker and
                            ws.range('D{}'.format(check_row)).value == quarter):
                            exists = True
                            break

                    # Only write if doesn't exist
                    if not exists:
                        ws.range('A{}'.format(current_row)).value = data.ticker
                        ws.range('B{}'.format(current_row)).value = data.company_name if data.company_name else "N/A"
                        ws.range('C{}'.format(current_row)).value = get_sector(data.ticker)
                        ws.range('D{}'.format(current_row)).value = quarter if quarter else "N/A"
                        
                        # Write Sales (always show even if 0)
                        if data.sales and i < len(data.sales):
                            ws.range(f'E{current_row}').value = data.sales[i]
                        else:
                            ws.range(f'E{current_row}').value = 0
                        
                        # Write EPS (can be empty for some companies)
                        if data.eps and i < len(data.eps):
                            ws.range(f'F{current_row}').value = data.eps[i]
                        else:
                            ws.range(f'F{current_row}').value = 0
                        
                        # Write Net Profit (can be empty for some companies)
                        if data.net_profit and i < len(data.net_profit):
                            ws.range(f'G{current_row}').value = data.net_profit[i]
                        else:
                            ws.range('G{}'.format(current_row)).value = 0

                        # Write timestamp
                        ws.range('H{}'.format(current_row)).value = data.scrape_timestamp if data.scrape_timestamp else datetime.now().isoformat()
                        
                        current_row += 1
            
            rows_added = current_row - last_row
            logger.info("Appended {} rows to Facts_Queries sheet. Total companies: {}".format(rows_added, len(scraped_data)))
        
        # Update sector sheets
        _update_sector_sheets_xlwings(wb, scraped_data, get_sector)
        
        # Update dashboard
        _update_dashboard_xlwings(wb, scraped_data, get_sector)
        
        # Refresh the workbook to show changes
        wb.save()
        logger.info("Saved changes to Excel workbook")
        
    except Exception as e:
        logger.error(f"Error writing to open workbook: {e}")
        import traceback
        logger.error(traceback.format_exc())

def _update_sector_sheets_xlwings(wb, scraped_data, get_sector):
    """Update sector-specific sheets (IT, Banking, Energy, etc.) using xlwings"""
    try:
        available_sectors = ['IT', 'Banking', 'Energy', 'FMCG', 'Auto', 'Pharma', 'Defence']
        
        # Group data by sector
        sector_data = {}
        for data in scraped_data:
            sector = get_sector(data.ticker)
            if sector not in sector_data:
                sector_data[sector] = []
            sector_data[sector].append(data)
        
        # Update each sector sheet
        for sector, companies in sector_data.items():
            if sector not in wb.sheet_names:
                logger.warning(f"Sector sheet '{sector}' not found, skipping")
                continue
            
            logger.info(f"Updating {sector} sheet with {len(companies)} companies")
            ws = wb.sheets[sector]
            
            # Find last row
            last_row = 2
            for row_num in range(1000, 1, -1):
                if ws.range(f'B{row_num}').value is not None:  # Check ticker column
                    last_row = row_num + 1
                    break
            
            # Append new companies (check for duplicates)
            current_row = last_row
            for company in companies:
                # Check if ticker already exists
                exists = False
                for check_row in range(2, last_row):
                    if ws.range(f'B{check_row}').value == company.ticker:
                        exists = True
                        break
                
                if not exists and company.quarters:
                    # Write company data
                    ws.range(f'A{current_row}').value = company.company_name
                    ws.range(f'B{current_row}').value = company.ticker
                    ws.range(f'C{current_row}').value = company.quarters[-1] if company.quarters else ""
                    
                    # Latest Sales
                    if company.sales:
                        ws.range(f'D{current_row}').value = company.sales[-1]
                        
                        # YoY Sales % (compare with 4 quarters ago if available)
                        if len(company.sales) >= 4:
                            try:
                                yoy_sales = ((company.sales[-1] - company.sales[-4]) / company.sales[-4] * 100) if company.sales[-4] != 0 else 0
                                ws.range(f'E{current_row}').value = f"={yoy_sales:.2f}%"
                            except:
                                ws.range(f'E{current_row}').value = "N/A"
                        else:
                            ws.range(f'E{current_row}').value = "N/A"
                        
                        # QoQ Sales % (compare with previous quarter if available)
                        if len(company.sales) >= 2:
                            try:
                                qoq_sales = ((company.sales[-1] - company.sales[-2]) / company.sales[-2] * 100) if company.sales[-2] != 0 else 0
                                ws.range(f'F{current_row}').value = f"={qoq_sales:.2f}%"
                            except:
                                ws.range(f'F{current_row}').value = "N/A"
                        else:
                            ws.range(f'F{current_row}').value = "N/A"
                    else:
                        ws.range(f'D{current_row}').value = 0
                        ws.range(f'E{current_row}').value = "N/A"
                        ws.range(f'F{current_row}').value = "N/A"
                    
                    # Latest EPS
                    if company.eps:
                        ws.range(f'G{current_row}').value = company.eps[-1]
                        
                        # YoY EPS % (compare with 4 quarters ago if available)
                        if len(company.eps) >= 4:
                            try:
                                yoy_eps = ((company.eps[-1] - company.eps[-4]) / company.eps[-4] * 100) if company.eps[-4] != 0 else 0
                                ws.range(f'H{current_row}').value = f"={yoy_eps:.2f}%"
                            except:
                                ws.range(f'H{current_row}').value = "N/A"
                        else:
                            ws.range(f'H{current_row}').value = "N/A"
                        
                        # QoQ EPS % (compare with previous quarter if available)
                        if len(company.eps) >= 2:
                            try:
                                qoq_eps = ((company.eps[-1] - company.eps[-2]) / company.eps[-2] * 100) if company.eps[-2] != 0 else 0
                                ws.range(f'I{current_row}').value = f"={qoq_eps:.2f}%"
                            except:
                                ws.range(f'I{current_row}').value = "N/A"
                        else:
                            ws.range(f'I{current_row}').value = "N/A"
                    else:
                        ws.range(f'G{current_row}').value = 0
                        ws.range(f'H{current_row}').value = "N/A"
                        ws.range(f'I{current_row}').value = "N/A"
                    
                    # Latest Net Profit
                    if company.net_profit:
                        ws.range(f'J{current_row}').value = company.net_profit[-1]
                    else:
                        ws.range(f'J{current_row}').value = 0
                    
                    # Generate signal
                    signal, reason = _generate_signal(company)
                    ws.range(f'K{current_row}').value = signal
                    ws.range(f'L{current_row}').value = reason
                    
                    # Color code signal
                    signal_cell = ws.range(f'K{current_row}')
                    if signal == "BUY":
                        signal_cell.color = (144, 238, 144)  # Light green
                    elif signal == "SELL":
                        signal_cell.color = (255, 182, 193)  # Light pink
                    else:
                        signal_cell.color = (255, 255, 224)  # Light yellow
                    
                    current_row += 1
            
            logger.info(f"Updated {sector} sheet")
        
        return True
        
    except Exception as e:
        logger.error(f"Error updating sector sheets: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False

def _update_dashboard_xlwings(wb, scraped_data, get_sector):
    """Update Dashboard sheet with newly added tickers using xlwings"""
    try:
        if 'Dashboard' not in wb.sheet_names:
            logger.warning("Dashboard sheet not found")
            return False
        
        logger.info("Updating Dashboard...")
        ws = wb.sheets['Dashboard']
        
        # Find last row
        last_row = 2
        for row_num in range(1000, 1, -1):
            if ws.range(f'B{row_num}').value is not None:  # Check ticker column
                last_row = row_num + 1
                break
        
        # Append new companies (check for duplicates)
        current_row = last_row
        for company in scraped_data:
            # Check if ticker already exists
            exists = False
            for check_row in range(2, last_row):
                if ws.range(f'B{check_row}').value == company.ticker:
                    exists = True
                    break
            
            if not exists:
                sector = get_sector(company.ticker)
                
                # Write company data
                ws.range(f'A{current_row}').value = company.company_name
                ws.range(f'B{current_row}').value = company.ticker
                ws.range(f'C{current_row}').value = sector
                
                if company.quarters:
                    ws.range(f'D{current_row}').value = company.quarters[-1]
                
                if company.sales:
                    ws.range(f'E{current_row}').value = company.sales[-1]
                else:
                    ws.range(f'E{current_row}').value = 0
                
                if company.eps:
                    ws.range(f'F{current_row}').value = company.eps[-1]
                else:
                    ws.range(f'F{current_row}').value = 0
                
                # Generate signal
                signal, reason = _generate_signal(company)
                ws.range(f'G{current_row}').value = signal
                ws.range(f'H{current_row}').value = reason
                
                # Color code signal
                signal_cell = ws.range(f'G{current_row}')
                if signal == "BUY":
                    signal_cell.color = (144, 238, 144)  # Light green
                elif signal == "SELL":
                    signal_cell.color = (255, 182, 193)  # Light pink
                else:
                    signal_cell.color = (255, 255, 224)  # Light yellow
                
                current_row += 1
        
        logger.info("Updated Dashboard successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error updating Dashboard: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False

def _generate_signal(company):
    """Generate BUY/HOLD/SELL signal based on financial metrics using formulas from settings"""
    try:
        if not company.sales or not company.eps:
            return "HOLD", "Insufficient data"
        
        # Calculate metrics
        sales_yoy = None
        eps_yoy = None
        sales_qoq = None
        eps_qoq = None
        
        # Calculate YoY metrics if we have at least 4 quarters
        if len(company.sales) >= 4:
            try:
                if company.sales[-4] != 0:
                    sales_yoy = ((company.sales[-1] - company.sales[-4]) / company.sales[-4] * 100)
            except:
                pass
        
        if len(company.eps) >= 4:
            try:
                if company.eps[-4] != 0:
                    eps_yoy = ((company.eps[-1] - company.eps[-4]) / company.eps[-4] * 100)
            except:
                pass
        
        # Calculate QoQ metrics if we have at least 2 quarters
        if len(company.sales) >= 2:
            try:
                if company.sales[-2] != 0:
                    sales_qoq = ((company.sales[-1] - company.sales[-2]) / company.sales[-2] * 100)
            except:
                pass
        
        if len(company.eps) >= 2:
            try:
                if company.eps[-2] != 0:
                    eps_qoq = ((company.eps[-1] - company.eps[-2]) / company.eps[-2] * 100)
            except:
                pass
        
        # Try to load formulas from settings
        try:
            from settings_manager import SettingsManager
            settings = SettingsManager()
            formulas = settings.load_formulas()
            
            # Create safe evaluation context
            safe_dict = {
                'sales_yoy': sales_yoy if sales_yoy is not None else 0,
                'eps_yoy': eps_yoy if eps_yoy is not None else 0,
                'sales_qoq': sales_qoq if sales_qoq is not None else 0,
                'eps_qoq': eps_qoq if eps_qoq is not None else 0,
                'True': True,
                'False': False
            }
            
            # Evaluate formulas in order: BUY, SELL, HOLD, OTHER
            for signal_type in ['BUY', 'SELL', 'HOLD', 'OTHER']:
                if signal_type in formulas:
                    condition = formulas[signal_type].get('condition', 'False')
                    description = formulas[signal_type].get('description', '')
                    
                    try:
                        # Safely evaluate the condition
                        result = eval(condition, {"__builtins__": {}}, safe_dict)
                        if result:
                            # Format description with actual values
                            if sales_yoy is not None and eps_yoy is not None:
                                formatted_desc = description.format(
                                    sales_yoy=sales_yoy,
                                    eps_yoy=eps_yoy,
                                    sales_qoq=sales_qoq if sales_qoq is not None else 0,
                                    eps_qoq=eps_qoq if eps_qoq is not None else 0
                                ) if '{' in description else description
                            else:
                                formatted_desc = description
                            
                            return signal_type, formatted_desc
                    except Exception as e:
                        logger.debug("Error evaluating formula for {}: {}".format(signal_type, e))
                        continue
            
        except Exception as e:
            logger.debug("Failed to load formulas from settings, using default logic: {}".format(e))
        
        # Fallback to default logic if formulas fail
        if sales_yoy is not None and eps_yoy is not None:
            if sales_yoy > 15 and eps_yoy > 10:
                return "BUY", "Strong growth: Sales {:.1f}%, EPS {:.1f}%".format(sales_yoy, eps_yoy)
            elif sales_yoy < -10 or eps_yoy < -10:
                return "SELL", "Weak performance: Sales {:.1f}%, EPS {:.1f}%".format(sales_yoy, eps_yoy)
            elif sales_yoy < 0 or eps_yoy < 0:
                return "SELL", "Negative growth: Sales {:.1f}%, EPS {:.1f}%".format(sales_yoy, eps_yoy)
            else:
                return "HOLD", "Moderate growth: Sales {:.1f}%, EPS {:.1f}%".format(sales_yoy, eps_yoy)
        elif sales_yoy is not None:
            if sales_yoy > 15:
                return "BUY", "Strong sales growth: {:.1f}%".format(sales_yoy)
            elif sales_yoy < -10:
                return "SELL", "Weak sales: {:.1f}%".format(sales_yoy)
            else:
                return "HOLD", "Sales growth: {:.1f}%".format(sales_yoy)
        else:
            return "HOLD", "Insufficient historical data"
            
    except Exception as e:
        logger.error("Error generating signal: {}".format(e))
        return "HOLD", "Error generating signal"

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Scrape new tickers from Screener.in')
    parser.add_argument('tickers', nargs='*', help='List of tickers to scrape')
    
    args = parser.parse_args()
    
    if not args.tickers:
        logger.error("No tickers provided")
        return 1
    
    logger.info(f"Starting scraping for: {', '.join(args.tickers)}")
    
    # Create logs directory
    Path('logs').mkdir(exist_ok=True)
    
    # Scrape the new tickers
    success = scrape_new_tickers(args.tickers)
    
    if success:
        logger.info("Scraping completed successfully")
        return 0
    else:
        logger.error("Scraping failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
