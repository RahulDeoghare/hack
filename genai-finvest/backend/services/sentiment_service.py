import random
import numpy as np
from typing import Dict, List
from datetime import datetime

class SentimentService:
    def __init__(self):
        self.news_sources = [
            "Economic Times", "Business Standard", "Mint", "Moneycontrol", 
            "CNBC-TV18", "Bloomberg Quint", "Financial Express"
        ]
        
        self.market_themes = [
            "RBI Policy Rate", "Inflation Concerns", "GDP Growth", "FII Flows",
            "Global Markets", "Rupee Volatility", "Monsoon Impact", "Election Impact",
            "Tech Earnings", "Banking Sector", "Auto Sales", "Real Estate"
        ]
    
    def analyze_market_sentiment(self) -> Dict:
        """Analyze overall market sentiment using mock data"""
        # Generate realistic sentiment distribution
        bullish = random.uniform(20, 70)
        bearish = random.uniform(15, 60)
        neutral = 100 - bullish - bearish
        
        # Ensure valid percentages
        if neutral < 0:
            excess = abs(neutral)
            bullish -= excess / 2
            bearish -= excess / 2
            neutral = 100 - bullish - bearish
        
        # Calculate overall sentiment score (-1 to 1)
        overall_sentiment = (bullish - bearish) / 100
        
        # Select random key themes
        key_themes = random.sample(self.market_themes, k=random.randint(3, 6))
        
        return {
            'overall_sentiment': round(overall_sentiment, 3),
            'bullish_percent': round(bullish, 1),
            'bearish_percent': round(bearish, 1),
            'neutral_percent': round(neutral, 1),
            'key_themes': key_themes,
            'confidence_score': random.uniform(0.7, 0.95),
            'timestamp': datetime.now()
        }
    
    def analyze_sector_sentiment(self, sector: str) -> Dict:
        """Analyze sentiment for a specific sector"""
        sector_multipliers = {
            'Technology': 1.2,
            'Banking': 0.9,
            'Pharmaceuticals': 1.1,
            'Auto': 0.8,
            'FMCG': 1.0,
            'Energy': 0.7,
            'Infrastructure': 0.9,
            'Metals': 0.8
        }
        
        base_sentiment = self.analyze_market_sentiment()
        multiplier = sector_multipliers.get(sector, 1.0)
        
        # Adjust sentiment based on sector performance
        adjusted_sentiment = base_sentiment['overall_sentiment'] * multiplier
        adjusted_sentiment = max(-1.0, min(1.0, adjusted_sentiment))  # Clamp to [-1, 1]
        
        return {
            'sector': sector,
            'sentiment_score': round(adjusted_sentiment, 3),
            'sector_themes': random.sample([
                f"{sector} Earnings", f"{sector} Policy", f"{sector} Innovation",
                f"Global {sector} Trends", f"{sector} Regulatory Changes"
            ], k=2),
            'timestamp': datetime.now()
        }
    
    def get_news_sentiment_summary(self) -> List[Dict]:
        """Get sentiment summary from various news sources"""
        summaries = []
        
        for source in random.sample(self.news_sources, k=4):
            sentiment_score = random.uniform(-0.5, 0.5)
            article_count = random.randint(5, 25)
            
            summaries.append({
                'source': source,
                'sentiment_score': round(sentiment_score, 3),
                'article_count': article_count,
                'key_topics': random.sample(self.market_themes, k=3),
                'last_updated': datetime.now()
            })
        
        return summaries
    
    def generate_sentiment_insights(self) -> Dict:
        """Generate actionable insights from sentiment analysis"""
        market_sentiment = self.analyze_market_sentiment()
        
        insights = []
        if market_sentiment['overall_sentiment'] > 0.3:
            insights.append("Strong bullish sentiment suggests potential upward momentum")
            insights.append("Consider increasing equity allocation for short-term gains")
        elif market_sentiment['overall_sentiment'] < -0.3:
            insights.append("Bearish sentiment indicates potential market correction")
            insights.append("Consider defensive positioning with bonds and gold")
        else:
            insights.append("Neutral sentiment suggests sideways market movement")
            insights.append("Balanced allocation across asset classes recommended")
        
        return {
            'insights': insights,
            'confidence_level': 'High' if market_sentiment['confidence_score'] > 0.8 else 'Medium',
            'recommended_action': self._get_recommended_action(market_sentiment['overall_sentiment']),
            'timestamp': datetime.now()
        }
    
    def _get_recommended_action(self, sentiment_score: float) -> str:
        """Get recommended action based on sentiment score"""
        if sentiment_score > 0.3:
            return "BULLISH: Increase equity exposure, consider growth stocks"
        elif sentiment_score < -0.3:
            return "BEARISH: Reduce risk, increase defensive assets"
        else:
            return "NEUTRAL: Maintain balanced portfolio allocation"