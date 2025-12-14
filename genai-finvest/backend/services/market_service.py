import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List
import random

class MarketDataService:
    def __init__(self):
        self.indian_stocks = {
            'RELIANCE.NS': 'Reliance Industries',
            'TCS.NS': 'Tata Consultancy Services',
            'HDFCBANK.NS': 'HDFC Bank',
            'INFY.NS': 'Infosys',
            'HINDUNILVR.NS': 'Hindustan Unilever',
            'ICICIBANK.NS': 'ICICI Bank',
            'SBIN.NS': 'State Bank of India',
            'BHARTIARTL.NS': 'Bharti Airtel',
            'ITC.NS': 'ITC Limited',
            'KOTAKBANK.NS': 'Kotak Mahindra Bank'
        }
        
    def get_market_data(self, symbol: str) -> Dict:
        """Fetch real-time market data for a given symbol"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            hist = ticker.history(period="5d")
            
            if hist.empty:
                return self._get_mock_data(symbol)
                
            current_price = hist['Close'].iloc[-1]
            previous_price = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
            change = current_price - previous_price
            change_percent = (change / previous_price) * 100
            
            return {
                'symbol': symbol,
                'price': round(current_price, 2),
                'change': round(change, 2),
                'change_percent': round(change_percent, 2),
                'volume': int(hist['Volume'].iloc[-1]),
                'timestamp': datetime.now(),
                'name': info.get('longName', symbol)
            }
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return self._get_mock_data(symbol)
    
    def _get_mock_data(self, symbol: str) -> Dict:
        """Generate mock market data for demo purposes"""
        base_prices = {
            'RELIANCE.NS': 2800,
            'TCS.NS': 3600,
            'HDFCBANK.NS': 1650,
            'INFY.NS': 1500,
            'HINDUNILVR.NS': 2400,
            'ICICIBANK.NS': 1100,
            'SBIN.NS': 750,
            'BHARTIARTL.NS': 900,
            'ITC.NS': 450,
            'KOTAKBANK.NS': 1800
        }
        
        base_price = base_prices.get(symbol, 1000)
        price_variation = random.uniform(-0.05, 0.05)  # ±5% variation
        current_price = base_price * (1 + price_variation)
        
        change = random.uniform(-50, 50)
        change_percent = (change / current_price) * 100
        
        return {
            'symbol': symbol,
            'price': round(current_price, 2),
            'change': round(change, 2),
            'change_percent': round(change_percent, 2),
            'volume': random.randint(100000, 5000000),
            'timestamp': datetime.now(),
            'name': self.indian_stocks.get(symbol, symbol)
        }
    
    def get_market_overview(self) -> Dict:
        """Get overview of Indian market indices"""
        indices = {
            '^NSEI': 'NIFTY 50',
            '^BSESN': 'BSE SENSEX'
        }
        
        overview = {}
        for symbol, name in indices.items():
            try:
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period="2d")
                if not hist.empty:
                    current = hist['Close'].iloc[-1]
                    previous = hist['Close'].iloc[-2] if len(hist) > 1 else current
                    change = current - previous
                    change_percent = (change / previous) * 100
                    
                    overview[name] = {
                        'value': round(current, 2),
                        'change': round(change, 2),
                        'change_percent': round(change_percent, 2)
                    }
                else:
                    # Mock data for indices
                    base_values = {'^NSEI': 21000, '^BSESN': 69000}
                    base_value = base_values.get(symbol, 20000)
                    variation = random.uniform(-0.02, 0.02)
                    current = base_value * (1 + variation)
                    change = base_value * variation
                    change_percent = variation * 100
                    
                    overview[name] = {
                        'value': round(current, 2),
                        'change': round(change, 2),
                        'change_percent': round(change_percent, 2)
                    }
            except Exception as e:
                print(f"Error fetching {name}: {e}")
                # Fallback to mock data
                base_values = {'^NSEI': 21000, '^BSESN': 69000}
                base_value = base_values.get(symbol, 20000)
                variation = random.uniform(-0.02, 0.02)
                current = base_value * (1 + variation)
                change = base_value * variation
                change_percent = variation * 100
                
                overview[name] = {
                    'value': round(current, 2),
                    'change': round(change, 2),
                    'change_percent': round(change_percent, 2)
                }
        
        return overview
    
    def get_top_stocks(self) -> List[Dict]:
        """Get top performing Indian stocks"""
        stocks_data = []
        for symbol in list(self.indian_stocks.keys())[:5]:  # Top 5 for demo
            data = self.get_market_data(symbol)
            stocks_data.append(data)
        
        # Sort by change percent
        return sorted(stocks_data, key=lambda x: x['change_percent'], reverse=True)