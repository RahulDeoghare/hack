import random
import math
from typing import Dict, List, Tuple
from datetime import datetime

class PortfolioOptimizer:
    def __init__(self):
        self.asset_classes = {
            'Large Cap Equity': {'expected_return': 0.12, 'risk': 0.18, 'category': 'equity'},
            'Mid Cap Equity': {'expected_return': 0.15, 'risk': 0.25, 'category': 'equity'},
            'Small Cap Equity': {'expected_return': 0.18, 'risk': 0.30, 'category': 'equity'},
            'Corporate Bonds': {'expected_return': 0.08, 'risk': 0.05, 'category': 'debt'},
            'Government Bonds': {'expected_return': 0.06, 'risk': 0.02, 'category': 'debt'},
            'Gold ETF': {'expected_return': 0.09, 'risk': 0.20, 'category': 'commodity'},
            'International Equity': {'expected_return': 0.10, 'risk': 0.22, 'category': 'international'},
            'Real Estate (REITs)': {'expected_return': 0.11, 'risk': 0.16, 'category': 'real_estate'}
        }
        
        self.sector_allocations = {
            'Technology': ['TCS.NS', 'INFY.NS', 'WIPRO.NS'],
            'Banking': ['HDFCBANK.NS', 'ICICIBANK.NS', 'SBIN.NS'],
            'FMCG': ['HINDUNILVR.NS', 'ITC.NS', 'NESTLEIND.NS'],
            'Energy': ['RELIANCE.NS', 'ONGC.NS', 'BPCL.NS'],
            'Pharmaceuticals': ['SUNPHARMA.NS', 'DRREDDY.NS', 'CIPLA.NS']
        }
    
    def optimize_portfolio(self, risk_tolerance: str, investment_amount: float, 
                          time_horizon: str, preferred_sectors: List[str] = None) -> Dict:
        """Optimize portfolio allocation based on user preferences"""
        
        # Risk tolerance mapping
        risk_multipliers = {
            'low': {'equity': 0.3, 'debt': 0.6, 'others': 0.1},
            'medium': {'equity': 0.6, 'debt': 0.3, 'others': 0.1},
            'high': {'equity': 0.8, 'debt': 0.1, 'others': 0.1}
        }
        
        # Time horizon adjustments
        time_adjustments = {
            'short': {'equity': -0.1, 'debt': 0.1, 'others': 0.0},
            'medium': {'equity': 0.0, 'debt': 0.0, 'others': 0.0},
            'long': {'equity': 0.1, 'debt': -0.05, 'others': -0.05}
        }
        
        base_allocation = risk_multipliers.get(risk_tolerance, risk_multipliers['medium'])
        time_adj = time_adjustments.get(time_horizon, time_adjustments['medium'])
        
        # Apply time horizon adjustments
        adjusted_allocation = {}
        for category, base_pct in base_allocation.items():
            adjusted_pct = base_pct + time_adj.get(category, 0)
            adjusted_allocation[category] = max(0, min(1, adjusted_pct))
        
        # Normalize to sum to 1
        total = sum(adjusted_allocation.values())
        for category in adjusted_allocation:
            adjusted_allocation[category] /= total
        
        # Generate specific asset allocations
        allocations = self._generate_asset_allocations(adjusted_allocation, preferred_sectors)
        
        # Calculate portfolio metrics
        portfolio_return, portfolio_risk = self._calculate_portfolio_metrics(allocations)
        
        return {
            'allocations': allocations,
            'total_expected_return': round(portfolio_return * 100, 2),
            'total_risk_score': round(portfolio_risk * 100, 2),
            'investment_amount': investment_amount,
            'risk_tolerance': risk_tolerance,
            'time_horizon': time_horizon,
            'sharpe_ratio': round(portfolio_return / portfolio_risk, 2) if portfolio_risk > 0 else 0,
            'timestamp': datetime.now()
        }
    
    def _generate_asset_allocations(self, category_allocation: Dict, 
                                   preferred_sectors: List[str] = None) -> List[Dict]:
        """Generate specific asset allocations within categories"""
        allocations = []
        
        # Equity allocation
        equity_pct = category_allocation.get('equity', 0)
        if equity_pct > 0:
            # Distribute equity across cap sizes
            large_cap_pct = equity_pct * 0.6
            mid_cap_pct = equity_pct * 0.3
            small_cap_pct = equity_pct * 0.1
            
            allocations.extend([
                {
                    'asset': 'Large Cap Equity',
                    'allocation_percent': round(large_cap_pct * 100, 2),
                    'expected_return': self.asset_classes['Large Cap Equity']['expected_return'] * 100,
                    'risk_score': self.asset_classes['Large Cap Equity']['risk'] * 100,
                    'category': 'equity'
                },
                {
                    'asset': 'Mid Cap Equity',
                    'allocation_percent': round(mid_cap_pct * 100, 2),
                    'expected_return': self.asset_classes['Mid Cap Equity']['expected_return'] * 100,
                    'risk_score': self.asset_classes['Mid Cap Equity']['risk'] * 100,
                    'category': 'equity'
                },
                {
                    'asset': 'Small Cap Equity',
                    'allocation_percent': round(small_cap_pct * 100, 2),
                    'expected_return': self.asset_classes['Small Cap Equity']['expected_return'] * 100,
                    'risk_score': self.asset_classes['Small Cap Equity']['risk'] * 100,
                    'category': 'equity'
                }
            ])
        
        # Debt allocation
        debt_pct = category_allocation.get('debt', 0)
        if debt_pct > 0:
            corp_bond_pct = debt_pct * 0.7
            govt_bond_pct = debt_pct * 0.3
            
            allocations.extend([
                {
                    'asset': 'Corporate Bonds',
                    'allocation_percent': round(corp_bond_pct * 100, 2),
                    'expected_return': self.asset_classes['Corporate Bonds']['expected_return'] * 100,
                    'risk_score': self.asset_classes['Corporate Bonds']['risk'] * 100,
                    'category': 'debt'
                },
                {
                    'asset': 'Government Bonds',
                    'allocation_percent': round(govt_bond_pct * 100, 2),
                    'expected_return': self.asset_classes['Government Bonds']['expected_return'] * 100,
                    'risk_score': self.asset_classes['Government Bonds']['risk'] * 100,
                    'category': 'debt'
                }
            ])
        
        # Others allocation (gold, international, REITs)
        others_pct = category_allocation.get('others', 0)
        if others_pct > 0:
            gold_pct = others_pct * 0.4
            intl_pct = others_pct * 0.4
            reit_pct = others_pct * 0.2
            
            allocations.extend([
                {
                    'asset': 'Gold ETF',
                    'allocation_percent': round(gold_pct * 100, 2),
                    'expected_return': self.asset_classes['Gold ETF']['expected_return'] * 100,
                    'risk_score': self.asset_classes['Gold ETF']['risk'] * 100,
                    'category': 'commodity'
                },
                {
                    'asset': 'International Equity',
                    'allocation_percent': round(intl_pct * 100, 2),
                    'expected_return': self.asset_classes['International Equity']['expected_return'] * 100,
                    'risk_score': self.asset_classes['International Equity']['risk'] * 100,
                    'category': 'international'
                },
                {
                    'asset': 'Real Estate (REITs)',
                    'allocation_percent': round(reit_pct * 100, 2),
                    'expected_return': self.asset_classes['Real Estate (REITs)']['expected_return'] * 100,
                    'risk_score': self.asset_classes['Real Estate (REITs)']['risk'] * 100,
                    'category': 'real_estate'
                }
            ])
        
        return allocations
    
    def _calculate_portfolio_metrics(self, allocations: List[Dict]) -> Tuple[float, float]:
        """Calculate expected return and risk for the portfolio"""
        total_return = 0
        total_risk = 0
        
        for allocation in allocations:
            weight = allocation['allocation_percent'] / 100
            asset_return = allocation['expected_return'] / 100
            asset_risk = allocation['risk_score'] / 100
            
            total_return += weight * asset_return
            total_risk += (weight * asset_risk) ** 2  # Simplified risk calculation
        
        portfolio_risk = math.sqrt(total_risk)  # Standard deviation
        
        return total_return, portfolio_risk
    
    def generate_rebalancing_suggestions(self, current_portfolio: Dict, 
                                       market_conditions: Dict) -> List[str]:
        """Generate portfolio rebalancing suggestions"""
        suggestions = []
        
        # Market condition based suggestions
        market_sentiment = market_conditions.get('sentiment', 0)
        
        if market_sentiment > 0.3:
            suggestions.append("Consider increasing equity allocation by 5-10% due to positive market sentiment")
            suggestions.append("Reduce gold allocation temporarily as equity markets show strength")
        elif market_sentiment < -0.3:
            suggestions.append("Increase defensive assets (bonds, gold) by 10-15% due to market uncertainty")
            suggestions.append("Consider booking profits in equity positions")
        
        # Volatility based suggestions
        volatility = market_conditions.get('volatility', 0.2)
        if volatility > 0.25:
            suggestions.append("High volatility detected - consider systematic investment approach")
            suggestions.append("Increase cash allocation for opportunistic investments")
        
        return suggestions
    
    def calculate_sip_recommendation(self, monthly_income: float, 
                                   expenses: float, risk_profile: str) -> Dict:
        """Calculate SIP recommendation based on income and expenses"""
        available_income = monthly_income - expenses
        
        # SIP percentage based on risk profile
        sip_percentages = {
            'low': 0.15,
            'medium': 0.20,
            'high': 0.25
        }
        
        sip_amount = available_income * sip_percentages.get(risk_profile, 0.20)
        
        return {
            'recommended_sip_amount': round(sip_amount, 2),
            'percentage_of_income': round((sip_amount / monthly_income) * 100, 1),
            'investment_horizon_years': 15,
            'expected_corpus': round(sip_amount * 12 * 15 * 1.12, 2),  # Simplified calculation
            'risk_level': risk_profile
        }