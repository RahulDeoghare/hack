import random
from typing import Dict, List
from datetime import datetime

class AIExplanationService:
    def __init__(self):
        self.explanation_templates = {
            'portfolio_allocation': [
                "Based on your {risk_tolerance} risk profile and {time_horizon} investment horizon, I've allocated {equity_pct}% to equities for growth potential.",
                "The {debt_pct}% allocation to debt instruments provides stability and reduces overall portfolio volatility.",
                "Given current market conditions with {sentiment} sentiment, this allocation balances growth and safety."
            ],
            'market_analysis': [
                "Current market sentiment is {sentiment_level} with {bullish_pct}% bullish indicators from news and social media analysis.",
                "Key market drivers include {key_themes} which are creating {impact} on sector performance.",
                "Technical indicators suggest {direction} momentum in the near term."
            ],
            'risk_assessment': [
                "Your portfolio carries a {risk_score}% risk score, which aligns with your {risk_tolerance} risk tolerance.",
                "Diversification across {asset_count} asset classes helps mitigate concentration risk.",
                "The Sharpe ratio of {sharpe_ratio} indicates good risk-adjusted returns."
            ]
        }
    
    def generate_portfolio_explanation(self, portfolio_data: Dict, 
                                     user_preferences: Dict) -> str:
        """Generate natural language explanation for portfolio allocation"""
        
        equity_allocation = sum([
            alloc['allocation_percent'] for alloc in portfolio_data['allocations'] 
            if alloc['category'] == 'equity'
        ])
        
        debt_allocation = sum([
            alloc['allocation_percent'] for alloc in portfolio_data['allocations'] 
            if alloc['category'] == 'debt'
        ])
        
        explanation_parts = []
        
        # Portfolio allocation explanation
        explanation_parts.append(
            f"I've designed this portfolio specifically for your {user_preferences.get('risk_tolerance', 'medium')} "
            f"risk profile and {user_preferences.get('time_horizon', 'medium')} investment horizon. "
            f"The {equity_allocation:.1f}% equity allocation provides growth potential, while "
            f"{debt_allocation:.1f}% in debt instruments offers stability and income generation."
        )
        
        # Risk explanation
        explanation_parts.append(
            f"With an expected annual return of {portfolio_data['total_expected_return']:.1f}% "
            f"and a risk score of {portfolio_data['total_risk_score']:.1f}%, this portfolio "
            f"strikes an optimal balance between growth and risk management."
        )
        
        # Diversification explanation
        asset_count = len(portfolio_data['allocations'])
        explanation_parts.append(
            f"Diversification across {asset_count} different asset classes helps reduce overall "
            f"portfolio volatility while capturing returns from multiple market segments."
        )
        
        # Market context
        explanation_parts.append(
            "This allocation considers current Indian market dynamics, including RBI monetary policy, "
            "inflation trends, and global economic factors that impact domestic markets."
        )
        
        return " ".join(explanation_parts)
    
    def generate_investment_strategy_explanation(self, strategy: Dict, 
                                               market_context: Dict) -> str:
        """Generate explanation for investment strategy recommendations"""
        
        sentiment_score = market_context.get('overall_sentiment', 0)
        sentiment_description = self._get_sentiment_description(sentiment_score)
        
        explanation_parts = []
        
        # Strategy rationale
        explanation_parts.append(
            f"Given the current market sentiment of {sentiment_description} "
            f"({sentiment_score:.2f} on a scale of -1 to 1), I recommend a "
            f"{strategy.get('title', 'balanced')} investment approach."
        )
        
        # Market analysis integration
        key_themes = market_context.get('key_themes', [])
        if key_themes:
            explanation_parts.append(
                f"Key market themes currently driving sentiment include {', '.join(key_themes[:3])}. "
                f"These factors suggest {strategy.get('rationale', 'maintaining diversified exposure')}."
            )
        
        # Risk assessment
        explanation_parts.append(
            f"This strategy carries a {strategy.get('risk_level', 'moderate')} risk level, "
            f"which I've determined based on current market volatility and your investment profile."
        )
        
        # Expected timeline
        explanation_parts.append(
            f"The recommended timeline for this strategy is {strategy.get('expected_timeline', '3-6 months')}, "
            f"allowing sufficient time for the market to reflect the underlying fundamentals."
        )
        
        return " ".join(explanation_parts)
    
    def generate_rebalancing_explanation(self, suggestions: List[str], 
                                       current_allocation: Dict) -> str:
        """Generate explanation for portfolio rebalancing recommendations"""
        
        explanation_parts = []
        
        explanation_parts.append(
            "Based on my continuous analysis of market conditions and your portfolio performance, "
            "I've identified several optimization opportunities:"
        )
        
        for i, suggestion in enumerate(suggestions, 1):
            explanation_parts.append(f"{i}. {suggestion}")
        
        explanation_parts.append(
            "These recommendations are designed to maintain your target risk profile while "
            "capitalizing on current market inefficiencies and trends."
        )
        
        explanation_parts.append(
            "Remember, portfolio rebalancing should be done gradually and in consultation with "
            "your financial goals and tax implications."
        )
        
        return " ".join(explanation_parts)
    
    def generate_market_insight_explanation(self, market_data: Dict, 
                                          sentiment_data: Dict) -> str:
        """Generate explanation for current market insights"""
        
        explanation_parts = []
        
        # Market performance summary
        nifty_change = market_data.get('NIFTY 50', {}).get('change_percent', 0)
        sensex_change = market_data.get('BSE SENSEX', {}).get('change_percent', 0)
        
        market_direction = "positive" if (nifty_change + sensex_change) / 2 > 0 else "negative"
        
        explanation_parts.append(
            f"Indian markets are showing {market_direction} momentum with NIFTY 50 "
            f"moving {nifty_change:+.2f}% and BSE SENSEX changing {sensex_change:+.2f}%. "
        )
        
        # Sentiment integration
        sentiment_score = sentiment_data.get('overall_sentiment', 0)
        sentiment_description = self._get_sentiment_description(sentiment_score)
        
        explanation_parts.append(
            f"Market sentiment analysis reveals {sentiment_description} conditions "
            f"with {sentiment_data.get('bullish_percent', 50):.1f}% bullish sentiment "
            f"and {sentiment_data.get('bearish_percent', 30):.1f}% bearish sentiment from "
            f"news and social media sources."
        )
        
        # Key themes
        key_themes = sentiment_data.get('key_themes', [])
        if key_themes:
            explanation_parts.append(
                f"Key factors influencing current market dynamics include {', '.join(key_themes[:3])}. "
                f"These themes are creating both opportunities and risks across different sectors."
            )
        
        # Investment implication
        if sentiment_score > 0.2:
            explanation_parts.append(
                "The positive sentiment environment suggests potential for tactical equity overweighting, "
                "while maintaining diversification across asset classes."
            )
        elif sentiment_score < -0.2:
            explanation_parts.append(
                "Current bearish sentiment indicates a defensive positioning may be prudent, "
                "with increased allocation to quality debt instruments and gold."
            )
        else:
            explanation_parts.append(
                "Neutral market sentiment supports a balanced investment approach with "
                "regular portfolio rebalancing based on fundamental analysis."
            )
        
        return " ".join(explanation_parts)
    
    def _get_sentiment_description(self, sentiment_score: float) -> str:
        """Convert sentiment score to descriptive text"""
        if sentiment_score > 0.3:
            return "strongly bullish"
        elif sentiment_score > 0.1:
            return "moderately bullish"
        elif sentiment_score > -0.1:
            return "neutral"
        elif sentiment_score > -0.3:
            return "moderately bearish"
        else:
            return "strongly bearish"
    
    def generate_sip_explanation(self, sip_recommendation: Dict, 
                               user_profile: Dict) -> str:
        """Generate explanation for SIP recommendations"""
        
        explanation_parts = []
        
        explanation_parts.append(
            f"Based on your monthly income and expenses analysis, I recommend a SIP amount of "
            f"₹{sip_recommendation['recommended_sip_amount']:,.0f} per month, which represents "
            f"{sip_recommendation['percentage_of_income']}% of your monthly income."
        )
        
        explanation_parts.append(
            f"This systematic approach helps average out market volatility over your "
            f"{sip_recommendation['investment_horizon_years']}-year investment horizon. "
            f"With consistent investing and an expected return rate, this could potentially "
            f"build a corpus of approximately ₹{sip_recommendation['expected_corpus']:,.0f}."
        )
        
        explanation_parts.append(
            "SIP investing leverages rupee cost averaging, automatically buying more units when "
            "prices are low and fewer when prices are high, potentially improving your average "
            "cost per unit over time."
        )
        
        return " ".join(explanation_parts)