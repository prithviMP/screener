#!/usr/bin/env python3
"""
Sector Sheet Updater Web GUI
A web-based GUI application to update Excel sector sheets from the database
"""

import streamlit as st
import sys
import os
import logging
from pathlib import Path
import time

# Add python_backend to path
sys.path.append(str(Path(__file__).parent / 'python_backend'))

from database_handler import ScreenerDatabase
import xlwings as xw

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Sector Sheet Updater",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database connection
@st.cache_resource
def get_database():
    """Get database connection (cached to avoid reconnecting)"""
    try:
        return ScreenerDatabase()
    except Exception as e:
        st.error(f"Failed to connect to database: {e}")
        st.stop()

def get_sectors(db):
    """Get all available sectors"""
    try:
        cursor = db.conn.cursor()
        cursor.execute("SELECT DISTINCT sector FROM quarterly_data ORDER BY sector")
        return [row[0] for row in cursor.fetchall()]
    except Exception as e:
        st.error(f"Failed to load sectors: {e}")
        return []

def get_companies_for_sector(db, sector):
    """Get all companies in a sector"""
    try:
        return db.get_sector_all_companies(sector)
    except Exception as e:
        st.error(f"Failed to load companies for sector {sector}: {e}")
        return []

def update_sector_sheet(db, sector_name, progress_callback=None):
    """Update sector sheet directly"""
    try:
        if progress_callback:
            progress_callback("Initializing update...")

        # Get sector data
        sector_data = db.get_sector_data_for_update(sector_name)
        companies_list = sector_data.get('companies', [])

        if not companies_list:
            if progress_callback:
                progress_callback(f"No companies found for sector {sector_name}")
            return False

        if progress_callback:
            progress_callback(f"Retrieved {len(companies_list)} companies for {sector_name}")

        # Open Excel workbook
        excel_path = Path(__file__).parent / "excel_frontend" / "MYBINIYOGEXCEL.xlsm"
        if not excel_path.exists():
            if progress_callback:
                progress_callback(f"Excel file not found at: {excel_path}")
            return False

        if progress_callback:
            progress_callback("Opening Excel workbook...")

        wb = xw.Book(str(excel_path))

        # Check if sector sheet exists
        if sector_name not in wb.sheet_names:
            if progress_callback:
                progress_callback(f"Sector sheet '{sector_name}' not found")
            return False

        ws = wb.sheets[sector_name]
        if progress_callback:
            progress_callback(f"Opened {sector_name} worksheet")

        # Clear existing data (keep headers)
        ws.range('A3:Z1000').clear_contents()
        if progress_callback:
            progress_callback("Cleared existing data")

        # Write data for each company
        current_row = 3  # Start after headers

        for i, company_data in enumerate(companies_list):
            ticker = company_data.get('ticker', '')
            company_name = company_data.get('company_name', '')
            metrics = company_data.get('metrics', {})

            if progress_callback:
                progress_callback(f"Writing data for {ticker} ({i+1}/{len(companies_list)})")

            # Company name in column A
            ws.range(f'A{current_row}').value = company_name

            # Get all quarters for this company
            quarters = []
            for metric_data in metrics.values():
                if isinstance(metric_data, dict):
                    quarters.extend(metric_data.keys())
            quarters = list(set(quarters))  # Remove duplicates
            quarters.sort()  # Sort chronologically

            # Write metric data
            metric_row = current_row
            metrics_list = ['Sales', 'Sales Growth(YoY) %', 'Sales Growth(QoQ) %',
                          'Expenses', 'Operating Profit', 'OPM %', 'Other Income',
                          'Interest', 'Depreciation', 'Profit before tax', 'Tax %',
                          'Net Profit', 'EPS in Rs', 'EPS Growth(YoY) %', 'EPS Growth(QoQ) %']

            for metric_name in metrics_list:
                if metric_name in metrics:
                    metric_data = metrics[metric_name]
                    if isinstance(metric_data, dict):
                        # Write metric name
                        ws.range(f'B{metric_row}').value = metric_name

                        # Write data for each quarter
                        for j, quarter in enumerate(quarters):
                            if quarter in metric_data:
                                col = chr(ord('C') + j)  # C, D, E, etc.
                                value = metric_data[quarter]
                                ws.range(f'{col}{metric_row}').value = value

                metric_row += 1

            # Move to next company (15 metrics per company + 2 blank rows)
            current_row += 15 + 2

        wb.save()
        if progress_callback:
            progress_callback(f"Successfully updated {sector_name} sector sheet")
        return True

    except Exception as e:
        if progress_callback:
            progress_callback(f"Error updating {sector_name} sector sheet: {e}")
        return False

