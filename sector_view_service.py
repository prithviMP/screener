"""
Sector View Service

Provides data retrieval and evaluation utilities for the GUI "Views" pages.
Fetches sector/company quarterly data, computes signals, and evaluates
custom formulas on demand.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, Any

from datetime import datetime
from pathlib import Path

from database_handler import ScreenerDatabase
from settings_manager import SettingsManager
from signal_evaluator import SignalEvaluator
from trigger_scraping import _evaluate_company_signals
import xlwings as xw


logger = logging.getLogger(__name__)


MONTH_ORDER = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4,
    "may": 5, "jun": 6, "jul": 7, "aug": 8,
    "sep": 9, "sept": 9, "oct": 10, "nov": 11, "dec": 12,
}


@dataclass
class CompanySignalResult:
    ticker: str
    company_name: str
    sector: str
    signal: str
    reason: str
    summary: Dict[str, Any]
    variables: Dict[str, Any]
    passed: bool


class FormulaEvaluatorAdapter:
    """Adapter that exposes an evaluate() method compatible with trigger_scraping."""

    def __init__(self):
        self._signal_evaluator = SignalEvaluator()

    def evaluate(self, formula: str, variables: Dict[str, Any]) -> bool:
        return self._signal_evaluator.evaluate_formula(formula, variables)


class SectorViewService:
    """
    Service that aggregates sector/company data for view pages.

    Responsibilities:
      - Fetch latest N quarters of metrics per company in a sector
      - Evaluate default BUY/SELL/HOLD/OTHER signals
      - Evaluate custom formulas across one or more sectors
    """

    def __init__(
        self,
        db: Optional[ScreenerDatabase] = None,
        settings: Optional[SettingsManager] = None,
        evaluator: Optional[FormulaEvaluatorAdapter] = None,
    ):
        self.db = db or ScreenerDatabase()
        self.settings = settings or SettingsManager()
        self.evaluator = evaluator or FormulaEvaluatorAdapter()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def get_sector_overview(
        self,
        sector: str,
        quarters_limit: int = 12,
        include_signals: bool = True,
        selected_quarters: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Retrieve latest quarterly data and signal summary for a sector.

        Returns structure:
        {
            "sector": "...",
            "quarters": [...],            # ordered oldest → newest
            "companies": [
                {
                    "ticker": "...",
                    "company_name": "...",
                    "latest_quarter": "...",
                    "metrics": { metric_name: {quarter: value, ...}, ... },
                    "signal": "BUY",
                    "signal_reason": "...",
                    "signal_summary": {...}
                },
                ...
            ]
        }
        """
        logger.info("Loading sector overview for %s (limit=%s quarters)", sector, quarters_limit)

        sector_data = self.db.get_sector_data_for_update(sector)

        if not sector_data:
            logger.warning("No data found for sector: %s", sector)
            return {"sector": sector, "quarters": [], "companies": []}

        available_quarters = sector_data.get("quarters", [])
        if selected_quarters:
            selected_quarters = self._normalize_selected_quarters(
                available_quarters,
                selected_quarters
            )
        else:
            selected_quarters = self._select_latest_quarters(available_quarters, quarters_limit)

        if not selected_quarters:
            logger.warning("Sector %s has no quarters after filtering", sector)

        companies_payload = []

        for company in sector_data.get("companies", []):
            ticker = company.get("ticker", "")
            company_name = company.get("company_name", ticker)
            metrics = company.get("metrics", {})

            filtered_metrics = self._filter_metrics_to_quarters(metrics, selected_quarters)
            latest_quarter = selected_quarters[-1] if selected_quarters else None

            company_payload = {
                "ticker": ticker,
                "company_name": company_name,
                "metrics": filtered_metrics,
                "quarters": selected_quarters,
                "latest_quarter": latest_quarter,
            }

            if include_signals:
                signal_type, reason, summary = self._evaluate_signal_for_company(
                    sector=sector,
                    ticker=ticker,
                    company_name=company_name,
                    metrics=filtered_metrics,
                )
                company_payload.update(
                    {
                        "signal": signal_type,
                        "signal_reason": reason,
                        "signal_summary": summary,
                    }
                )

            companies_payload.append(company_payload)

        return {
            "sector": sector,
            "quarters": selected_quarters,
            "companies": companies_payload,
        }

    def evaluate_custom_formula(
        self,
        formula: str,
        sector: Optional[str] = None,
        quarters_limit: int = 4,
        tickers: Optional[List[str]] = None,
        evaluation_mode: str = "latest_n",
        custom_quarters: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Evaluate a custom formula for companies in one or more sectors.

        Returns structure:
        {
            "formula": "...",
            "quarters_limit": 4,
            "sector": "Optional sector or ALL",
            "results": [
                {
                    "ticker": "...",
                    "company_name": "...",
                    "sector": "...",
                    "passed": True/False,
                    "variables": {...},
                    "latest_quarter": "...",
                },
                ...
            ]
        }
        """
        target_sectors = [sector] if sector else self.db.get_all_custom_sectors()
        results: List[Dict[str, Any]] = []

        logger.info(
            "Evaluating custom formula across %d sector(s): %s",
            len(target_sectors),
            target_sectors,
        )

        for sector_name in target_sectors:
            selected_quarters = None
            if evaluation_mode == "custom" and custom_quarters:
                selected_quarters = self._normalize_selected_quarters(
                    self.get_available_quarters(sector_name),
                    custom_quarters
                )

            overview = self.get_sector_overview(
                sector_name,
                quarters_limit=quarters_limit,
                include_signals=False,
                selected_quarters=selected_quarters
            )

            for company in overview.get("companies", []):
                if tickers and company["ticker"] not in tickers:
                    continue

                metrics = company.get("metrics", {})
                variables = self._prepare_metric_variables(
                    metrics,
                    quarters_to_use=quarters_limit,
                    custom_quarters=selected_quarters,
                    evaluation_mode=evaluation_mode
                )

                if not variables:
                    passed = False
                else:
                    try:
                        passed = bool(self.evaluator.evaluate(formula, variables))
                    except Exception as exc:
                        logger.error(
                            "Error evaluating custom formula for %s (%s): %s",
                            company["ticker"],
                            sector_name,
                            exc,
                        )
                        passed = False

                results.append(
                    {
                        "ticker": company["ticker"],
                        "company_name": company["company_name"],
                        "sector": sector_name,
                        "passed": passed,
                        "variables": variables,
                        "latest_quarter": company.get("latest_quarter"),
                    }
                )

        return {
            "formula": formula,
            "quarters_limit": quarters_limit,
            "sector": sector or "ALL",
            "evaluation_mode": evaluation_mode,
            "custom_quarters": custom_quarters or [],
            "results": results,
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _select_latest_quarters(self, quarters: List[str], limit: int) -> List[str]:
        if not quarters:
            return []

        sorted_quarters = sorted(quarters, key=self._quarter_sort_key, reverse=True)
        limited = sorted_quarters[:limit]
        # Return oldest → newest for display
        return list(reversed(limited))

    def _quarter_sort_key(self, quarter: str) -> Tuple[int, int]:
        if not quarter:
            return (0, 0)

        sanitized = quarter.replace("-", " ").strip()
        parts = [p for p in sanitized.split(" ") if p]

        if not parts:
            return (0, 0)

        # Handle formats like "Sep 2024" or "Sep 24"
        month_token = parts[0][:3].lower()
        month_index = MONTH_ORDER.get(month_token, 0)

        try:
            year_token = parts[-1]
            if len(year_token) == 2:
                # Convert YY to YYYY (assume 2000s)
                year = 2000 + int(year_token)
            else:
                year = int(year_token)
        except ValueError:
            year = 0

        return (year, month_index)

    def _filter_metrics_to_quarters(
        self, metrics: Dict[str, Dict[str, Any]], quarters: List[str]
    ) -> Dict[str, Dict[str, Any]]:
        if not metrics or not quarters:
            return {}

        filtered: Dict[str, Dict[str, Any]] = {}
        quarter_set = set(quarters)

        for metric_name, quarter_values in metrics.items():
            if not isinstance(quarter_values, dict):
                continue

            filtered_values = {
                quarter: quarter_values.get(quarter)
                for quarter in quarters
                if quarter in quarter_set
            }

            if any(value is not None for value in filtered_values.values()):
                filtered[metric_name] = filtered_values

        return filtered

    def _collect_metric_values(
        self,
        metrics: Dict[str, Dict[str, Any]],
        metric_name: str,
        quarters_to_use: int,
        custom_quarters: Optional[List[str]] = None,
        evaluation_mode: str = "latest_n",
    ) -> List[Any]:
        metric_series = metrics.get(metric_name)
        if not metric_series or not isinstance(metric_series, dict):
            return []

        if custom_quarters:
            values = []
            for quarter in custom_quarters:
                if quarter in metric_series and metric_series[quarter] is not None:
                    values.append(metric_series[quarter])
            return values

        sorted_quarters = sorted(metric_series.keys(), key=self._quarter_sort_key, reverse=True)
        limit = 1 if evaluation_mode == "latest_1" else quarters_to_use
        values: List[Any] = []
        for quarter in sorted_quarters:
            if metric_series[quarter] is not None:
                values.append(metric_series[quarter])
            if len(values) >= limit:
                break
        return values

    def _evaluate_signal_for_company(
        self,
        sector: str,
        ticker: str,
        company_name: str,
        metrics: Dict[str, Dict[str, Any]],
    ) -> Tuple[str, str, Dict[str, Any]]:
        if not metrics:
            return "OTHER", "No data", {}

        company_data = {
            "ticker": ticker,
            "company_name": company_name,
            "metrics": metrics,
            "sector": sector,
        }

        return _evaluate_company_signals(
            company_data,
            self.settings,
            self.evaluator,
            sector=sector,
        )

    def _prepare_metric_variables(
        self,
        metrics: Dict[str, Dict[str, Any]],
        quarters_to_use: int,
        custom_quarters: Optional[List[str]] = None,
        evaluation_mode: str = "latest_n",
    ) -> Dict[str, Any]:
        if not metrics:
            return {}

        variables: Dict[str, Any] = {}

        growth_metrics = [
            "Sales Growth(YoY) %",
            "Sales Growth(QoQ) %",
            "EPS Growth(YoY) %",
            "EPS Growth(QoQ) %",
            "OPM %",
            "Financing Margin %",
        ]

        for metric_name in growth_metrics:
            values = self._collect_metric_values(
                metrics,
                metric_name,
                quarters_to_use,
                custom_quarters=custom_quarters,
                evaluation_mode=evaluation_mode,
            )
            if values:
                avg_value = sum(values) / len(values)
                var_name = (
                    metric_name.replace("Growth(YoY)", "yoy")
                    .replace("Growth(QoQ)", "qoq")
                    .replace("(", "")
                    .replace(")", "")
                    .replace("%", "percent")
                    .replace(" ", "_")
                    .lower()
                )
                variables[var_name] = avg_value

        absolute_metrics = [
            ("Sales", "sales"),
            ("EPS in Rs", "eps"),
            ("Net Profit", "net_profit"),
            ("Operating Profit", "operating_profit"),
            ("Gross NPA %", "gross_npa_percent"),
        ]

        for metric_name, var_suffix in absolute_metrics:
            values = self._collect_metric_values(
                metrics,
                metric_name,
                quarters_to_use,
                custom_quarters=custom_quarters,
                evaluation_mode=evaluation_mode,
            )
            if values:
                variables[var_suffix] = values[-1]

        return variables
    
    def get_available_quarters(self, sector: Optional[str] = None) -> List[str]:
        """Return ordered list of quarters for a sector or all data."""
        cursor = self.db.conn.cursor()
        if sector:
            cursor.execute(
                """
                SELECT DISTINCT quarter
                FROM quarterly_data
                WHERE custom_sector = ?
            """,
                (sector,),
            )
        else:
            cursor.execute(
                """
                SELECT DISTINCT quarter
                FROM quarterly_data
            """
            )
        quarters = [row[0] for row in cursor.fetchall() if row[0]]
        return sorted(quarters, key=self._quarter_sort_key)

    def _normalize_selected_quarters(
        self,
        available_quarters: List[str],
        requested_quarters: List[str],
    ) -> List[str]:
        """Return sorted intersection of available and requested quarters."""
        available_set = set(available_quarters)
        filtered = [q for q in requested_quarters if q in available_set]
        return sorted(filtered, key=self._quarter_sort_key)

    # ------------------------------------------------------------------
    # Excel export helpers
    # ------------------------------------------------------------------
    def export_dashboard_results_to_excel(
        self,
        results: List[Dict[str, Any]],
        metadata: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Write dashboard results to ALL SIGNALS sheet in the Excel workbook."""
        if not results:
            raise ValueError("No dashboard results to export")

        workbook_path = self._resolve_workbook_path()
        logger.info("Exporting dashboard results to Excel: %s", workbook_path)

        app = None
        try:
            app = xw.apps.active
        except Exception:
            app = None

        if app:
            wb = None
            for book in app.books:
                if Path(book.fullname).resolve() == workbook_path.resolve():
                    wb = book
                    break
            if not wb:
                wb = app.books.open(str(workbook_path))
        else:
            app = xw.App(visible=False)
            wb = app.books.open(str(workbook_path))

        try:
            sheet_name = "ALL SIGNALS"
            if sheet_name not in wb.sheet_names:
                ws = wb.sheets.add(sheet_name)
            else:
                ws = wb.sheets[sheet_name]

            ws.range("A1:Z2000").clear_contents()

            timestamp = metadata.get("timestamp") or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ws.range("A1").value = "Signal Dashboard Export"
            ws.range("A1").font.bold = True
            ws.range("A2").value = f"Generated: {timestamp}"
            ws.range("A3").value = f"Sector Filter: {metadata.get('sector_filter', 'All')}"
            ws.range("A4").value = f"Signal Filter: {metadata.get('signal_filter', 'All')}"
            ws.range("A5").value = f"Evaluation Mode: {metadata.get('evaluation_mode', 'latest_n')}"

            quarter_window = self._describe_quarter_window(
                metadata.get("evaluation_mode", "latest_n"),
                metadata.get("quarters"),
                metadata.get("custom_quarters"),
            )
            ws.range("B5").value = f"Quarter Window: {quarter_window}"

            formula = metadata.get("formula", "").strip()
            if formula:
                ws.range("A6").value = "Formula:"
                ws.range("B6").value = formula

            tickers = metadata.get("tickers") or []
            if tickers:
                ws.range("A7").value = "Tickers:"
                ws.range("B7").value = ", ".join(tickers)

            headers = [
                "Signal",
                "Company",
                "Ticker",
                "Sector",
                "Latest Quarter",
                "Result Mode",
                "Quarter Window",
                "Formula Result",
                "Reason / Details",
            ]
            ws.range("A9").value = headers
            ws.range("A9:I9").font.bold = True
            ws.range("A9:I9").color = (200, 220, 255)

            start_row = 10
            for idx, entry in enumerate(results):
                row = start_row + idx
                quarter_window_value = quarter_window
                entry_mode = entry.get("mode", metadata.get("result_mode", "signals"))

                ws.range(f"A{row}").value = entry.get("signal", "")
                ws.range(f"B{row}").value = entry.get("company_name", "")
                ws.range(f"C{row}").value = entry.get("ticker", "")
                ws.range(f"D{row}").value = entry.get("sector", "")
                ws.range(f"E{row}").value = entry.get("latest_quarter", "")
                ws.range(f"F{row}").value = entry_mode.upper()
                ws.range(f"G{row}").value = quarter_window_value
                ws.range(f"H{row}").value = entry.get("formula_result") or entry.get("signal", "")
                ws.range(f"I{row}").value = entry.get("reason", "")

            ws.range("A:A").column_width = 12
            ws.range("B:B").column_width = 30
            ws.range("C:C").column_width = 14
            ws.range("D:D").column_width = 18
            ws.range("E:E").column_width = 14
            ws.range("F:F").column_width = 16
            ws.range("G:G").column_width = 20
            ws.range("H:H").column_width = 16
            ws.range("I:I").column_width = 60

            ws.range("A10").select()
            try:
                wb.app.api.ActiveWindow.FreezePanes = True
            except Exception:
                pass

            wb.save()
            logger.info("Dashboard export completed successfully.")
            return {
                "workbook": str(workbook_path),
                "sheet": sheet_name,
                "rows_written": len(results),
            }
        finally:
            if app and not app.visible:
                wb.close()
                app.quit()

    def _describe_quarter_window(
        self,
        mode: str,
        quarters: Optional[int],
        custom_quarters: Optional[List[str]],
    ) -> str:
        if mode == "latest_1":
            return "Latest quarter"
        if mode == "custom":
            if custom_quarters:
                return ", ".join(custom_quarters)
            return "Custom quarters (not set)"
        quarters = quarters or 1
        return f"Last {quarters} quarter(s)"

    def _resolve_workbook_path(self) -> Path:
        candidates = [
            Path("excel_frontend/MYBINIYOGEXCEL.xlsm"),
            Path("excel_frontend/QuarterlyDataAutomation.xlsm"),
        ]
        for candidate in candidates:
            if candidate.exists():
                return candidate.resolve()
        raise FileNotFoundError("Could not locate Excel workbook. Checked: {}".format(
            ", ".join(str(p) for p in candidates)
        ))


__all__ = [
    "SectorViewService",
    "CompanySignalResult",
]

