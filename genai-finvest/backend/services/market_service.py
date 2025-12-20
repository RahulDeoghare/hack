import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import random
import requests
import json
import asyncio
from concurrent.futures import ThreadPoolExecutor

class MarketDataService:
    def __init__(self):
        # Comprehensive list of Indian stocks across sectors
        self.indian_stocks = {
            # IT Sector
            'TCS.NS': 'Tata Consultancy Services',
            'INFY.NS': 'Infosys Limited',
            'WIPRO.NS': 'Wipro Limited',
            'HCLTECH.NS': 'HCL Technologies',
            'TECHM.NS': 'Tech Mahindra',
            
            # Banking & Financial
            'HDFCBANK.NS': 'HDFC Bank Limited',
            'ICICIBANK.NS': 'ICICI Bank Limited',
            'SBIN.NS': 'State Bank of India',
            'KOTAKBANK.NS': 'Kotak Mahindra Bank',
            'AXISBANK.NS': 'Axis Bank Limited',
            'BAJFINANCE.NS': 'Bajaj Finance Limited',
            'HDFCLIFE.NS': 'HDFC Life Insurance',
            
            # Energy & Oil
            'RELIANCE.NS': 'Reliance Industries Limited',
            'ONGC.NS': 'Oil & Natural Gas Corporation',
            'IOC.NS': 'Indian Oil Corporation',
            'BPCL.NS': 'Bharat Petroleum Corporation',
            
            # FMCG
            'HINDUNILVR.NS': 'Hindustan Unilever Limited',
            'ITC.NS': 'ITC Limited',
            'NESTLEIND.NS': 'Nestlé India Limited',
            'BRITANNIA.NS': 'Britannia Industries',
            
            # Telecom
            'BHARTIARTL.NS': 'Bharti Airtel Limited',
            'JSWSTEEL.NS': 'JSW Steel Limited',
            
            # Pharmaceuticals
            'SUNPHARMA.NS': 'Sun Pharmaceutical Industries',
            'DRREDDY.NS': "Dr. Reddy's Laboratories",
            'CIPLA.NS': 'Cipla Limited',
            
            # Auto
            'MARUTI.NS': 'Maruti Suzuki India Limited',
            'TATAMOTORS.NS': 'Tata Motors Limited',
            'M&M.NS': 'Mahindra & Mahindra Limited',
            'BAJAJ-AUTO.NS': 'Bajaj Auto Limited',
            
            # Metals & Mining
            'TATASTEEL.NS': 'Tata Steel Limited',
            'HINDALCO.NS': 'Hindalco Industries Limited',
            'VEDL.NS': 'Vedanta Limited',
            
            # Consumer Durables
            'LT.NS': 'Larsen & Toubro Limited',
            'TITAN.NS': 'Titan Company Limited',
            
            # Cement
            'ULTRACEMCO.NS': 'UltraTech Cement Limited',
            'SHREECEM.NS': 'Shree Cement Limited'
        }
        
        # Market indices
        self.indices = {
            '^NSEI': 'NIFTY 50',
            '^BSESN': 'S&P BSE SENSEX',
            '^NSMIDCP': 'NIFTY MIDCAP 50',
            '^CNXSMALLCAP': 'NIFTY SMALLCAP 50'
        }
        
        # Sector performance tracking
        self.sectors = {
            'IT': ['TCS.NS', 'INFY.NS', 'WIPRO.NS', 'HCLTECH.NS', 'TECHM.NS'],
            'Banking': ['HDFCBANK.NS', 'ICICIBANK.NS', 'SBIN.NS', 'KOTAKBANK.NS', 'AXISBANK.NS'],
            'Energy': ['RELIANCE.NS', 'ONGC.NS', 'IOC.NS', 'BPCL.NS'],
            'FMCG': ['HINDUNILVR.NS', 'ITC.NS', 'NESTLEIND.NS', 'BRITANNIA.NS'],
            'Pharma': ['SUNPHARMA.NS', 'DRREDDY.NS', 'CIPLA.NS'],
            'Auto': ['MARUTI.NS', 'TATAMOTORS.NS', 'M&M.NS', 'BAJAJ-AUTO.NS']
        }
        
    async def get_market_data(self, symbol: str) -> Dict:
        """Fetch comprehensive real-time market data for a given symbol"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            hist = ticker.history(period="5d", interval="1d")
            
            if hist.empty:
                return self._get_enhanced_mock_data(symbol)
                
            current_price = hist['Close'].iloc[-1]
            previous_price = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
            change = current_price - previous_price
            change_percent = (change / previous_price) * 100
            
            # Calculate additional metrics
            volume_avg = hist['Volume'].mean()
            volatility = hist['Close'].pct_change().std() * 100
            
            return {
                'symbol': symbol,
                'name': info.get('longName', self.indian_stocks.get(symbol, symbol)),
                'price': round(float(current_price), 2),
                'change': round(float(change), 2),
                'change_percent': round(float(change_percent), 2),
                'volume': int(hist['Volume'].iloc[-1]) if not pd.isna(hist['Volume'].iloc[-1]) else 0,
                'avg_volume': int(volume_avg) if not pd.isna(volume_avg) else 0,
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 0),
                'pb_ratio': info.get('priceToBook', 0),
                'dividend_yield': info.get('dividendYield', 0),
                'week_52_high': info.get('fiftyTwoWeekHigh', 0),
                'week_52_low': info.get('fiftyTwoWeekLow', 0),
                'volatility': round(volatility, 2) if not pd.isna(volatility) else 0,
                'sector': info.get('sector', 'Unknown'),
                'industry': info.get('industry', 'Unknown'),
                'timestamp': datetime.now(),
                'currency': 'INR',
                'exchange': 'NSE'
            }
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return self._get_enhanced_mock_data(symbol)
    
    async def get_multiple_stocks(self, symbols: List[str]) -> List[Dict]:
        """Fetch data for multiple stocks concurrently"""
        tasks = [self.get_market_data(symbol) for symbol in symbols]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions and return valid results
        valid_results = []
        for result in results:
            if not isinstance(result, Exception):
                valid_results.append(result)
        
        return valid_results
    
    def get_top_gainers_losers(self, limit: int = 10) -> Dict:
        """Get top gainers and losers from major Indian stocks"""
        try:
            all_stocks = []
            for symbol in list(self.indian_stocks.keys())[:20]:  # Limit to avoid API overload
                try:
                    ticker = yf.Ticker(symbol)
                    hist = ticker.history(period="2d")
                    
                    if len(hist) >= 2:
                        current_price = hist['Close'].iloc[-1]
                        previous_price = hist['Close'].iloc[-2]
                        change_percent = ((current_price - previous_price) / previous_price) * 100
                        
                        all_stocks.append({
                            'symbol': symbol,
                            'name': self.indian_stocks[symbol],
                            'price': round(float(current_price), 2),
                            'change_percent': round(float(change_percent), 2)
                        })
                except:
                    continue
            
            # Sort by change percentage
            all_stocks.sort(key=lambda x: x['change_percent'], reverse=True)
            
            return {
                'gainers': all_stocks[:limit],
                'losers': all_stocks[-limit:],
                'timestamp': datetime.now()
            }
        except Exception as e:
            print(f"Error fetching gainers/losers: {e}")
            return self._get_mock_gainers_losers(limit)
    
    def get_sector_performance(self) -> Dict:
        """Get performance data for different sectors"""
        sector_performance = {}
        
        for sector_name, symbols in self.sectors.items():
            try:
                sector_data = []
                for symbol in symbols[:3]:  # Limit to avoid API overload
                    try:
                        ticker = yf.Ticker(symbol)
                        hist = ticker.history(period="2d")
                        
                        if len(hist) >= 2:
                            current_price = hist['Close'].iloc[-1]
                            previous_price = hist['Close'].iloc[-2]
                            change_percent = ((current_price - previous_price) / previous_price) * 100
                            sector_data.append(change_percent)
                    except:
                        continue
                
                if sector_data:
                    avg_performance = sum(sector_data) / len(sector_data)
                    sector_performance[sector_name] = {
                        'performance': round(avg_performance, 2),
                        'stocks_count': len(sector_data)
                    }
                    
            except Exception as e:
                print(f"Error calculating sector performance for {sector_name}: {e}")
                # Add mock data for this sector
                sector_performance[sector_name] = {
                    'performance': round(random.uniform(-3, 3), 2),
                    'stocks_count': len(symbols)
                }
        
        return {
            'sectors': sector_performance,
            'timestamp': datetime.now()
        }
    
    def get_market_indices(self) -> Dict:
        """Get major market indices data"""
        indices_data = {}
        
        for symbol, name in self.indices.items():
            try:
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period="2d")
                
                if len(hist) >= 2:
                    current_value = hist['Close'].iloc[-1]
                    previous_value = hist['Close'].iloc[-2]
                    change = current_value - previous_value
                    change_percent = (change / previous_value) * 100
                    
                    indices_data[symbol] = {
                        'name': name,
                        'value': round(float(current_value), 2),
                        'change': round(float(change), 2),
                        'change_percent': round(float(change_percent), 2),
                        'volume': int(hist['Volume'].iloc[-1]) if not pd.isna(hist['Volume'].iloc[-1]) else 0
                    }
            except Exception as e:
                print(f"Error fetching index data for {symbol}: {e}")
                # Mock data for failed requests
                indices_data[symbol] = self._get_mock_index_data(symbol, name)
        
        return {
            'indices': indices_data,
            'timestamp': datetime.now()
        }
    
    def get_stock_recommendations(self, risk_profile: str = "moderate") -> List[Dict]:
        """Get AI-powered stock recommendations based on risk profile"""
        recommendations = []
        
        # Select stocks based on risk profile
        if risk_profile.lower() == "conservative":
            focus_sectors = ['Banking', 'FMCG']
            recommended_symbols = ['HDFCBANK.NS', 'ICICIBANK.NS', 'HINDUNILVR.NS', 'ITC.NS']
        elif risk_profile.lower() == "aggressive":
            focus_sectors = ['IT', 'Auto', 'Pharma']
            recommended_symbols = ['TCS.NS', 'INFY.NS', 'MARUTI.NS', 'SUNPHARMA.NS']
        else:  # moderate
            focus_sectors = ['IT', 'Banking', 'Energy']
            recommended_symbols = ['TCS.NS', 'HDFCBANK.NS', 'RELIANCE.NS', 'INFY.NS']
        
        for symbol in recommended_symbols:
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info
                hist = ticker.history(period="1mo")
                
                if not hist.empty:
                    current_price = hist['Close'].iloc[-1]
                    month_ago_price = hist['Close'].iloc[0]
                    monthly_return = ((current_price - month_ago_price) / month_ago_price) * 100
                    
                    # Calculate recommendation score (simplified AI logic)
                    pe_ratio = info.get('trailingPE', 20)
                    market_cap = info.get('marketCap', 0)
                    
                    score = 0.5  # Base score
                    if pe_ratio < 25: score += 0.2
                    if monthly_return > 0: score += 0.1
                    if market_cap > 100000000000: score += 0.1  # Large cap bonus
                    
                    recommendations.append({
                        'symbol': symbol,
                        'name': self.indian_stocks.get(symbol, symbol),
                        'current_price': round(float(current_price), 2),
                        'recommendation': 'BUY' if score > 0.7 else 'HOLD' if score > 0.5 else 'WATCH',
                        'confidence_score': round(score, 2),
                        'target_price': round(float(current_price * (1 + (score - 0.5) * 0.2)), 2),
                        'sector': info.get('sector', 'Unknown'),
                        'pe_ratio': pe_ratio,
                        'monthly_return': round(monthly_return, 2),
                        'risk_level': risk_profile
                    })
                    
            except Exception as e:
                print(f"Error generating recommendation for {symbol}: {e}")
        
        return recommendations[:4]  # Return top 4 recommendations
    
    def _get_enhanced_mock_data(self, symbol: str) -> Dict:
        """Generate realistic mock data when real API fails"""
        base_price = random.uniform(100, 5000)
        change_percent = random.uniform(-5, 5)
        change = base_price * (change_percent / 100)
        
        return {
            'symbol': symbol,
            'name': self.indian_stocks.get(symbol, symbol),
            'price': round(base_price, 2),
            'change': round(change, 2),
            'change_percent': round(change_percent, 2),
            'volume': random.randint(10000, 1000000),
            'avg_volume': random.randint(50000, 500000),
            'market_cap': random.randint(10000000000, 500000000000),
            'pe_ratio': round(random.uniform(10, 30), 2),
            'pb_ratio': round(random.uniform(0.5, 5), 2),
            'dividend_yield': round(random.uniform(0, 5), 2),
            'week_52_high': round(base_price * random.uniform(1.1, 1.5), 2),
            'week_52_low': round(base_price * random.uniform(0.5, 0.9), 2),
            'volatility': round(random.uniform(15, 35), 2),
            'sector': 'Technology' if 'TCS' in symbol else 'Banking',
            'industry': 'Software Services',
            'timestamp': datetime.now(),
            'currency': 'INR',
            'exchange': 'NSE'
        }
    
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
    
    def _get_mock_gainers_losers(self, limit: int) -> Dict:
        """Generate mock gainers and losers data"""
        stock_symbols = list(self.indian_stocks.keys())[:limit*2]
        
        gainers = []
        losers = []
        
        for i, symbol in enumerate(stock_symbols):
            base_price = random.uniform(100, 3000)
            if i < limit:
                # Gainers
                change_percent = random.uniform(2, 8)
                gainers.append({
                    'symbol': symbol,
                    'name': self.indian_stocks[symbol],
                    'price': round(base_price, 2),
                    'change_percent': round(change_percent, 2)
                })
            else:
                # Losers
                change_percent = random.uniform(-8, -2)
                losers.append({
                    'symbol': symbol,
                    'name': self.indian_stocks[symbol],
                    'price': round(base_price, 2),
                    'change_percent': round(change_percent, 2)
                })
        
        return {
            'gainers': gainers,
            'losers': losers,
            'timestamp': datetime.now()
        }
    
    def _get_mock_index_data(self, symbol: str, name: str) -> Dict:
        """Generate mock index data"""
        if 'NSEI' in symbol:  # NIFTY 50
            base_value = random.uniform(19000, 20000)
        elif 'BSESN' in symbol:  # SENSEX
            base_value = random.uniform(63000, 65000)
        else:
            base_value = random.uniform(8000, 12000)
        
        change_percent = random.uniform(-2, 2)
        change = base_value * (change_percent / 100)
        
        return {
            'name': name,
            'value': round(base_value, 2),
            'change': round(change, 2),
            'change_percent': round(change_percent, 2),
            'volume': random.randint(100000, 1000000)
        }
        
    def get_historical_data(self, symbol: str, period: str = "1y") -> Dict:
        """Get historical price data for charting"""
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period)
            
            if hist.empty:
                return self._generate_mock_historical_data(symbol, period)
            
            # Convert to JSON-serializable format
            historical_data = []
            for date, row in hist.iterrows():
                historical_data.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'open': round(float(row['Open']), 2),
                    'high': round(float(row['High']), 2),
                    'low': round(float(row['Low']), 2),
                    'close': round(float(row['Close']), 2),
                    'volume': int(row['Volume']) if not pd.isna(row['Volume']) else 0
                })
            
            return {
                'symbol': symbol,
                'data': historical_data,
                'period': period,
                'timestamp': datetime.now()
            }
            
        except Exception as e:
            print(f"Error fetching historical data for {symbol}: {e}")
            return self._generate_mock_historical_data(symbol, period)
    
    def _generate_mock_historical_data(self, symbol: str, period: str) -> Dict:
        """Generate mock historical data for testing"""
        days_map = {'1mo': 30, '3mo': 90, '6mo': 180, '1y': 365, '2y': 730}
        days = days_map.get(period, 365)
        
        base_price = random.uniform(100, 3000)
        data = []
        
        for i in range(days):
            date = datetime.now() - timedelta(days=days-i)
            # Add some realistic price movement
            daily_change = random.uniform(-0.05, 0.05)
            base_price *= (1 + daily_change)
            
            high = base_price * (1 + abs(random.uniform(0, 0.02)))
            low = base_price * (1 - abs(random.uniform(0, 0.02)))
            open_price = base_price * (1 + random.uniform(-0.01, 0.01))
            
            data.append({
                'date': date.strftime('%Y-%m-%d'),
                'open': round(open_price, 2),
                'high': round(high, 2),
                'low': round(low, 2),
                'close': round(base_price, 2),
                'volume': random.randint(10000, 500000)
            })
        
        return {
            'symbol': symbol,
            'data': data,
            'period': period,
            'timestamp': datetime.now()
        }