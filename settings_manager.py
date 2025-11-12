#!/usr/bin/env python3
"""
Settings Manager
Handles loading and saving of configuration files for sector mappings, formulas, and sectors
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class SettingsManager:
    """Manages application settings and configuration"""
    
    def __init__(self, config_dir: str = "config"):
        """Initialize settings manager"""
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        
        # Configuration file paths
        self.sector_mapping_file = self.config_dir / "sector_mapping.json"
        self.formulas_file = self.config_dir / "formulas.json"
        self.sectors_file = self.config_dir / "sectors.json"
        self.visible_metrics_file = self.config_dir / "visible_metrics.json"
        self.signal_settings_file = self.config_dir / "signal_settings.json"
        self.sector_signal_mappings_file = self.config_dir / "sector_signal_mappings.json"
        
        # Initialize default configurations
        self._initialize_defaults()
    
    def _initialize_defaults(self):
        """Initialize default configuration files if they don't exist"""
        # Default sector mappings - Maps Screener.in sector names to workbook sheet names
        if not self.sector_mapping_file.exists():
            default_mappings = {
                "Aerospace & Defense": "Aerospace & Defense",
                "Agricultural Food & other Products": "Agricultural Food",
                "Agricultural, Commercial & Construction Vehicles": "Agricultural Vehicles",
                "Auto Components": "Auto Components",
                "Automobiles": "Automobiles",
                "Banks": "Banks",
                "Beverages": "Beverages",
                "Capital Markets": "Capital Markets",
                "Cement & Cement Products": "Cement",
                "Chemicals & Petrochemicals": "Chemicals",
                "Cigarettes & Tobacco Products": "Cigarettes & Tobacco",
                "Commercial Services & Supplies": "Commercial Services",
                "Construction": "Construction",
                "Consumable Fuels": "Consumable Fuels",
                "Consumer Durables": "Consumer Durables",
                "Diversified": "Diversified",
                "Diversified FMCG": "Diversified FMCG",
                "Diversified Metals": "Diversified Metals",
                "Electrical Equipment": "Electrical Equipment",
                "Engineering Services": "Engineering Services",
                "Entertainment": "Entertainment",
                "Ferrous Metals": "Ferrous Metals",
                "Fertilizers & Agrochemicals": "Fertilizers",
                "Finance": "Finance",
                "Financial Technology (Fintech)": "Fintech",
                "Food Products": "Food Products",
                "Gas": "Gas",
                "Healthcare Equipment & Supplies": "Healthcare Equipment",
                "Healthcare Services": "Healthcare Services",
                "Household Products": "Household Products",
                "Industrial Manufacturing": "Industrial Manufacturing",
                "Industrial Products": "Industrial Products",
                "Insurance": "Insurance",
                "IT - Hardware": "IT Hardware",
                "IT - Services": "IT",
                "IT - Software": "IT Software",
                "Leisure Services": "Leisure Services",
                "Media": "Media",
                "Metals & Minerals Trading": "Metals Trading",
                "Minerals & Mining": "Minerals & Mining",
                "Non - Ferrous Metals": "Non Ferrous Metals",
                "Oil": "Oil",
                "Other Construction Materials": "Other Construction",
                "Other Consumer Services": "Other Consumer Services",
                "Other Utilities": "Other Utilities",
                "Paper, Forest & Jute Products": "Paper & Forest",
                "Personal Products": "Personal Products",
                "Petroleum Products": "Petroleum Products",
                "Pharmaceuticals & Biotechnology": "Pharma",
                "Power": "Power",
                "Printing & Publication": "Printing & Publication",
                "Realty": "Realty",
                "Retailing": "Retailing",
                "Telecom - Equipment & Accessories": "Telecom Equipment",
                "Telecom - Services": "Telecom Services",
                "Textiles & Apparels": "Textiles",
                "Transport Infrastructure": "Transport Infrastructure",
                "Transport Services": "Transport Services"
            }
            self.save_sector_mappings(default_mappings)
        
        # Default formulas
        if not self.formulas_file.exists():
            default_formulas = {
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
            self.save_formulas(default_formulas)
        
        # Default sectors (loaded from database if available)
        if not self.sectors_file.exists():
            default_sectors = {
                "sectors": []
            }
            self.save_sectors(default_sectors)
        
        # Default visible metrics - Only show key metrics by default
        if not self.visible_metrics_file.exists():
            default_visible_metrics = {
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
            self.save_visible_metrics(default_visible_metrics)
        
        # Default signal settings
        if not self.signal_settings_file.exists():
            default_signal_settings = {
                "quarters_to_evaluate": 2,  # Use last 2 quarters for signal evaluation
                "min_quarters_required": 2,  # Minimum quarters of data required
                "evaluation_mode": "latest",  # "latest", "average", or "trend"
                "include_growth_metrics": True,  # Include YoY/QoQ growth in evaluation
                "show_reason": True,  # Show reason for signal in ALL SIGNALS sheet
                "show_metrics": True  # Show key metrics in ALL SIGNALS sheet
            }
            self.save_signal_settings(default_signal_settings)
        
        # Default sector signal mappings
        if not self.sector_signal_mappings_file.exists():
            default_sector_mappings = {
                "version": "1.0",
                "global_default": {
                    "enabled": True,
                    "quarters": {
                        "mode": "latest",
                        "count": 2
                    },
                    "signals": {
                        "BUY": {
                            "formula": "sales_yoy_percent > 15 and eps_yoy_percent > 10",
                            "description": "Strong growth companies",
                            "enabled": True,
                            "priority": 1
                        },
                        "SELL": {
                            "formula": "sales_yoy_percent < 0 or eps_yoy_percent < -5",
                            "description": "Declining performance",
                            "enabled": True,
                            "priority": 2
                        },
                        "HOLD": {
                            "formula": "sales_yoy_percent > 0 and sales_yoy_percent < 15",
                            "description": "Moderate growth",
                            "enabled": True,
                            "priority": 3
                        }
                    }
                },
                "sector_specific": {},
                "templates": {
                    "banking_conservative": {
                        "name": "Conservative Banking",
                        "description": "High margin, low NPA banking stocks",
                        "quarters": {"mode": "latest", "count": 2},
                        "signals": {
                            "BUY": {
                                "formula": "financing_margin_percent > 20 and gross_npa_percent < 3 and eps_yoy_percent > 10",
                                "description": "Strong banking metrics with quality assets",
                                "enabled": True,
                                "priority": 1
                            },
                            "SELL": {
                                "formula": "gross_npa_percent > 5 or financing_margin_percent < 10",
                                "description": "Asset quality deterioration or margin pressure",
                                "enabled": True,
                                "priority": 2
                            },
                            "HOLD": {
                                "formula": "financing_margin_percent > 15 and gross_npa_percent < 4",
                                "description": "Acceptable banking metrics",
                                "enabled": True,
                                "priority": 3
                            }
                        }
                    },
                    "tech_growth": {
                        "name": "High Growth Tech",
                        "description": "Fast-growing technology companies",
                        "quarters": {"mode": "latest", "count": 3},
                        "signals": {
                            "BUY": {
                                "formula": "sales_yoy_percent > 20 and eps_yoy_percent > 15 and opm_percent > 18",
                                "description": "High growth with strong margins",
                                "enabled": True,
                                "priority": 1
                            },
                            "SELL": {
                                "formula": "sales_yoy_percent < 5 or opm_percent < 12",
                                "description": "Slowing growth or margin erosion",
                                "enabled": True,
                                "priority": 2
                            },
                            "HOLD": {
                                "formula": "sales_yoy_percent > 10 and opm_percent > 15",
                                "description": "Moderate tech growth",
                                "enabled": True,
                                "priority": 3
                            }
                        }
                    },
                    "pharma_steady": {
                        "name": "Steady Pharma/FMCG",
                        "description": "Consistent performers with stable margins",
                        "quarters": {"mode": "latest", "count": 4},
                        "signals": {
                            "BUY": {
                                "formula": "sales_yoy_percent > 12 and eps_yoy_percent > 10 and opm_percent > 18",
                                "description": "Steady growth with margins",
                                "enabled": True,
                                "priority": 1
                            },
                            "SELL": {
                                "formula": "opm_percent < 10 or sales_yoy_percent < 0",
                                "description": "Margin pressure or declining sales",
                                "enabled": True,
                                "priority": 2
                            },
                            "HOLD": {
                                "formula": "sales_yoy_percent > 5 and opm_percent > 12",
                                "description": "Stable defensive stock",
                                "enabled": True,
                                "priority": 3
                            }
                        }
                    },
                    "cyclical_momentum": {
                        "name": "Cyclical Momentum",
                        "description": "Catch cyclical sector upturns",
                        "quarters": {"mode": "latest", "count": 2},
                        "signals": {
                            "BUY": {
                                "formula": "sales_qoq_percent > 15 and eps_qoq_percent > 12",
                                "description": "Strong cyclical momentum",
                                "enabled": True,
                                "priority": 1
                            },
                            "SELL": {
                                "formula": "sales_qoq_percent < -10",
                                "description": "Cyclical downturn",
                                "enabled": True,
                                "priority": 2
                            },
                            "HOLD": {
                                "formula": "sales_qoq_percent > 0 and sales_qoq_percent < 15",
                                "description": "Moderate cyclical position",
                                "enabled": True,
                                "priority": 3
                            }
                        }
                    }
                }
            }
            self.save_sector_signal_mappings(default_sector_mappings)
    
    def load_sector_mappings(self) -> Dict[str, str]:
        """Load sector mappings from database"""
        try:
            from database_handler import ScreenerDatabase
            db = ScreenerDatabase()
            mappings = db.get_all_sector_mappings()
            
            # If database is empty, try to load from JSON file for backward compatibility
            if not mappings and self.sector_mapping_file.exists():
                logger.info("Loading sector mappings from JSON file (backward compatibility)")
                with open(self.sector_mapping_file, 'r', encoding='utf-8') as f:
                    json_mappings = json.load(f)
                    # Import to database
                    count = db.import_sector_mappings_from_dict(json_mappings)
                    logger.info("Migrated {} sector mappings from JSON to database".format(count))
                    return json_mappings
            
            return mappings
        except Exception as e:
            logger.error("Error loading sector mappings: {}".format(e))
            return {}
    
    def save_sector_mappings(self, mappings: Dict[str, str]) -> bool:
        """Save sector mappings to database"""
        try:
            from database_handler import ScreenerDatabase
            db = ScreenerDatabase()
            count = db.import_sector_mappings_from_dict(mappings)
            logger.info("Sector mappings saved to database: {} mappings".format(count))
            return True
        except Exception as e:
            logger.error("Error saving sector mappings: {}".format(e))
            return False
    
    def get_sector_mapping(self, screener_sector: str) -> str:
        """Get custom sector name for a screener sector
        
        Args:
            screener_sector: Screener.in sector name
            
        Returns:
            Custom sector name, or screener_sector if no mapping exists
        """
        try:
            from database_handler import ScreenerDatabase
            db = ScreenerDatabase()
            return db.get_sector_mapping(screener_sector)
        except Exception as e:
            logger.error("Error getting sector mapping: {}".format(e))
            return screener_sector
    
    def add_sector_mapping(self, screener_sector: str, custom_sector: str) -> bool:
        """Add or update a sector mapping
        
        Args:
            screener_sector: Screener.in sector name
            custom_sector: Custom workbook sheet name
            
        Returns:
            True if successful
        """
        try:
            from database_handler import ScreenerDatabase
            db = ScreenerDatabase()
            return db.save_sector_mapping(screener_sector, custom_sector)
        except Exception as e:
            logger.error("Error adding sector mapping: {}".format(e))
            return False
    
    def delete_sector_mapping(self, screener_sector: str) -> bool:
        """Delete a sector mapping
        
        Args:
            screener_sector: Screener.in sector name
            
        Returns:
            True if successful
        """
        try:
            from database_handler import ScreenerDatabase
            db = ScreenerDatabase()
            return db.delete_sector_mapping(screener_sector)
        except Exception as e:
            logger.error("Error deleting sector mapping: {}".format(e))
            return False
    
    def load_formulas(self) -> Dict[str, Dict[str, str]]:
        """Load formulas from file"""
        try:
            if self.formulas_file.exists():
                with open(self.formulas_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {}
        except Exception as e:
            logger.error("Error loading formulas: {}".format(e))
            return {}
    
    def save_formulas(self, formulas: Dict[str, Dict[str, str]]) -> bool:
        """Save formulas to file"""
        try:
            with open(self.formulas_file, 'w', encoding='utf-8') as f:
                json.dump(formulas, f, indent=2, ensure_ascii=False)
            logger.info("Formulas saved successfully")
            return True
        except Exception as e:
            logger.error("Error saving formulas: {}".format(e))
            return False
    
    def load_sectors(self) -> Dict[str, List[str]]:
        """Load sectors from file"""
        try:
            if self.sectors_file.exists():
                with open(self.sectors_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {"sectors": []}
        except Exception as e:
            logger.error("Error loading sectors: {}".format(e))
            return {"sectors": []}
    
    def save_sectors(self, sectors_data: Dict[str, List[str]]) -> bool:
        """Save sectors to file"""
        try:
            with open(self.sectors_file, 'w', encoding='utf-8') as f:
                json.dump(sectors_data, f, indent=2, ensure_ascii=False)
            logger.info("Sectors saved successfully")
            return True
        except Exception as e:
            logger.error("Error saving sectors: {}".format(e))
            return False
    
    def get_sector_mapping(self, screener_sector: str) -> Optional[str]:
        """Get workbook sheet name for a Screener.in sector"""
        mappings = self.load_sector_mappings()
        return mappings.get(screener_sector, screener_sector)  # Default to same name
    
    def add_sector_mapping(self, screener_sector: str, workbook_sheet: str) -> bool:
        """Add a new sector mapping"""
        mappings = self.load_sector_mappings()
        mappings[screener_sector] = workbook_sheet
        return self.save_sector_mappings(mappings)
    
    def delete_sector_mapping(self, screener_sector: str) -> bool:
        """Delete a sector mapping"""
        mappings = self.load_sector_mappings()
        if screener_sector in mappings:
            del mappings[screener_sector]
            return self.save_sector_mappings(mappings)
        return False
    
    def update_formula(self, signal_type: str, condition: str, description: str, 
                       enabled: bool = True, priority: int = 999, color: str = "#000000") -> bool:
        """Update a signal formula"""
        formulas = self.load_formulas()
        formulas[signal_type] = {
            "condition": condition,
            "description": description,
            "enabled": enabled,
            "priority": priority,
            "color": color
        }
        return self.save_formulas(formulas)
    
    def add_custom_signal(self, signal_name: str, condition: str, description: str,
                         enabled: bool = True, priority: int = 999, color: str = "#000000") -> bool:
        """Add a new custom signal"""
        return self.update_formula(signal_name, condition, description, enabled, priority, color)
    
    def delete_signal(self, signal_type: str) -> bool:
        """Delete a signal"""
        formulas = self.load_formulas()
        if signal_type in formulas:
            del formulas[signal_type]
            return self.save_formulas(formulas)
        return False
    
    def get_all_signal_types(self) -> list:
        """Get list of all signal types"""
        formulas = self.load_formulas()
        return list(formulas.keys())
    
    def get_formula(self, signal_type: str) -> Optional[dict]:
        """Get formula for a specific signal type"""
        formulas = self.load_formulas()
        return formulas.get(signal_type)
    
    def get_enabled_signals(self) -> list:
        """Get list of enabled signal types sorted by priority"""
        formulas = self.load_formulas()
        enabled = [(sig, data.get('priority', 999)) for sig, data in formulas.items() 
                   if data.get('enabled', True)]
        enabled.sort(key=lambda x: x[1])
        return [sig for sig, _ in enabled]
    
    def add_sector(self, sector_name: str) -> bool:
        """Add a new sector"""
        sectors_data = self.load_sectors()
        if sector_name not in sectors_data.get("sectors", []):
            sectors_data.setdefault("sectors", []).append(sector_name)
            return self.save_sectors(sectors_data)
        return False
    
    def delete_sector(self, sector_name: str) -> bool:
        """Delete a sector"""
        sectors_data = self.load_sectors()
        if sector_name in sectors_data.get("sectors", []):
            sectors_data["sectors"].remove(sector_name)
            return self.save_sectors(sectors_data)
        return False
    
    def load_visible_metrics(self) -> Dict[str, bool]:
        """Load visible metrics configuration"""
        try:
            if self.visible_metrics_file.exists():
                with open(self.visible_metrics_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {}
        except Exception as e:
            logger.error("Error loading visible metrics: {}".format(e))
            return {}
    
    def save_visible_metrics(self, visible_metrics: Dict[str, bool]) -> bool:
        """Save visible metrics configuration"""
        try:
            with open(self.visible_metrics_file, 'w', encoding='utf-8') as f:
                json.dump(visible_metrics, f, indent=2, ensure_ascii=False)
            logger.info("Visible metrics saved successfully")
            return True
        except Exception as e:
            logger.error("Error saving visible metrics: {}".format(e))
            return False
    
    def get_visible_metrics(self) -> List[str]:
        """Get list of metrics that should be visible in Excel sheets"""
        visible_metrics = self.load_visible_metrics()
        return [metric for metric, is_visible in visible_metrics.items() if is_visible]
    
    def get_all_metrics(self) -> List[str]:
        """Get list of all available metrics"""
        visible_metrics = self.load_visible_metrics()
        if visible_metrics:
            return list(visible_metrics.keys())
        # Return default metrics if config doesn't exist yet
        return [
            "Sales",
            "Sales Growth(YoY) %",
            "Sales Growth(QoQ) %",
            "Expenses",
            "Operating Profit",
            "OPM %",
            "Financing Profit",
            "Financing Margin %",
            "Other Income",
            "Interest",
            "Depreciation",
            "Profit before tax",
            "Tax %",
            "Net Profit",
            "EPS in Rs",
            "EPS Growth(YoY) %",
            "EPS Growth(QoQ) %",
            "Gross NPA %"
        ]
    
    def set_metric_visibility(self, metric_name: str, is_visible: bool) -> bool:
        """Set visibility for a specific metric"""
        visible_metrics = self.load_visible_metrics()
        visible_metrics[metric_name] = is_visible
        return self.save_visible_metrics(visible_metrics)
    
    def is_metric_visible(self, metric_name: str) -> bool:
        """Check if a metric should be visible"""
        visible_metrics = self.load_visible_metrics()
        return visible_metrics.get(metric_name, False)
    
    def load_signal_settings(self) -> Dict:
        """Load signal evaluation settings"""
        try:
            if self.signal_settings_file.exists():
                with open(self.signal_settings_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {}
        except Exception as e:
            logger.error("Error loading signal settings: {}".format(e))
            return {}
    
    def save_signal_settings(self, settings: Dict) -> bool:
        """Save signal evaluation settings"""
        try:
            with open(self.signal_settings_file, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)
            logger.info("Signal settings saved successfully")
            return True
        except Exception as e:
            logger.error("Error saving signal settings: {}".format(e))
            return False
    
    def get_quarters_to_evaluate(self) -> int:
        """Get number of quarters to use for signal evaluation"""
        settings = self.load_signal_settings()
        return settings.get('quarters_to_evaluate', 2)
    
    def set_quarters_to_evaluate(self, quarters: int) -> bool:
        """Set number of quarters to use for signal evaluation"""
        settings = self.load_signal_settings()
        settings['quarters_to_evaluate'] = quarters
        return self.save_signal_settings(settings)
    
    # ===== Sector-Specific Signal Configuration Methods =====
    
    def load_sector_signal_mappings(self) -> Dict:
        """Load sector-specific signal configurations"""
        try:
            if self.sector_signal_mappings_file.exists():
                with open(self.sector_signal_mappings_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {}
        except Exception as e:
            logger.error("Error loading sector signal mappings: {}".format(e))
            return {}
    
    def save_sector_signal_mappings(self, mappings: Dict) -> bool:
        """Save sector-specific signal configurations"""
        try:
            with open(self.sector_signal_mappings_file, 'w', encoding='utf-8') as f:
                json.dump(mappings, f, indent=2, ensure_ascii=False)
            logger.info("Sector signal mappings saved successfully")
            return True
        except Exception as e:
            logger.error("Error saving sector signal mappings: {}".format(e))
            return False
    
    def get_sector_signal_config(self, sector_name: str) -> Dict:
        """Get signal configuration for a specific sector
        
        Returns sector-specific config if exists, otherwise returns global default
        """
        mappings = self.load_sector_signal_mappings()
        
        # Check if sector has specific configuration
        sector_specific = mappings.get('sector_specific', {})
        if sector_name in sector_specific:
            config = sector_specific[sector_name]
            if config.get('enabled', False):
                return config
        
        # Return global default
        return mappings.get('global_default', {})
    
    def set_sector_signal_config(self, sector_name: str, config: Dict) -> bool:
        """Set signal configuration for a specific sector"""
        try:
            mappings = self.load_sector_signal_mappings()
            
            if 'sector_specific' not in mappings:
                mappings['sector_specific'] = {}
            
            mappings['sector_specific'][sector_name] = config
            
            return self.save_sector_signal_mappings(mappings)
        except Exception as e:
            logger.error("Error setting sector signal config for {}: {}".format(sector_name, e))
            return False
    
    def delete_sector_signal_config(self, sector_name: str) -> bool:
        """Delete sector-specific configuration (revert to global default)"""
        try:
            mappings = self.load_sector_signal_mappings()
            
            if 'sector_specific' in mappings and sector_name in mappings['sector_specific']:
                del mappings['sector_specific'][sector_name]
                return self.save_sector_signal_mappings(mappings)
            
            return True  # Already using default
        except Exception as e:
            logger.error("Error deleting sector signal config for {}: {}".format(sector_name, e))
            return False
    
    def get_all_sector_signal_configs(self) -> Dict[str, Dict]:
        """Get all sector-specific configurations"""
        mappings = self.load_sector_signal_mappings()
        return mappings.get('sector_specific', {})
    
    def get_templates(self) -> Dict[str, Dict]:
        """Get all available signal configuration templates"""
        mappings = self.load_sector_signal_mappings()
        return mappings.get('templates', {})
    
    def apply_template_to_sector(self, sector_name: str, template_key: str) -> bool:
        """Apply a template configuration to a specific sector"""
        try:
            mappings = self.load_sector_signal_mappings()
            templates = mappings.get('templates', {})
            
            if template_key not in templates:
                logger.error("Template '{}' not found".format(template_key))
                return False
            
            # Copy template to sector-specific config
            template = templates[template_key].copy()
            template['enabled'] = True  # Enable custom config
            
            return self.set_sector_signal_config(sector_name, template)
        except Exception as e:
            logger.error("Error applying template to sector: {}".format(e))
            return False
    
    def get_sector_quarters_config(self, sector_name: str) -> Dict:
        """Get quarters configuration for a sector"""
        config = self.get_sector_signal_config(sector_name)
        return config.get('quarters', {'mode': 'latest', 'count': 2})
    
    def get_sector_signals(self, sector_name: str) -> Dict[str, Dict]:
        """Get all signal formulas for a sector"""
        config = self.get_sector_signal_config(sector_name)
        return config.get('signals', {})