def main():
    st.title("📊 Sector Sheet Updater")
    st.markdown("Update Excel sector sheets from the database without opening Excel")

    # Initialize database
    db = get_database()
    if not db:
        st.error("Could not connect to database")
        return

    # Sidebar for controls
    with st.sidebar:
        st.header("Settings")

        # Get available sectors
        sectors = get_sectors(db)
        if not sectors:
            st.error("No sectors found in database")
            return

        # Sector selection
        selected_sector = st.selectbox(
            "Select Sector",
            sectors,
            help="Choose the sector you want to update"
        )

        # Get companies for selected sector
        companies = get_companies_for_sector(db, selected_sector)

        if companies:
            st.subheader(f"Companies in {selected_sector}")
            st.write(f"Total: {len(companies)} companies")

            # Select all/none buttons
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Select All", key="select_all"):
                    st.session_state.selected_companies = companies
            with col2:
                if st.button("Select None", key="select_none"):
                    st.session_state.selected_companies = []

            # Company selection
            if 'selected_companies' not in st.session_state:
                st.session_state.selected_companies = companies  # Default to all selected

            selected_companies = st.multiselect(
                "Select Companies",
                companies,
                default=st.session_state.selected_companies,
                help="Choose which companies to include in the update"
            )
            st.session_state.selected_companies = selected_companies

            # Update button
            update_disabled = len(selected_companies) == 0
            if st.button("🚀 Update Sector Sheet", disabled=update_disabled, type="primary"):
                st.session_state.update_triggered = True
        else:
            st.error(f"No companies found for sector {selected_sector}")

    # Main content area
    st.header(f"Sector: {selected_sector}")

    if companies:
        # Show selected companies
        st.subheader("Selected Companies")
        if st.session_state.selected_companies:
            st.write(f"{len(st.session_state.selected_companies)} companies selected:")
            for company in st.session_state.selected_companies[:10]:  # Show first 10
                st.write(f"• {company}")
            if len(st.session_state.selected_companies) > 10:
                st.write(f"... and {len(st.session_state.selected_companies) - 10} more")
        else:
            st.warning("No companies selected")

        # Progress area
        if 'update_triggered' in st.session_state and st.session_state.update_triggered:
            st.session_state.update_triggered = False

            progress_bar = st.progress(0)
            status_text = st.empty()
            log_area = st.empty()

            log_messages = []

            def progress_callback(message):
                log_messages.append(message)
                status_text.text(message)
                log_area.code("\n".join(log_messages[-10:]))  # Show last 10 messages
                progress_bar.progress(min(1.0, len(log_messages) / 50))  # Estimate progress

            status_text.text("Starting update...")
            success = update_sector_sheet(db, selected_sector, progress_callback)

            progress_bar.progress(1.0)

            if success:
                status_text.success(f"✅ Sector {selected_sector} sheet updated successfully!")
                st.balloons()
            else:
                status_text.error("❌ Update failed. Check the log for details.")

    # Footer
    st.markdown("---")
    st.markdown("*Built with Streamlit • Direct Excel Integration*")

if __name__ == "__main__":
    main()