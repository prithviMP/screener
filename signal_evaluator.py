#!/usr/bin/env python3
"""
Signal Evaluator - Safely evaluate custom signal formulas
Supports custom signal types with user-defined formulas
"""

import ast
import operator
import logging
from typing import Dict, List, Tuple, Any, Optional
from settings_manager import SettingsManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Allowed operators for safe formula evaluation
ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.And: lambda a, b: a and b,
    ast.Or: lambda a, b: a or b,
    ast.Not: operator.not_,
    ast.Gt: operator.gt,
    ast.Lt: operator.lt,
    ast.GtE: operator.ge,
    ast.LtE: operator.le,
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.USub: operator.neg,
}


class SignalEvaluator:
    """Evaluates custom signal formulas safely"""
    
    def __init__(self):
        self.settings_manager = SettingsManager()
    
    def evaluate_company(self, company_data) -> List[Tuple[str, bool, str]]:
        """
        Evaluate all enabled signals for a company
        
        Args:
            company_data: Company data object with financial metrics
            
        Returns:
            List of tuples: [(signal_type, matched, reason), ...]
            Sorted by priority (highest priority first)
        """
        results = []
        
        try:
            # Get company variables
            variables = self.get_company_variables(company_data)
            
            # Load all formulas
            formulas = self.settings_manager.load_formulas()
            
            # Filter enabled signals and sort by priority
            enabled_signals = []
            for signal_type, formula_data in formulas.items():
                if formula_data.get('enabled', True):
                    priority = formula_data.get('priority', 999)
                    enabled_signals.append((priority, signal_type, formula_data))
            
            enabled_signals.sort(key=lambda x: x[0])  # Sort by priority
            
            # Evaluate each signal
            for priority, signal_type, formula_data in enabled_signals:
                condition = formula_data.get('condition', '')
                description = formula_data.get('description', 'No description')
                
                try:
                    # Evaluate formula
                    matched = self.evaluate_formula(condition, variables)
                    
                    # Create reason string with actual values
                    reason = self._format_reason(description, variables, matched)
                    
                    results.append((signal_type, matched, reason))
                    
                except Exception as e:
                    logger.error(f"Error evaluating {signal_type}: {e}")
                    results.append((signal_type, False, f"Error: {str(e)}"))
            
            return results
            
        except Exception as e:
            logger.error(f"Error in evaluate_company: {e}")
            return [("ERROR", False, str(e))]
    
    def get_company_variables(self, company_data) -> Dict[str, Optional[float]]:
        """
        Extract variables from company data
        
        Args:
            company_data: Company data object
            
        Returns:
            Dictionary of variables with their values
        """
        variables = {
            'sales_yoy': None,
            'eps_yoy': None,
            'sales_qoq': None,
            'eps_qoq': None,
            'opm': None,
            'opm_yoy': None,
            'opm_qoq': None,
            'net_profit': None,
            'net_profit_yoy': None,
            'net_profit_qoq': None,
            'eps': None,
            'sales': None,
            'operating_profit': None,
            'revenue_growth': None,
            'profit_growth': None,
        }
        
        try:
            # Sales metrics
            if hasattr(company_data, 'sales') and company_data.sales:
                sales_list = company_data.sales
                if len(sales_list) >= 1:
                    variables['sales'] = sales_list[-1]
                
                if len(sales_list) >= 2:
                    if sales_list[-2] != 0:
                        variables['sales_qoq'] = ((sales_list[-1] - sales_list[-2]) / abs(sales_list[-2])) * 100
                        variables['revenue_growth'] = variables['sales_qoq']
                
                if len(sales_list) >= 4:
                    if sales_list[-4] != 0:
                        variables['sales_yoy'] = ((sales_list[-1] - sales_list[-4]) / abs(sales_list[-4])) * 100
            
            # EPS metrics
            if hasattr(company_data, 'eps') and company_data.eps:
                eps_list = company_data.eps
                if len(eps_list) >= 1:
                    variables['eps'] = eps_list[-1]
                
                if len(eps_list) >= 2:
                    if eps_list[-2] != 0:
                        variables['eps_qoq'] = ((eps_list[-1] - eps_list[-2]) / abs(eps_list[-2])) * 100
                
                if len(eps_list) >= 4:
                    if eps_list[-4] != 0:
                        variables['eps_yoy'] = ((eps_list[-1] - eps_list[-4]) / abs(eps_list[-4])) * 100
            
            # OPM (Operating Profit Margin) metrics
            if hasattr(company_data, 'opm_percent') and company_data.opm_percent:
                opm_list = company_data.opm_percent
                if len(opm_list) >= 1:
                    variables['opm'] = opm_list[-1]
                
                if len(opm_list) >= 2:
                    variables['opm_qoq'] = opm_list[-1] - opm_list[-2]
                
                if len(opm_list) >= 4:
                    variables['opm_yoy'] = opm_list[-1] - opm_list[-4]
            
            # Net Profit metrics
            if hasattr(company_data, 'net_profit') and company_data.net_profit:
                profit_list = company_data.net_profit
                if len(profit_list) >= 1:
                    variables['net_profit'] = profit_list[-1]
                
                if len(profit_list) >= 2:
                    if profit_list[-2] != 0:
                        variables['net_profit_qoq'] = ((profit_list[-1] - profit_list[-2]) / abs(profit_list[-2])) * 100
                        variables['profit_growth'] = variables['net_profit_qoq']
                
                if len(profit_list) >= 4:
                    if profit_list[-4] != 0:
                        variables['net_profit_yoy'] = ((profit_list[-1] - profit_list[-4]) / abs(profit_list[-4])) * 100
            
            # Operating Profit
            if hasattr(company_data, 'operating_profit') and company_data.operating_profit:
                op_list = company_data.operating_profit
                if len(op_list) >= 1:
                    variables['operating_profit'] = op_list[-1]
            
        except Exception as e:
            logger.error(f"Error extracting variables: {e}")
        
        return variables
    
    def evaluate_formula(self, formula: str, variables: Dict[str, Any]) -> bool:
        """
        Safely evaluate a formula with given variables
        
        Args:
            formula: Formula string (e.g., "sales_yoy > 15 and eps_yoy > 10")
            variables: Dictionary of variable values
            
        Returns:
            Boolean result of formula evaluation
        """
        if not formula or not formula.strip():
            return False
        
        try:
            # Parse formula into AST
            tree = ast.parse(formula, mode='eval')
            
            # Evaluate AST safely
            result = self._eval_node(tree.body, variables)
            
            return bool(result)
            
        except Exception as e:
            logger.error(f"Error evaluating formula '{formula}': {e}")
            raise ValueError(f"Invalid formula: {e}")
    
    def _eval_node(self, node, variables: Dict[str, Any]) -> Any:
        """
        Recursively evaluate AST node
        
        Args:
            node: AST node
            variables: Dictionary of variables
            
        Returns:
            Evaluated result
        """
        if isinstance(node, ast.Constant):  # Python 3.8+
            return node.value
        elif isinstance(node, ast.Num):  # Python 3.7 compatibility
            return node.n
        elif isinstance(node, ast.Name):
            var_name = node.id
            if var_name in variables:
                value = variables[var_name]
                # Handle None values
                if value is None:
                    return 0  # Treat None as 0 for comparison
                return value
            else:
                raise NameError(f"Variable '{var_name}' not found")
        elif isinstance(node, ast.BinOp):
            left = self._eval_node(node.left, variables)
            right = self._eval_node(node.right, variables)
            op_type = type(node.op)
            if op_type in ALLOWED_OPERATORS:
                return ALLOWED_OPERATORS[op_type](left, right)
            else:
                raise ValueError(f"Operator {op_type} not allowed")
        elif isinstance(node, ast.UnaryOp):
            operand = self._eval_node(node.operand, variables)
            op_type = type(node.op)
            if op_type in ALLOWED_OPERATORS:
                return ALLOWED_OPERATORS[op_type](operand)
            else:
                raise ValueError(f"Operator {op_type} not allowed")
        elif isinstance(node, ast.Compare):
            left = self._eval_node(node.left, variables)
            for op, comparator in zip(node.ops, node.comparators):
                right = self._eval_node(comparator, variables)
                op_type = type(op)
                if op_type in ALLOWED_OPERATORS:
                    result = ALLOWED_OPERATORS[op_type](left, right)
                    if not result:
                        return False
                    left = right
                else:
                    raise ValueError(f"Operator {op_type} not allowed")
            return True
        elif isinstance(node, ast.BoolOp):
            op_type = type(node.op)
            if op_type not in ALLOWED_OPERATORS:
                raise ValueError(f"Operator {op_type} not allowed")
            
            if isinstance(node.op, ast.And):
                for value in node.values:
                    if not self._eval_node(value, variables):
                        return False
                return True
            elif isinstance(node.op, ast.Or):
                for value in node.values:
                    if self._eval_node(value, variables):
                        return True
                return False
        else:
            raise ValueError(f"Node type {type(node)} not allowed")
    
    def _format_reason(self, description: str, variables: Dict[str, Any], matched: bool) -> str:
        """
        Format reason string with actual values
        
        Args:
            description: Signal description
            variables: Variable values
            matched: Whether signal matched
            
        Returns:
            Formatted reason string
        """
        if not matched:
            return description
        
        # Add actual values to reason
        reason_parts = [description]
        
        # Add key metrics if available
        metrics = []
        if variables.get('sales_yoy') is not None:
            metrics.append(f"Sales YoY: {variables['sales_yoy']:.1f}%")
        if variables.get('eps_yoy') is not None:
            metrics.append(f"EPS YoY: {variables['eps_yoy']:.1f}%")
        if variables.get('opm') is not None:
            metrics.append(f"OPM: {variables['opm']:.1f}%")
        
        if metrics:
            reason_parts.append("(" + ", ".join(metrics) + ")")
        
        return " ".join(reason_parts)
    
    def test_formula(self, formula: str, sample_variables: Optional[Dict[str, Any]] = None) -> Tuple[bool, str]:
        """
        Test a formula with sample data
        
        Args:
            formula: Formula to test
            sample_variables: Optional sample variables (uses defaults if not provided)
            
        Returns:
            Tuple of (success, message)
        """
        if not sample_variables:
            # Default sample data
            sample_variables = {
                'sales_yoy': 15.5,
                'eps_yoy': 12.3,
                'sales_qoq': 8.2,
                'eps_qoq': 6.7,
                'opm': 18.5,
                'net_profit': 1000.0,
                'eps': 25.0,
            }
        
        try:
            result = self.evaluate_formula(formula, sample_variables)
            variables_str = ", ".join([f"{k}={v}" for k, v in sample_variables.items() if v is not None])
            return True, f"Formula evaluated successfully: {result}\nWith variables: {variables_str}"
        except Exception as e:
            return False, f"Error: {str(e)}"


def main():
    """Test the signal evaluator"""
    # Example usage
    evaluator = SignalEvaluator()
    
    # Test formula
    formula = "sales_yoy > 15 and eps_yoy > 10"
    success, message = evaluator.test_formula(formula)
    print(f"Test Result: {message}")
    
    # Test with custom variables
    custom_vars = {
        'sales_yoy': 20.5,
        'eps_yoy': 15.2,
        'opm': 22.0,
    }
    success, message = evaluator.test_formula("sales_yoy > 15 and opm > 20", custom_vars)
    print(f"Custom Test: {message}")


if __name__ == "__main__":
    main()

