#!/usr/bin/env python3
"""Test signal categorization functionality"""

import sys
sys.path.append('.')

from database_handler import ScreenerDatabase

def test_signal_categorization():
    """Test the signal categorization logic"""

    # Get database connection
    db = ScreenerDatabase()

    # Get all companies data
    all_companies_data = db.get_sector_data_for_update("IT")
    companies_list = all_companies_data.get('companies', [])

    print("Found {} companies in database".format(len(companies_list)))

    # Generate signals for each company
    categorized_signals = {
        'BUY': [],
        'SELL': [],
        'HOLD': [],
        'OTHER': []
    }

    for company_data in companies_list:
        ticker = company_data.get('ticker', '')
        company_name = company_data.get('company_name', '')
        metrics = company_data.get('metrics', {})

        # Create a mock company object for signal generation
        class MockCompany:
            def __init__(self, ticker, company_name, sales, eps):
                self.ticker = ticker
                self.company_name = company_name
                self.sales = sales or []
                self.eps = eps or []

        # Extract sales and EPS data
        sales_data = []
        eps_data = []

        if 'Sales' in metrics:
            sales_dict = metrics['Sales']
            if isinstance(sales_dict, dict):
                # Sort by quarter and get values
                sorted_quarters = sorted(sales_dict.keys())
                sales_data = [sales_dict[q] for q in sorted_quarters if sales_dict[q] is not None]

        if 'EPS in Rs' in metrics:
            eps_dict = metrics['EPS in Rs']
            if isinstance(eps_dict, dict):
                # Sort by quarter and get values
                sorted_quarters = sorted(eps_dict.keys())
                eps_data = [eps_dict[q] for q in sorted_quarters if eps_dict[q] is not None]

        print("Company: {} ({}) - Sales: {}, EPS: {}".format(company_name, ticker, len(sales_data), len(eps_data)))

        if sales_data or eps_data:
            mock_company = MockCompany(ticker, company_name, sales_data, eps_data)

            # Simple signal generation logic
            signal = "HOLD"  # Default

            if len(sales_data) >= 4 and len(eps_data) >= 4:
                try:
                    sales_yoy = ((sales_data[-1] - sales_data[-4]) / sales_data[-4] * 100) if sales_data[-4] != 0 else 0
                    eps_yoy = ((eps_data[-1] - eps_data[-4]) / eps_data[-4] * 100) if eps_data[-4] != 0 else 0

                    if sales_yoy > 15 and eps_yoy > 10:
                        signal = "BUY"
                    elif sales_yoy < -10 or eps_yoy < -10:
                        signal = "SELL"
                    elif sales_yoy < 0 or eps_yoy < 0:
                        signal = "SELL"

                    print("  YoY - Sales: {:.1f}%, EPS: {:.1f}% -> {}".format(sales_yoy, eps_yoy, signal))
                except:
                    print("  Error calculating YoY metrics")
            else:
                print("  Insufficient data for signal generation")

            categorized_signals[signal].append({
                'company_name': company_name,
                'ticker': ticker,
                'signal': signal
            })

    # Print summary
    print("\n=== SIGNAL CATEGORIZATION SUMMARY ===")
    for signal_type in ['BUY', 'SELL', 'HOLD', 'OTHER']:
        companies = categorized_signals[signal_type]
        print("{}: {} companies".format(signal_type, len(companies)))
        for company in companies:
            print("  - {} ({})".format(company['company_name'], company['ticker']))

if __name__ == "__main__":
    test_signal_categorization()
