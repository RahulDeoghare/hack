import random
import math
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
import asyncio
import json

from .ai_investment_strategy_service import AIInvestmentStrategyService

class EnhancedPortfolioService:
    def __init__(self):
        self.ai_service = AIInvestmentStrategyService()
        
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
            'Technology': ['TCS.NS', 'INFY.NS', 'WIPRO.NS', 'HCLTECH.NS', 'TECHM.NS'],
            'Banking': ['HDFCBANK.NS', 'ICICIBANK.NS', 'SBIN.NS', 'KOTAKBANK.NS', 'AXISBANK.NS'],
            'FMCG': ['HINDUNILVR.NS', 'ITC.NS', 'NESTLEIND.NS', 'BRITANNIA.NS'],
            'Energy': ['RELIANCE.NS', 'ONGC.NS', 'BPCL.NS', 'IOC.NS'],
            'Pharmaceuticals': ['SUNPHARMA.NS', 'DRREDDY.NS', 'CIPLA.NS', 'LUPIN.NS'],
            'Auto': ['MARUTI.NS', 'TATAMOTORS.NS', 'M&M.NS', 'BAJAJ-AUTO.NS'],
            'Metals': ['TATASTEEL.NS', 'JSWSTEEL.NS', 'HINDALCO.NS', 'VEDL.NS']
        }

    async def get_ai_optimized_portfolio(self, 
                                       user_profile: Dict,
                                       investment_amount: float,
                                       current_portfolio: Optional[Dict] = None) -> Dict:
        """
        Get AI-optimized portfolio recommendations based on user profile and market conditions
        """
        try:
            # Get AI investment recommendations
            ai_recommendations = await self.ai_service.get_investment_recommendations(
                user_profile=user_profile,
                portfolio_data=current_portfolio
            )
            
            # Get allocation strategy from AI
            allocation_strategy = await self.ai_service.analyze_where_to_invest(
                user_profile=user_profile,
                investment_amount=investment_amount,
                portfolio_data=current_portfolio
            )
            
            # Get market outlook for context
            market_outlook = await self.ai_service.get_market_outlook()
            
            # Create optimized portfolio based on AI insights
            optimized_portfolio = self._create_ai_optimized_allocation(
                ai_recommendations=ai_recommendations,
                allocation_strategy=allocation_strategy,
                investment_amount=investment_amount,
                user_profile=user_profile,
                market_outlook=market_outlook
            )
            
            # Calculate performance metrics
            portfolio_metrics = self._calculate_enhanced_metrics(optimized_portfolio)
            
            # Generate rebalancing recommendations
            rebalancing_advice = await self._generate_rebalancing_recommendations(
                current_portfolio, optimized_portfolio, user_profile
            )
            
            return {
                'ai_optimized_allocation': optimized_portfolio,
                'ai_recommendations': [
                    {
                        'symbol': rec.symbol,
                        'action': rec.action.value,
                        'confidence': rec.confidence,
                        'target_price': rec.target_price,
                        'expected_return': rec.expected_return,
                        'reasoning': rec.reasoning[:200] + "..." if len(rec.reasoning) > 200 else rec.reasoning
                    }
                    for rec in ai_recommendations[:5]  # Top 5 recommendations
                ],
                'allocation_strategy': allocation_strategy,
                'portfolio_metrics': portfolio_metrics,
                'rebalancing_advice': rebalancing_advice,
                'market_context': {
                    'outlook': market_outlook.get('overall_direction', {}),
                    'key_themes': market_outlook.get('opportunities', [])[:3],
                    'risk_factors': market_outlook.get('risk_factors', [])[:3]
                },
                'investment_amount': investment_amount,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error creating AI-optimized portfolio: {e}")
            # Fallback to traditional optimization
            return await self._fallback_portfolio_optimization(user_profile, investment_amount)

    async def get_portfolio_health_check(self, 
                                       holdings: List[Dict],
                                       user_profile: Dict) -> Dict:
        """
        Perform comprehensive health check of current portfolio using AI insights
        """
        try:
            portfolio_data = self._format_portfolio_data(holdings)
            
            # Get AI analysis of current holdings
            health_metrics = {
                'diversification_score': self._calculate_diversification_score(holdings),
                'risk_alignment': self._assess_risk_alignment(holdings, user_profile),
                'performance_analysis': self._analyze_portfolio_performance(holdings),
                'sector_concentration': self._analyze_sector_concentration(holdings),
                'ai_recommendations': []
            }
            
            # Get AI recommendations for portfolio improvement
            improvement_recommendations = await self.ai_service.get_investment_recommendations(
                user_profile=user_profile,
                portfolio_data=portfolio_data
            )
            
            # Analyze each holding with AI
            for holding in holdings:
                if holding.get('symbol'):
                    timing_analysis = await self.ai_service.analyze_when_to_invest(
                        holding['symbol'], 
                        user_profile.get('time_horizon', 'medium_term')
                    )
                    
                    holding_analysis = {
                        'symbol': holding['symbol'],
                        'current_allocation': holding.get('allocation_percent', 0),
                        'recommendation': timing_analysis.get('recommendation', 'HOLD'),
                        'risk_factors': timing_analysis.get('risk_factors', []),
                        'opportunities': timing_analysis.get('entry_signals', [])
                    }
                    
                    health_metrics['ai_recommendations'].append(holding_analysis)
            
            # Overall health score
            health_score = self._calculate_overall_health_score(health_metrics)
            health_metrics['overall_health_score'] = health_score
            health_metrics['health_grade'] = self._get_health_grade(health_score)
            
            # Generate actionable recommendations
            health_metrics['action_items'] = self._generate_portfolio_action_items(
                health_metrics, improvement_recommendations
            )
            
            return health_metrics
            
        except Exception as e:
            print(f"Error performing portfolio health check: {e}")
            return {'error': 'Unable to perform health check'}

    async def get_ai_rebalancing_strategy(self, 
                                        current_portfolio: Dict,
                                        target_allocation: Dict,
                                        user_profile: Dict) -> Dict:
        """
        Generate AI-powered rebalancing strategy with optimal timing
        """
        try:
            rebalancing_strategy = {
                'current_allocation': current_portfolio,
                'target_allocation': target_allocation,
                'rebalancing_actions': [],
                'estimated_costs': {},
                'tax_implications': {},
                'timing_recommendations': {},
                'ai_insights': {}
            }
            
            # Analyze each position for rebalancing
            for symbol, current_weight in current_portfolio.items():
                target_weight = target_allocation.get(symbol, 0)
                
                if abs(current_weight - target_weight) > 0.05:  # 5% threshold
                    # Get AI timing analysis for this rebalancing action
                    timing_analysis = await self.ai_service.analyze_when_to_invest(
                        symbol, user_profile.get('time_horizon', 'medium_term')
                    )
                    
                    action_type = 'BUY' if target_weight > current_weight else 'SELL'
                    weight_change = abs(target_weight - current_weight)
                    
                    rebalancing_action = {
                        'symbol': symbol,
                        'action': action_type,
                        'current_weight': current_weight,
                        'target_weight': target_weight,
                        'weight_change': weight_change,
                        'priority': 'HIGH' if weight_change > 0.1 else 'MEDIUM',
                        'ai_timing': timing_analysis.get('recommendation', 'NEUTRAL'),
                        'optimal_timing': timing_analysis.get('optimal_entry_range', {}),
                        'risk_factors': timing_analysis.get('risk_factors', [])
                    }
                    
                    rebalancing_strategy['rebalancing_actions'].append(rebalancing_action)
            
            # Get market timing insights
            market_outlook = await self.ai_service.get_market_outlook()
            rebalancing_strategy['market_timing'] = {
                'overall_sentiment': market_outlook.get('sentiment_analysis', {}),
                'volatility_forecast': market_outlook.get('volatility_forecast', {}),
                'recommended_approach': self._determine_rebalancing_approach(market_outlook)
            }
            
            # Prioritize actions based on AI insights and market conditions
            rebalancing_strategy['rebalancing_actions'] = sorted(
                rebalancing_strategy['rebalancing_actions'],
                key=lambda x: (x['priority'] == 'HIGH', x['weight_change']),
                reverse=True
            )
            
            return rebalancing_strategy
            
        except Exception as e:
            print(f"Error generating rebalancing strategy: {e}")
            return {}

    def _create_ai_optimized_allocation(self, 
                                      ai_recommendations: List,
                                      allocation_strategy: Dict,
                                      investment_amount: float,
                                      user_profile: Dict,
                                      market_outlook: Dict) -> Dict:
        """Create portfolio allocation based on AI insights"""
        
        # Start with base allocation from AI strategy
        sector_allocation = allocation_strategy.get('sector_allocation', {})
        risk_allocation = allocation_strategy.get('risk_based_allocation', {})
        
        # Convert AI recommendations to portfolio weights
        ai_stock_picks = {}
        total_confidence = sum(rec.confidence for rec in ai_recommendations)
        
        if total_confidence > 0:
            for rec in ai_recommendations:
                weight = (rec.confidence / total_confidence) * 0.6  # Use 60% for AI picks
                ai_stock_picks[rec.symbol] = {
                    'weight': weight,
                    'expected_return': rec.expected_return,
                    'confidence': rec.confidence,
                    'risk_level': rec.risk_level.value
                }
        
        # Combine with sector and asset class diversification
        portfolio_allocation = {
            'ai_stock_picks': ai_stock_picks,
            'sector_diversification': self._create_sector_allocation(sector_allocation),
            'asset_class_allocation': risk_allocation,
            'cash_buffer': 0.1  # 10% cash for opportunities
        }
        
        return portfolio_allocation

    def _calculate_enhanced_metrics(self, portfolio: Dict) -> Dict:
        """Calculate comprehensive portfolio metrics including AI-derived insights"""
        
        metrics = {
            'expected_annual_return': 0,
            'portfolio_risk': 0,
            'sharpe_ratio': 0,
            'max_drawdown': 0,
            'diversification_ratio': 0,
            'ai_confidence_score': 0,
            'risk_adjusted_return': 0
        }
        
        # Calculate metrics from AI stock picks
        ai_picks = portfolio.get('ai_stock_picks', {})
        if ai_picks:
            total_expected_return = sum(
                pick['weight'] * pick['expected_return'] 
                for pick in ai_picks.values()
            )
            
            avg_confidence = sum(pick['confidence'] for pick in ai_picks.values()) / len(ai_picks)
            
            metrics['expected_annual_return'] = total_expected_return
            metrics['ai_confidence_score'] = avg_confidence
        
        # Add traditional portfolio metrics
        metrics['diversification_ratio'] = len(ai_picks) / 10.0  # Normalize by target of 10 stocks
        metrics['portfolio_risk'] = self._estimate_portfolio_risk(portfolio)
        
        if metrics['portfolio_risk'] > 0:
            metrics['sharpe_ratio'] = metrics['expected_annual_return'] / metrics['portfolio_risk']
            metrics['risk_adjusted_return'] = metrics['expected_annual_return'] / (1 + metrics['portfolio_risk'])
        
        return metrics

    async def _generate_rebalancing_recommendations(self, 
                                                  current_portfolio: Optional[Dict],
                                                  target_portfolio: Dict,
                                                  user_profile: Dict) -> List[Dict]:
        """Generate AI-powered rebalancing recommendations"""
        
        recommendations = []
        
        if not current_portfolio:
            return [{
                'action': 'INITIAL_INVESTMENT',
                'recommendation': 'Start with AI-optimized allocation',
                'priority': 'HIGH',
                'reasoning': 'No existing portfolio detected. Recommended allocation based on AI analysis.'
            }]
        
        # Compare current vs target and generate recommendations
        ai_picks = target_portfolio.get('ai_stock_picks', {})
        
        for symbol, target_data in ai_picks.items():
            recommendation = {
                'symbol': symbol,
                'action': 'BUY',
                'target_weight': target_data['weight'],
                'expected_return': target_data['expected_return'],
                'confidence': target_data['confidence'],
                'priority': 'HIGH' if target_data['confidence'] > 0.7 else 'MEDIUM',
                'reasoning': f"AI recommendation with {target_data['confidence']:.1%} confidence"
            }
            recommendations.append(recommendation)
        
        return recommendations

    async def _fallback_portfolio_optimization(self, user_profile: Dict, investment_amount: float) -> Dict:
        """Fallback to traditional optimization when AI service fails"""
        
        risk_tolerance = user_profile.get('risk_profile', 'moderate').lower()
        
        # Simple rule-based allocation
        if risk_tolerance == 'conservative':
            allocation = {'equity': 0.4, 'debt': 0.5, 'gold': 0.1}
        elif risk_tolerance == 'aggressive':
            allocation = {'equity': 0.8, 'debt': 0.1, 'gold': 0.1}
        else:  # moderate
            allocation = {'equity': 0.6, 'debt': 0.3, 'gold': 0.1}
        
        return {
            'traditional_allocation': allocation,
            'investment_amount': investment_amount,
            'fallback_mode': True,
            'message': 'Using traditional optimization due to AI service unavailability'
        }

    def _format_portfolio_data(self, holdings: List[Dict]) -> Dict:
        """Format portfolio holdings for AI analysis"""
        
        total_value = sum(holding.get('current_value', 0) for holding in holdings)
        
        return {
            'holdings': holdings,
            'total_value': total_value,
            'cash_balance': 0,  # Assume no cash for now
            'sector_allocation': self._calculate_current_sector_allocation(holdings),
            'risk_metrics': self._calculate_basic_risk_metrics(holdings)
        }

    # Helper methods
    def _calculate_diversification_score(self, holdings: List[Dict]) -> float:
        """Calculate portfolio diversification score (0-1)"""
        if not holdings:
            return 0
        
        # Simple diversification score based on number of holdings and sector spread
        num_holdings = len(holdings)
        sectors = set()
        
        for holding in holdings:
            symbol = holding.get('symbol', '')
            # Determine sector from symbol (simplified)
            for sector, symbols in self.sector_allocations.items():
                if symbol in symbols:
                    sectors.add(sector)
                    break
        
        holdings_score = min(num_holdings / 15, 1.0)  # Optimal around 15 holdings
        sector_score = len(sectors) / len(self.sector_allocations)
        
        return (holdings_score + sector_score) / 2

    def _assess_risk_alignment(self, holdings: List[Dict], user_profile: Dict) -> Dict:
        """Assess if portfolio risk aligns with user profile"""
        
        risk_tolerance = user_profile.get('risk_profile', 'moderate').lower()
        
        # Calculate portfolio risk based on holdings
        high_risk_symbols = ['BAJFINANCE.NS', 'TECHM.NS', 'AXISBANK.NS']  # Example
        medium_risk_symbols = ['TCS.NS', 'HDFCBANK.NS', 'RELIANCE.NS']
        
        high_risk_allocation = sum(
            holding.get('allocation_percent', 0) 
            for holding in holdings 
            if holding.get('symbol') in high_risk_symbols
        )
        
        alignment_score = 1.0  # Default perfect alignment
        
        if risk_tolerance == 'conservative' and high_risk_allocation > 30:
            alignment_score = max(0, 1 - (high_risk_allocation - 30) / 70)
        elif risk_tolerance == 'aggressive' and high_risk_allocation < 30:
            alignment_score = high_risk_allocation / 30
        
        return {
            'alignment_score': alignment_score,
            'risk_level': 'HIGH' if high_risk_allocation > 50 else 'MEDIUM' if high_risk_allocation > 20 else 'LOW',
            'recommendation': 'ALIGNED' if alignment_score > 0.8 else 'NEEDS_ADJUSTMENT'
        }

    def _analyze_portfolio_performance(self, holdings: List[Dict]) -> Dict:
        """Analyze portfolio performance (mock implementation)"""
        
        # Mock performance data
        total_return = random.uniform(-10, 25)  # Random return between -10% to 25%
        
        return {
            'total_return_percent': round(total_return, 2),
            'annualized_return': round(total_return * 1.1, 2),  # Slightly higher annualized
            'volatility': round(random.uniform(15, 35), 2),
            'benchmark_comparison': round(total_return - random.uniform(8, 12), 2),
            'performance_grade': 'A' if total_return > 15 else 'B' if total_return > 8 else 'C'
        }

    def _analyze_sector_concentration(self, holdings: List[Dict]) -> Dict:
        """Analyze sector concentration in portfolio"""
        
        sector_weights = {}
        
        for holding in holdings:
            symbol = holding.get('symbol', '')
            weight = holding.get('allocation_percent', 0)
            
            # Find sector for symbol
            for sector, symbols in self.sector_allocations.items():
                if symbol in symbols:
                    sector_weights[sector] = sector_weights.get(sector, 0) + weight
                    break
        
        max_concentration = max(sector_weights.values()) if sector_weights else 0
        
        return {
            'sector_weights': sector_weights,
            'max_concentration': max_concentration,
            'concentration_risk': 'HIGH' if max_concentration > 40 else 'MEDIUM' if max_concentration > 25 else 'LOW',
            'diversified_sectors': len(sector_weights)
        }

    def _calculate_overall_health_score(self, metrics: Dict) -> float:
        """Calculate overall portfolio health score"""
        
        diversification_score = metrics.get('diversification_score', 0.5)
        risk_alignment_score = metrics.get('risk_alignment', {}).get('alignment_score', 0.5)
        
        # Weight different factors
        health_score = (
            diversification_score * 0.3 +
            risk_alignment_score * 0.4 +
            0.3  # Base score for having a portfolio
        )
        
        return min(1.0, max(0.0, health_score))

    def _get_health_grade(self, score: float) -> str:
        """Convert health score to letter grade"""
        if score >= 0.9:
            return 'A+'
        elif score >= 0.8:
            return 'A'
        elif score >= 0.7:
            return 'B+'
        elif score >= 0.6:
            return 'B'
        elif score >= 0.5:
            return 'C+'
        else:
            return 'C'

    def _generate_portfolio_action_items(self, 
                                       health_metrics: Dict,
                                       ai_recommendations: List) -> List[Dict]:
        """Generate actionable recommendations for portfolio improvement"""
        
        action_items = []
        
        # Diversification recommendations
        if health_metrics.get('diversification_score', 0) < 0.7:
            action_items.append({
                'priority': 'HIGH',
                'action': 'IMPROVE_DIVERSIFICATION',
                'description': 'Add more holdings across different sectors to reduce concentration risk',
                'specific_recommendations': [rec.symbol for rec in ai_recommendations[:3]]
            })
        
        # Risk alignment recommendations
        risk_alignment = health_metrics.get('risk_alignment', {})
        if risk_alignment.get('alignment_score', 1) < 0.8:
            action_items.append({
                'priority': 'MEDIUM',
                'action': 'ADJUST_RISK_PROFILE',
                'description': f'Portfolio risk level ({risk_alignment.get("risk_level", "UNKNOWN")}) may not align with your profile',
                'specific_recommendations': ['Consider rebalancing based on AI recommendations']
            })
        
        return action_items

    def _create_sector_allocation(self, sector_data: Dict) -> Dict:
        """Create sector-based allocation from AI analysis"""
        
        # Default sector allocation if no AI data
        default_sectors = {
            'Technology': 0.25,
            'Banking': 0.20,
            'FMCG': 0.15,
            'Energy': 0.15,
            'Pharmaceuticals': 0.10,
            'Auto': 0.10,
            'Metals': 0.05
        }
        
        return sector_data if sector_data else default_sectors

    def _estimate_portfolio_risk(self, portfolio: Dict) -> float:
        """Estimate portfolio risk based on allocation"""
        
        # Simple risk estimation
        ai_picks = portfolio.get('ai_stock_picks', {})
        
        if not ai_picks:
            return 0.2  # Default moderate risk
        
        # Weight risk by allocation
        weighted_risk = 0
        for symbol, data in ai_picks.items():
            risk_level = data.get('risk_level', 'MEDIUM')
            weight = data.get('weight', 0)
            
            risk_score = {
                'LOW': 0.1,
                'MEDIUM': 0.2,
                'HIGH': 0.3,
                'VERY_HIGH': 0.4
            }.get(risk_level, 0.2)
            
            weighted_risk += weight * risk_score
        
        return weighted_risk

    def _determine_rebalancing_approach(self, market_outlook: Dict) -> str:
        """Determine optimal rebalancing approach based on market conditions"""
        
        volatility = market_outlook.get('volatility_forecast', {}).get('level', 0.5)
        trend = market_outlook.get('overall_direction', {}).get('trend', 'neutral')
        
        if volatility > 0.7:
            return 'GRADUAL_REBALANCING'  # High volatility - rebalance slowly
        elif trend == 'bullish':
            return 'AGGRESSIVE_REBALANCING'  # Good market - rebalance quickly
        else:
            return 'MODERATE_REBALANCING'  # Normal approach

    def _calculate_current_sector_allocation(self, holdings: List[Dict]) -> Dict:
        """Calculate current sector allocation from holdings"""
        
        sector_allocation = {}
        total_value = sum(holding.get('current_value', 0) for holding in holdings)
        
        if total_value == 0:
            return {}
        
        for holding in holdings:
            symbol = holding.get('symbol', '')
            value = holding.get('current_value', 0)
            
            # Find sector for symbol
            for sector, symbols in self.sector_allocations.items():
                if symbol in symbols:
                    sector_allocation[sector] = sector_allocation.get(sector, 0) + (value / total_value)
                    break
        
        return sector_allocation

    def _calculate_basic_risk_metrics(self, holdings: List[Dict]) -> Dict:
        """Calculate basic risk metrics for portfolio"""
        
        return {
            'concentration_risk': len(holdings) / 15.0,  # Normalize by target holdings
            'sector_diversification': len(set(h.get('sector', 'Unknown') for h in holdings)) / 7,  # 7 sectors
            'volatility_estimate': random.uniform(0.15, 0.35)  # Mock volatility
        }