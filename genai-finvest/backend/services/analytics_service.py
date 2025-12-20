import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
import random
from scipy import stats
import math

class AdvancedAnalyticsService:
    def __init__(self):
        self.risk_free_rate = 0.065  # Current Indian 10-year bond yield
        
    def calculate_portfolio_risk_metrics(self, holdings: List[Dict], historical_data: Dict = None) -> Dict:
        """Calculate comprehensive risk metrics for a portfolio"""
        try:
            if not holdings:
                return self._get_empty_risk_metrics()
            
            # If no historical data provided, generate mock data for demonstration
            if not historical_data:
                historical_data = self._generate_mock_historical_data(holdings)
            
            # Calculate portfolio weights
            total_value = sum(holding.get('current_value', 0) for holding in holdings)
            if total_value == 0:
                return self._get_empty_risk_metrics()
            
            weights = [holding.get('current_value', 0) / total_value for holding in holdings]
            
            # Calculate portfolio returns
            portfolio_returns = self._calculate_portfolio_returns(holdings, weights, historical_data)
            
            # Risk metrics calculations
            risk_metrics = {
                'portfolio_beta': self._calculate_portfolio_beta(holdings, weights),
                'portfolio_volatility': self._calculate_volatility(portfolio_returns),
                'sharpe_ratio': self._calculate_sharpe_ratio(portfolio_returns),
                'sortino_ratio': self._calculate_sortino_ratio(portfolio_returns),
                'max_drawdown': self._calculate_max_drawdown(portfolio_returns),
                'var_95': self._calculate_var(portfolio_returns, confidence_level=0.95),
                'var_99': self._calculate_var(portfolio_returns, confidence_level=0.99),
                'expected_shortfall': self._calculate_expected_shortfall(portfolio_returns),
                'treynor_ratio': self._calculate_treynor_ratio(portfolio_returns, holdings, weights),
                'information_ratio': self._calculate_information_ratio(portfolio_returns),
                'calmar_ratio': self._calculate_calmar_ratio(portfolio_returns),
                'risk_grade': self._assign_risk_grade(portfolio_returns, weights),
                'diversification_score': self._calculate_diversification_score(holdings),
                'concentration_risk': self._calculate_concentration_risk(weights),
                'sector_allocation': self._calculate_sector_allocation(holdings),
                'correlation_analysis': self._analyze_correlations(holdings),
                'alpha': self._calculate_portfolio_alpha(portfolio_returns, holdings, weights)
            }
            
            return risk_metrics
            
        except Exception as e:
            print(f"Error calculating risk metrics: {e}")
            return self._get_empty_risk_metrics()
    
    def _calculate_portfolio_returns(self, holdings: List[Dict], weights: List[float], historical_data: Dict) -> np.ndarray:
        """Calculate historical portfolio returns"""
        # Mock portfolio returns calculation
        # In production, this would use actual historical price data
        returns = np.random.normal(0.12/252, 0.20/math.sqrt(252), 252)  # Daily returns for 1 year
        return returns
    
    def _calculate_portfolio_beta(self, holdings: List[Dict], weights: List[float]) -> float:
        """Calculate portfolio beta relative to market"""
        try:
            # Mock beta calculation based on stock sectors
            sector_betas = {
                'IT': 1.2,
                'Banking': 1.1,
                'Energy': 0.9,
                'FMCG': 0.8,
                'Pharma': 0.7,
                'Auto': 1.3,
                'Metals': 1.4
            }
            
            weighted_beta = 0
            for i, holding in enumerate(holdings):
                sector = holding.get('sector', 'IT')
                beta = sector_betas.get(sector, 1.0)
                weighted_beta += weights[i] * beta
            
            return round(weighted_beta, 3)
        except:
            return 1.0
    
    def _calculate_volatility(self, returns: np.ndarray) -> float:
        """Calculate annualized volatility"""
        if len(returns) < 2:
            return 0.2  # Default volatility
        
        daily_vol = np.std(returns)
        annual_vol = daily_vol * math.sqrt(252)  # Annualize
        return round(annual_vol, 4)
    
    def _calculate_sharpe_ratio(self, returns: np.ndarray) -> float:
        """Calculate Sharpe ratio"""
        if len(returns) < 2:
            return 0.0
        
        mean_return = np.mean(returns) * 252  # Annualize
        volatility = self._calculate_volatility(returns)
        
        if volatility == 0:
            return 0.0
        
        sharpe = (mean_return - self.risk_free_rate) / volatility
        return round(sharpe, 3)
    
    def _calculate_sortino_ratio(self, returns: np.ndarray) -> float:
        """Calculate Sortino ratio (focuses on downside deviation)"""
        if len(returns) < 2:
            return 0.0
        
        mean_return = np.mean(returns) * 252
        downside_returns = returns[returns < 0]
        
        if len(downside_returns) == 0:
            return float('inf')
        
        downside_deviation = np.std(downside_returns) * math.sqrt(252)
        
        if downside_deviation == 0:
            return 0.0
        
        sortino = (mean_return - self.risk_free_rate) / downside_deviation
        return round(sortino, 3)
    
    def _calculate_max_drawdown(self, returns: np.ndarray) -> float:
        """Calculate maximum drawdown"""
        if len(returns) < 2:
            return 0.0
        
        cumulative_returns = np.cumprod(1 + returns)
        peak = np.maximum.accumulate(cumulative_returns)
        drawdown = (cumulative_returns - peak) / peak
        max_drawdown = np.min(drawdown)
        
        return round(abs(max_drawdown), 4)
    
    def _calculate_var(self, returns: np.ndarray, confidence_level: float = 0.95) -> float:
        """Calculate Value at Risk"""
        if len(returns) < 2:
            return 0.0
        
        var = np.percentile(returns, (1 - confidence_level) * 100)
        return round(abs(var), 4)
    
    def _calculate_expected_shortfall(self, returns: np.ndarray, confidence_level: float = 0.95) -> float:
        """Calculate Expected Shortfall (Conditional VaR)"""
        if len(returns) < 2:
            return 0.0
        
        var = self._calculate_var(returns, confidence_level)
        shortfall_returns = returns[returns <= -var]
        
        if len(shortfall_returns) == 0:
            return var
        
        expected_shortfall = np.mean(shortfall_returns)
        return round(abs(expected_shortfall), 4)
    
    def _calculate_treynor_ratio(self, returns: np.ndarray, holdings: List[Dict], weights: List[float]) -> float:
        """Calculate Treynor ratio"""
        if len(returns) < 2:
            return 0.0
        
        mean_return = np.mean(returns) * 252
        beta = self._calculate_portfolio_beta(holdings, weights)
        
        if beta == 0:
            return 0.0
        
        treynor = (mean_return - self.risk_free_rate) / beta
        return round(treynor, 3)
    
    def _calculate_information_ratio(self, returns: np.ndarray) -> float:
        """Calculate Information ratio"""
        # Mock market returns for comparison
        market_returns = np.random.normal(0.10/252, 0.15/math.sqrt(252), len(returns))
        
        if len(returns) < 2:
            return 0.0
        
        excess_returns = returns - market_returns
        tracking_error = np.std(excess_returns) * math.sqrt(252)
        
        if tracking_error == 0:
            return 0.0
        
        information_ratio = np.mean(excess_returns) * 252 / tracking_error
        return round(information_ratio, 3)
    
    def _calculate_calmar_ratio(self, returns: np.ndarray) -> float:
        """Calculate Calmar ratio"""
        if len(returns) < 2:
            return 0.0
        
        annual_return = np.mean(returns) * 252
        max_drawdown = self._calculate_max_drawdown(returns)
        
        if max_drawdown == 0:
            return float('inf')
        
        calmar = annual_return / max_drawdown
        return round(calmar, 3)
    
    def _assign_risk_grade(self, returns: np.ndarray, weights: List[float]) -> str:
        """Assign risk grade A-E based on portfolio characteristics"""
        volatility = self._calculate_volatility(returns)
        sharpe = self._calculate_sharpe_ratio(returns)
        diversification = self._calculate_diversification_score_simple(weights)
        
        # Composite score
        score = 0
        
        # Volatility component (lower is better)
        if volatility < 0.15:
            score += 20
        elif volatility < 0.25:
            score += 15
        elif volatility < 0.35:
            score += 10
        else:
            score += 5
        
        # Sharpe ratio component
        if sharpe > 1.5:
            score += 20
        elif sharpe > 1.0:
            score += 15
        elif sharpe > 0.5:
            score += 10
        else:
            score += 5
        
        # Diversification component
        if diversification > 0.8:
            score += 20
        elif diversification > 0.6:
            score += 15
        elif diversification > 0.4:
            score += 10
        else:
            score += 5
        
        # Assign grade
        if score >= 55:
            return 'A'
        elif score >= 45:
            return 'B'
        elif score >= 35:
            return 'C'
        elif score >= 25:
            return 'D'
        else:
            return 'E'
    
    def _calculate_diversification_score(self, holdings: List[Dict]) -> float:
        """Calculate portfolio diversification score"""
        if not holdings:
            return 0.0
        
        # Count sectors
        sectors = set()
        for holding in holdings:
            sectors.add(holding.get('sector', 'Unknown'))
        
        sector_count = len(sectors)
        holdings_count = len(holdings)
        
        # Base diversification score
        sector_diversity = min(sector_count / 8, 1.0)  # Max 8 sectors
        holdings_diversity = min(holdings_count / 20, 1.0)  # Max 20 holdings
        
        # Weight distribution
        total_value = sum(holding.get('current_value', 0) for holding in holdings)
        if total_value > 0:
            weights = [holding.get('current_value', 0) / total_value for holding in holdings]
            concentration = sum(w**2 for w in weights)  # Herfindahl index
            concentration_score = max(0, 1 - concentration)
        else:
            concentration_score = 0
        
        diversification_score = (sector_diversity + holdings_diversity + concentration_score) / 3
        return round(diversification_score, 3)
    
    def _calculate_diversification_score_simple(self, weights: List[float]) -> float:
        """Simple diversification score based on weights"""
        if not weights:
            return 0.0
        
        # Herfindahl-Hirschman Index (lower is more diversified)
        hhi = sum(w**2 for w in weights)
        diversification = 1 - hhi
        return round(diversification, 3)
    
    def _calculate_concentration_risk(self, weights: List[float]) -> Dict:
        """Calculate concentration risk metrics"""
        if not weights:
            return {'top_3_concentration': 0, 'hhi_index': 0, 'effective_holdings': 0}
        
        # Sort weights in descending order
        sorted_weights = sorted(weights, reverse=True)
        
        # Top 3 concentration
        top_3_concentration = sum(sorted_weights[:3])
        
        # Herfindahl-Hirschman Index
        hhi_index = sum(w**2 for w in weights)
        
        # Effective number of holdings
        effective_holdings = 1 / hhi_index if hhi_index > 0 else len(weights)
        
        return {
            'top_3_concentration': round(top_3_concentration, 3),
            'hhi_index': round(hhi_index, 3),
            'effective_holdings': round(effective_holdings, 1)
        }
    
    def _calculate_sector_allocation(self, holdings: List[Dict]) -> Dict:
        """Calculate sector allocation percentages"""
        if not holdings:
            return {}
        
        total_value = sum(holding.get('current_value', 0) for holding in holdings)
        if total_value == 0:
            return {}
        
        sector_allocation = {}
        for holding in holdings:
            sector = holding.get('sector', 'Unknown')
            value = holding.get('current_value', 0)
            percentage = (value / total_value) * 100
            
            if sector in sector_allocation:
                sector_allocation[sector] += percentage
            else:
                sector_allocation[sector] = percentage
        
        # Round percentages
        for sector in sector_allocation:
            sector_allocation[sector] = round(sector_allocation[sector], 2)
        
        return sector_allocation
    
    def _analyze_correlations(self, holdings: List[Dict]) -> Dict:
        """Analyze correlations between holdings"""
        # Mock correlation analysis
        # In production, this would calculate actual correlations using historical price data
        
        if len(holdings) < 2:
            return {'average_correlation': 0, 'max_correlation': 0, 'min_correlation': 0}
        
        # Mock correlations based on sectors
        same_sector_correlation = 0.7
        different_sector_correlation = 0.3
        
        correlations = []
        for i, holding1 in enumerate(holdings):
            for j, holding2 in enumerate(holdings[i+1:], i+1):
                if holding1.get('sector') == holding2.get('sector'):
                    correlations.append(same_sector_correlation)
                else:
                    correlations.append(different_sector_correlation)
        
        if not correlations:
            return {'average_correlation': 0, 'max_correlation': 0, 'min_correlation': 0}
        
        return {
            'average_correlation': round(np.mean(correlations), 3),
            'max_correlation': round(max(correlations), 3),
            'min_correlation': round(min(correlations), 3),
            'correlation_pairs': len(correlations)
        }
    
    def _calculate_portfolio_alpha(self, returns: np.ndarray, holdings: List[Dict], weights: List[float]) -> float:
        """Calculate portfolio alpha"""
        if len(returns) < 2:
            return 0.0
        
        # Mock market returns
        market_returns = np.random.normal(0.10/252, 0.15/math.sqrt(252), len(returns))
        
        # Calculate beta
        beta = self._calculate_portfolio_beta(holdings, weights)
        
        # Calculate alpha using CAPM
        portfolio_return = np.mean(returns) * 252
        market_return = np.mean(market_returns) * 252
        
        alpha = portfolio_return - (self.risk_free_rate + beta * (market_return - self.risk_free_rate))
        
        return round(alpha, 4)
    
    def _generate_mock_historical_data(self, holdings: List[Dict]) -> Dict:
        """Generate mock historical data for demonstration"""
        historical_data = {}
        
        for holding in holdings:
            symbol = holding.get('symbol', '')
            # Generate 252 days of mock price data
            returns = np.random.normal(0.001, 0.02, 252)  # Daily returns
            prices = [100]  # Starting price
            
            for return_rate in returns:
                prices.append(prices[-1] * (1 + return_rate))
            
            historical_data[symbol] = {
                'prices': prices,
                'returns': returns
            }
        
        return historical_data
    
    def _get_empty_risk_metrics(self) -> Dict:
        """Return empty risk metrics structure"""
        return {
            'portfolio_beta': 0.0,
            'portfolio_volatility': 0.0,
            'sharpe_ratio': 0.0,
            'sortino_ratio': 0.0,
            'max_drawdown': 0.0,
            'var_95': 0.0,
            'var_99': 0.0,
            'expected_shortfall': 0.0,
            'treynor_ratio': 0.0,
            'information_ratio': 0.0,
            'calmar_ratio': 0.0,
            'risk_grade': 'N/A',
            'diversification_score': 0.0,
            'concentration_risk': {'top_3_concentration': 0, 'hhi_index': 0, 'effective_holdings': 0},
            'sector_allocation': {},
            'correlation_analysis': {'average_correlation': 0, 'max_correlation': 0, 'min_correlation': 0},
            'alpha': 0.0
        }