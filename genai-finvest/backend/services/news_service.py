import requests
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import os
from dotenv import load_dotenv
import random
import asyncio
import aiohttp

load_dotenv()

class NewsService:
    def __init__(self):
        self.news_api_key = os.getenv("NEWS_API_KEY")
        self.base_url = "https://newsapi.org/v2"
        
        # Financial news sources
        self.financial_sources = [
            'economic-times',
            'business-today',
            'moneycontrol-com',
            'the-times-of-india',
            'financial-express'
        ]
        
        # Market-related keywords for filtering
        self.market_keywords = [
            'stock market', 'NSE', 'BSE', 'NIFTY', 'SENSEX',
            'share price', 'equity', 'mutual fund', 'investment',
            'RBI', 'inflation', 'GDP', 'economy', 'budget'
        ]
    
    async def get_market_news(self, limit: int = 20) -> List[Dict]:
        """Get latest market news from multiple sources"""
        if not self.news_api_key:
            return self._get_mock_news(limit)
        
        try:
            # Get news from multiple queries to ensure good coverage
            all_news = []
            
            # Query for Indian market news
            queries = [
                'Indian stock market',
                'NSE BSE trading',
                'India economy finance',
                'RBI monetary policy',
                'Indian companies earnings'
            ]
            
            for query in queries[:2]:  # Limit to avoid API rate limits
                news = await self._fetch_news_by_query(query, limit // 2)
                all_news.extend(news)
            
            # Remove duplicates and sort by relevance/date
            seen_titles = set()
            unique_news = []
            
            for article in all_news:
                if article['title'] not in seen_titles:
                    seen_titles.add(article['title'])
                    unique_news.append(article)
            
            # Sort by publishedAt (most recent first)
            unique_news.sort(key=lambda x: x['published_at'], reverse=True)
            
            return unique_news[:limit]
            
        except Exception as e:
            print(f"Error fetching news: {e}")
            return self._get_mock_news(limit)
    
    async def _fetch_news_by_query(self, query: str, limit: int) -> List[Dict]:
        """Fetch news for a specific query"""
        url = f"{self.base_url}/everything"
        params = {
            'q': query,
            'language': 'en',
            'sortBy': 'publishedAt',
            'pageSize': limit,
            'apiKey': self.news_api_key
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return self._process_news_articles(data.get('articles', []))
                else:
                    return []
    
    def _process_news_articles(self, articles: List[Dict]) -> List[Dict]:
        """Process and clean news articles"""
        processed = []
        
        for article in articles:
            # Skip articles without proper content
            if not article.get('title') or not article.get('description'):
                continue
            
            # Calculate sentiment score (mock implementation)
            sentiment_score = self._calculate_sentiment(article['title'] + ' ' + (article['description'] or ''))
            
            processed_article = {
                'title': article['title'],
                'description': article['description'],
                'url': article['url'],
                'source': article['source']['name'],
                'published_at': article['publishedAt'],
                'sentiment_score': sentiment_score,
                'category': self._categorize_news(article['title']),
                'image_url': article.get('urlToImage'),
                'relevance_score': self._calculate_relevance(article)
            }
            
            processed.append(processed_article)
        
        return processed
    
    def _calculate_sentiment(self, text: str) -> float:
        """Calculate sentiment score for news text (mock implementation)"""
        # This is a simplified sentiment analysis
        # In production, use proper NLP libraries like VADER, TextBlob, or API services
        
        positive_words = [
            'gain', 'rise', 'bull', 'positive', 'growth', 'profit', 'high', 'surge',
            'rally', 'boost', 'strong', 'robust', 'uptick', 'advance', 'soar'
        ]
        
        negative_words = [
            'fall', 'drop', 'bear', 'negative', 'decline', 'loss', 'low', 'crash',
            'plunge', 'weak', 'slump', 'downturn', 'recession', 'deficit', 'volatile'
        ]
        
        text_lower = text.lower()
        
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        # Normalize to [-1, 1] range
        total_words = len(text.split())
        if total_words == 0:
            return 0.0
        
        sentiment = (positive_count - negative_count) / max(total_words * 0.1, 1)
        return max(-1.0, min(1.0, sentiment))
    
    def _categorize_news(self, title: str) -> str:
        """Categorize news based on title keywords"""
        title_lower = title.lower()
        
        if any(word in title_lower for word in ['nifty', 'sensex', 'index', 'market']):
            return 'Market'
        elif any(word in title_lower for word in ['rbi', 'policy', 'rate', 'inflation']):
            return 'Policy'
        elif any(word in title_lower for word in ['earnings', 'result', 'profit', 'revenue']):
            return 'Earnings'
        elif any(word in title_lower for word in ['ipo', 'listing', 'public']):
            return 'IPO'
        elif any(word in title_lower for word in ['merger', 'acquisition', 'deal']):
            return 'Corporate'
        else:
            return 'General'
    
    def _calculate_relevance(self, article: Dict) -> float:
        """Calculate relevance score for financial news"""
        title = article.get('title', '').lower()
        description = article.get('description', '').lower()
        text = f"{title} {description}"
        
        # Check for financial keywords
        keyword_matches = sum(1 for keyword in self.market_keywords if keyword in text)
        
        # Time relevance (recent news is more relevant)
        try:
            published_date = datetime.strptime(article['publishedAt'][:19], '%Y-%m-%dT%H:%M:%S')
            hours_ago = (datetime.now() - published_date).total_seconds() / 3600
            time_factor = max(0, 1 - (hours_ago / 168))  # Decay over a week
        except:
            time_factor = 0.5
        
        # Combine factors
        relevance = (keyword_matches * 0.3 + time_factor * 0.7)
        return min(1.0, relevance)
    
    def _get_mock_news(self, limit: int) -> List[Dict]:
        """Generate mock financial news for testing"""
        mock_articles = [
            {
                'title': 'NIFTY 50 reaches new all-time high amid strong FII inflows',
                'description': 'The benchmark index gained 1.2% as foreign institutional investors poured money into Indian equities.',
                'url': 'https://example.com/news1',
                'source': 'Economic Times',
                'published_at': (datetime.now() - timedelta(hours=2)).isoformat(),
                'sentiment_score': 0.8,
                'category': 'Market',
                'image_url': None,
                'relevance_score': 0.9
            },
            {
                'title': 'RBI maintains repo rate at 6.50%, focuses on inflation management',
                'description': 'The central bank decided to hold rates steady while monitoring inflation trends.',
                'url': 'https://example.com/news2',
                'source': 'Business Standard',
                'published_at': (datetime.now() - timedelta(hours=4)).isoformat(),
                'sentiment_score': 0.1,
                'category': 'Policy',
                'image_url': None,
                'relevance_score': 0.85
            },
            {
                'title': 'IT sector shows resilience with strong Q3 earnings',
                'description': 'Major IT companies reported better-than-expected quarterly results despite global headwinds.',
                'url': 'https://example.com/news3',
                'source': 'Moneycontrol',
                'published_at': (datetime.now() - timedelta(hours=6)).isoformat(),
                'sentiment_score': 0.6,
                'category': 'Earnings',
                'image_url': None,
                'relevance_score': 0.8
            },
            {
                'title': 'Banking stocks decline on concerns over NPA levels',
                'description': 'Public sector banks faced selling pressure due to worries about asset quality.',
                'url': 'https://example.com/news4',
                'source': 'Financial Express',
                'published_at': (datetime.now() - timedelta(hours=8)).isoformat(),
                'sentiment_score': -0.5,
                'category': 'Market',
                'image_url': None,
                'relevance_score': 0.75
            },
            {
                'title': 'Government announces new infrastructure spending package',
                'description': 'The finance ministry unveiled a ₹2 lakh crore infrastructure investment plan.',
                'url': 'https://example.com/news5',
                'source': 'Times of India',
                'published_at': (datetime.now() - timedelta(hours=12)).isoformat(),
                'sentiment_score': 0.7,
                'category': 'Policy',
                'image_url': None,
                'relevance_score': 0.7
            }
        ]
        
        # Add some randomization to mock data
        for article in mock_articles:
            article['sentiment_score'] += random.uniform(-0.1, 0.1)
            article['relevance_score'] += random.uniform(-0.05, 0.05)
        
        return mock_articles[:limit]
    
    def get_news_by_category(self, category: str, limit: int = 10) -> List[Dict]:
        """Get news filtered by category"""
        all_news = asyncio.run(self.get_market_news(limit * 2))
        
        if category.lower() == 'all':
            return all_news[:limit]
        
        filtered_news = [
            news for news in all_news 
            if news['category'].lower() == category.lower()
        ]
        
        return filtered_news[:limit]
    
    def get_sentiment_summary(self) -> Dict:
        """Get overall market sentiment from news"""
        news_articles = asyncio.run(self.get_market_news(50))
        
        if not news_articles:
            return {
                'overall_sentiment': 'Neutral',
                'sentiment_score': 0.0,
                'positive_news': 0,
                'negative_news': 0,
                'neutral_news': 0,
                'confidence': 0.5
            }
        
        # Calculate sentiment metrics
        sentiments = [article['sentiment_score'] for article in news_articles]
        avg_sentiment = sum(sentiments) / len(sentiments)
        
        positive_count = len([s for s in sentiments if s > 0.2])
        negative_count = len([s for s in sentiments if s < -0.2])
        neutral_count = len(sentiments) - positive_count - negative_count
        
        # Determine overall sentiment
        if avg_sentiment > 0.2:
            overall = 'Positive'
        elif avg_sentiment < -0.2:
            overall = 'Negative'
        else:
            overall = 'Neutral'
        
        return {
            'overall_sentiment': overall,
            'sentiment_score': round(avg_sentiment, 3),
            'positive_news': positive_count,
            'negative_news': negative_count,
            'neutral_news': neutral_count,
            'confidence': min(0.9, abs(avg_sentiment) + 0.5),
            'total_articles': len(news_articles)
        }