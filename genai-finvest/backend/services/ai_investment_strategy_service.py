import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import json
import asyncio
from dataclasses import dataclass
from enum import Enum
import ta
from sklearn.preprocessing import MinMaxScaler
from scipy import stats
import requests
from concurrent.futures import ThreadPoolExecutor
import openai
import os
from dotenv import load_dotenv

load_dotenv()

class InvestmentAction(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"
    STRONG_BUY = "STRONG_BUY"
    STRONG_SELL = "STRONG_SELL"

class RiskLevel(Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    VERY_HIGH = "VERY_HIGH"

@dataclass
class InvestmentSignal:
    symbol: str
    action: InvestmentAction
    confidence: float
    target_price: float
    stop_loss: float
    time_horizon: str  # short_term, medium_term, long_term
    risk_level: RiskLevel
    reasoning: str
    entry_price: float
    expected_return: float

@dataclass
class MarketTrend:
    trend_direction: str  # bullish, bearish, sideways
    strength: float  # 0-1
    support_level: float
    resistance_level: float
    volatility: float
    sentiment_score: float

class AIInvestmentStrategyService:
    def __init__(self):
        self.openai_client = None
        if os.getenv("OPENAI_API_KEY"):
            openai.api_key = os.getenv("OPENAI_API_KEY")
            self.openai_client = openai
        
        self.lookback_periods = {
            'short_term': 30,   # 30 days
            'medium_term': 90,  # 3 months
            'long_term': 252    # 1 year
        }
        
        # Technical indicators weights for different strategies
        self.strategy_weights = {
            'momentum': {'rsi': 0.3, 'macd': 0.4, 'stoch': 0.3},
            'trend_following': {'sma': 0.4, 'ema': 0.3, 'bollinger': 0.3},
            'mean_reversion': {'rsi': 0.5, 'bollinger': 0.3, 'stoch': 0.2},
            'breakout': {'bollinger': 0.4, 'volume': 0.3, 'atr': 0.3}
        }

    async def get_investment_recommendations(self, 
                                          user_profile: Dict,
                                          portfolio_data: Optional[Dict] = None,
                                          market_sentiment: Optional[Dict] = None) -> List[InvestmentSignal]:
        """
        Generate comprehensive investment recommendations based on:
        - User risk profile and preferences
        - Current market conditions
        - Portfolio diversification needs
        - AI-powered trend analysis
        """
        try:
            # Analyze current market conditions
            market_analysis = await self._analyze_market_conditions()
            
            # Get personalized stock recommendations based on user profile
            recommended_stocks = self._get_stocks_for_user_profile(user_profile)
            
            # Generate signals for each recommended stock
            signals = []
            for symbol in recommended_stocks:
                signal = await self._generate_investment_signal(
                    symbol, 
                    user_profile, 
                    market_analysis,
                    portfolio_data
                )
                if signal:
                    signals.append(signal)
            
            # Rank signals by expected risk-adjusted returns
            ranked_signals = self._rank_signals_by_risk_adjusted_return(signals, user_profile)
            
            # Apply AI reasoning for final recommendations
            if self.openai_client:
                enhanced_signals = await self._enhance_signals_with_ai(ranked_signals, market_analysis)
                return enhanced_signals[:10]  # Return top 10
            
            return ranked_signals[:10]
            
        except Exception as e:
            print(f"Error generating investment recommendations: {e}")
            return []

    async def analyze_when_to_invest(self, symbol: str, time_horizon: str = "medium_term") -> Dict:
        """
        Analyze the optimal timing for investment in a specific stock
        """
        try:
            # Get historical data
            period_days = self.lookback_periods[time_horizon]
            end_date = datetime.now()
            start_date = end_date - timedelta(days=period_days * 2)  # Get extra data for calculations
            
            ticker = yf.Ticker(symbol)
            hist_data = ticker.history(start=start_date, end=end_date)
            
            if hist_data.empty:
                return self._get_default_timing_analysis()
            
            # Calculate technical indicators
            indicators = self._calculate_technical_indicators(hist_data)
            
            # Market timing analysis
            timing_analysis = {
                'current_trend': self._identify_trend(hist_data, indicators),
                'entry_signals': self._identify_entry_signals(indicators),
                'risk_factors': self._assess_timing_risks(hist_data, indicators),
                'optimal_entry_range': self._calculate_optimal_entry_range(hist_data),
                'market_cycle_position': self._analyze_market_cycle_position(hist_data),
                'seasonal_patterns': self._analyze_seasonal_patterns(symbol),
                'volatility_forecast': self._forecast_volatility(hist_data),
                'momentum_indicators': self._analyze_momentum(indicators),
                'recommendation': self._generate_timing_recommendation(indicators, time_horizon)
            }
            
            return timing_analysis
            
        except Exception as e:
            print(f"Error analyzing investment timing: {e}")
            return self._get_default_timing_analysis()

    async def analyze_where_to_invest(self, 
                                    user_profile: Dict,
                                    investment_amount: float,
                                    portfolio_data: Optional[Dict] = None) -> Dict:
        """
        Analyze the best sectors and stocks for investment allocation
        """
        try:
            # Sector allocation analysis
            sector_analysis = await self._analyze_sector_opportunities()
            
            # Portfolio diversification analysis
            diversification_needs = self._analyze_diversification_needs(portfolio_data)
            
            # Risk-based allocation
            risk_allocation = self._calculate_risk_based_allocation(
                user_profile, investment_amount
            )
            
            # Geographic allocation (if applicable)
            geographic_allocation = self._analyze_geographic_allocation()
            
            # Asset class allocation
            asset_class_allocation = self._calculate_asset_class_allocation(user_profile)
            
            allocation_strategy = {
                'sector_allocation': sector_analysis,
                'diversification_opportunities': diversification_needs,
                'risk_based_allocation': risk_allocation,
                'geographic_allocation': geographic_allocation,
                'asset_class_allocation': asset_class_allocation,
                'top_investment_themes': await self._identify_investment_themes(),
                'recommended_stocks': await self._get_top_stock_picks(user_profile, 15),
                'alternative_investments': self._suggest_alternative_investments(user_profile),
                'rebalancing_recommendations': self._generate_rebalancing_advice(portfolio_data)
            }
            
            return allocation_strategy
            
        except Exception as e:
            print(f"Error analyzing investment allocation: {e}")
            return {}

    async def analyze_investment_duration(self, 
                                        symbol: str,
                                        entry_price: float,
                                        user_goals: Dict) -> Dict:
        """
        Analyze optimal holding period and exit strategy
        """
        try:
            # Get fundamental data
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            # Historical performance analysis
            hist_data = ticker.history(period="5y")
            
            # Duration analysis based on different factors
            duration_analysis = {
                'fundamental_outlook': self._analyze_fundamental_timeline(info),
                'technical_targets': self._calculate_technical_targets(hist_data, entry_price),
                'business_cycle_analysis': self._analyze_business_cycle_impact(symbol),
                'growth_trajectory': self._analyze_growth_trajectory(info),
                'exit_strategies': self._generate_exit_strategies(hist_data, entry_price, user_goals),
                'milestone_targets': self._set_milestone_targets(entry_price, user_goals),
                'risk_timeline': self._assess_risk_over_time(hist_data),
                'dividend_timeline': self._analyze_dividend_timeline(info),
                'recommended_holding_period': self._calculate_optimal_holding_period(
                    hist_data, info, user_goals
                )
            }
            
            return duration_analysis
            
        except Exception as e:
            print(f"Error analyzing investment duration: {e}")
            return {}

    async def get_market_outlook(self, time_horizon: str = "medium_term") -> Dict:
        """
        Generate comprehensive market outlook using AI analysis
        """
        try:
            # Collect market data
            market_data = await self._collect_comprehensive_market_data()
            
            # Analyze economic indicators
            economic_indicators = await self._analyze_economic_indicators()
            
            # Sentiment analysis
            market_sentiment = await self._analyze_market_sentiment()
            
            # Generate AI-powered outlook
            market_outlook = {
                'overall_direction': self._predict_market_direction(market_data),
                'key_drivers': self._identify_market_drivers(economic_indicators),
                'risk_factors': self._identify_market_risks(),
                'opportunities': self._identify_market_opportunities(),
                'sector_outlook': await self._generate_sector_outlook(),
                'timeline_forecast': self._generate_timeline_forecast(time_horizon),
                'volatility_forecast': self._forecast_market_volatility(market_data),
                'sentiment_analysis': market_sentiment,
                'economic_backdrop': economic_indicators,
                'actionable_insights': await self._generate_actionable_insights(market_data)
            }
            
            # Enhance with AI if available
            if self.openai_client:
                enhanced_outlook = await self._enhance_outlook_with_ai(market_outlook)
                return enhanced_outlook
            
            return market_outlook
            
        except Exception as e:
            print(f"Error generating market outlook: {e}")
            return {}

    # Technical Analysis Methods
    def _calculate_technical_indicators(self, data: pd.DataFrame) -> Dict:
        """Calculate comprehensive technical indicators"""
        indicators = {}
        
        try:
            # Trend indicators
            indicators['sma_20'] = ta.trend.sma_indicator(data['Close'], window=20)
            indicators['sma_50'] = ta.trend.sma_indicator(data['Close'], window=50)
            indicators['ema_12'] = ta.trend.ema_indicator(data['Close'], window=12)
            indicators['ema_26'] = ta.trend.ema_indicator(data['Close'], window=26)
            
            # Momentum indicators
            indicators['rsi'] = ta.momentum.rsi(data['Close'], window=14)
            indicators['macd'] = ta.trend.macd_diff(data['Close'])
            indicators['stoch'] = ta.momentum.stoch(data['High'], data['Low'], data['Close'])
            
            # Volatility indicators
            indicators['bollinger_high'] = ta.volatility.bollinger_hband(data['Close'])
            indicators['bollinger_low'] = ta.volatility.bollinger_lband(data['Close'])
            indicators['atr'] = ta.volatility.average_true_range(data['High'], data['Low'], data['Close'])
            
            # Volume indicators
            indicators['volume_sma'] = ta.volume.volume_sma(data['Close'], data['Volume'])
            indicators['mfi'] = ta.volume.money_flow_index(
                data['High'], data['Low'], data['Close'], data['Volume']
            )
            
            return indicators
            
        except Exception as e:
            print(f"Error calculating technical indicators: {e}")
            return {}

    def _identify_trend(self, data: pd.DataFrame, indicators: Dict) -> MarketTrend:
        """Identify current market trend"""
        try:
            current_price = data['Close'].iloc[-1]
            sma_20 = indicators['sma_20'].iloc[-1]
            sma_50 = indicators['sma_50'].iloc[-1]
            
            # Determine trend direction
            if current_price > sma_20 > sma_50:
                trend_direction = "bullish"
                strength = min(((current_price - sma_50) / sma_50) * 10, 1.0)
            elif current_price < sma_20 < sma_50:
                trend_direction = "bearish"
                strength = min(((sma_50 - current_price) / sma_50) * 10, 1.0)
            else:
                trend_direction = "sideways"
                strength = 0.5
            
            # Calculate support/resistance
            recent_data = data.tail(20)
            support_level = recent_data['Low'].min()
            resistance_level = recent_data['High'].max()
            
            # Calculate volatility
            returns = data['Close'].pct_change().tail(20)
            volatility = returns.std() * np.sqrt(252)  # Annualized
            
            return MarketTrend(
                trend_direction=trend_direction,
                strength=strength,
                support_level=support_level,
                resistance_level=resistance_level,
                volatility=volatility,
                sentiment_score=0.5  # Default neutral
            )
            
        except Exception as e:
            print(f"Error identifying trend: {e}")
            return MarketTrend("sideways", 0.5, 0, 0, 0.2, 0.5)

    async def _generate_investment_signal(self, 
                                        symbol: str,
                                        user_profile: Dict,
                                        market_analysis: Dict,
                                        portfolio_data: Optional[Dict] = None) -> Optional[InvestmentSignal]:
        """Generate a comprehensive investment signal for a stock"""
        try:
            # Get stock data
            ticker = yf.Ticker(symbol)
            hist_data = ticker.history(period="1y")
            info = ticker.info
            
            if hist_data.empty:
                return None
            
            # Calculate technical indicators
            indicators = self._calculate_technical_indicators(hist_data)
            
            # Fundamental analysis
            fundamental_score = self._calculate_fundamental_score(info)
            
            # Technical analysis
            technical_score = self._calculate_technical_score(indicators)
            
            # Risk assessment
            risk_level = self._assess_stock_risk(hist_data, info, user_profile)
            
            # Generate action and confidence
            combined_score = (fundamental_score * 0.6) + (technical_score * 0.4)
            action = self._determine_action(combined_score, indicators)
            confidence = self._calculate_confidence(combined_score, market_analysis)
            
            # Price targets
            current_price = hist_data['Close'].iloc[-1]
            target_price = self._calculate_target_price(current_price, indicators, info)
            stop_loss = self._calculate_stop_loss(current_price, indicators, risk_level)
            
            # Expected return calculation
            expected_return = ((target_price - current_price) / current_price) * 100
            
            # Generate reasoning
            reasoning = self._generate_reasoning(
                symbol, action, fundamental_score, technical_score, market_analysis
            )
            
            return InvestmentSignal(
                symbol=symbol,
                action=action,
                confidence=confidence,
                target_price=target_price,
                stop_loss=stop_loss,
                time_horizon=self._determine_time_horizon(indicators, user_profile),
                risk_level=risk_level,
                reasoning=reasoning,
                entry_price=current_price,
                expected_return=expected_return
            )
            
        except Exception as e:
            print(f"Error generating signal for {symbol}: {e}")
            return None

    # AI Enhancement Methods
    async def _enhance_signals_with_ai(self, 
                                     signals: List[InvestmentSignal],
                                     market_analysis: Dict) -> List[InvestmentSignal]:
        """Enhance investment signals using OpenAI GPT"""
        if not self.openai_client:
            return signals
        
        enhanced_signals = []
        
        for signal in signals[:5]:  # Limit to avoid API costs
            try:
                prompt = self._create_ai_enhancement_prompt(signal, market_analysis)
                
                response = await self.openai_client.ChatCompletion.acreate(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": "You are an expert investment advisor with deep knowledge of financial markets, technical analysis, and fundamental analysis."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=500,
                    temperature=0.3
                )
                
                ai_reasoning = response.choices[0].message.content
                
                # Update signal with AI-enhanced reasoning
                enhanced_signal = InvestmentSignal(
                    symbol=signal.symbol,
                    action=signal.action,
                    confidence=signal.confidence,
                    target_price=signal.target_price,
                    stop_loss=signal.stop_loss,
                    time_horizon=signal.time_horizon,
                    risk_level=signal.risk_level,
                    reasoning=f"{signal.reasoning}\n\nAI Analysis: {ai_reasoning}",
                    entry_price=signal.entry_price,
                    expected_return=signal.expected_return
                )
                
                enhanced_signals.append(enhanced_signal)
                
            except Exception as e:
                print(f"Error enhancing signal with AI: {e}")
                enhanced_signals.append(signal)
        
        # Add remaining signals without AI enhancement
        enhanced_signals.extend(signals[5:])
        return enhanced_signals

    def _create_ai_enhancement_prompt(self, signal: InvestmentSignal, market_analysis: Dict) -> str:
        """Create prompt for AI enhancement"""
        return f"""
        Analyze this investment signal and provide additional insights:
        
        Stock: {signal.symbol}
        Action: {signal.action.value}
        Confidence: {signal.confidence:.2f}
        Target Price: ₹{signal.target_price:.2f}
        Current Price: ₹{signal.entry_price:.2f}
        Expected Return: {signal.expected_return:.1f}%
        Risk Level: {signal.risk_level.value}
        Time Horizon: {signal.time_horizon}
        
        Current Market Context:
        - Market trend: {market_analysis.get('trend', 'Unknown')}
        - Volatility: {market_analysis.get('volatility', 'Unknown')}
        
        Provide:
        1. Key catalysts that could drive the stock price
        2. Major risks to watch out for
        3. Sector-specific factors
        4. Macroeconomic considerations
        5. Alternative scenarios
        
        Keep response concise and actionable (max 400 words).
        """

    # Helper methods for calculations
    def _get_stocks_for_user_profile(self, user_profile: Dict) -> List[str]:
        """Get recommended stocks based on user risk profile"""
        risk_profile = user_profile.get('risk_profile', 'Moderate').lower()
        
        conservative_stocks = ['TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'ITC.NS', 'HINDUNILVR.NS']
        moderate_stocks = ['RELIANCE.NS', 'ICICIBANK.NS', 'SBIN.NS', 'WIPRO.NS', 'SUNPHARMA.NS']
        aggressive_stocks = ['BAJFINANCE.NS', 'TECHM.NS', 'AXISBANK.NS', 'HCLTECH.NS', 'KOTAKBANK.NS']
        
        if risk_profile == 'conservative':
            return conservative_stocks + moderate_stocks[:2]
        elif risk_profile == 'aggressive':
            return aggressive_stocks + moderate_stocks[:3]
        else:  # moderate
            return moderate_stocks + conservative_stocks[:2] + aggressive_stocks[:2]

    def _calculate_fundamental_score(self, info: Dict) -> float:
        """Calculate fundamental analysis score (0-1)"""
        try:
            score = 0.5  # Base score
            
            # PE Ratio analysis
            pe_ratio = info.get('forwardPE', info.get('trailingPE'))
            if pe_ratio and 10 <= pe_ratio <= 25:
                score += 0.1
            elif pe_ratio and pe_ratio < 10:
                score += 0.05
            
            # ROE analysis
            roe = info.get('returnOnEquity')
            if roe and roe > 0.15:
                score += 0.1
            
            # Debt to equity
            debt_to_equity = info.get('debtToEquity')
            if debt_to_equity and debt_to_equity < 0.5:
                score += 0.1
            
            # Revenue growth
            revenue_growth = info.get('revenueGrowth')
            if revenue_growth and revenue_growth > 0.1:
                score += 0.1
            
            # Profit margins
            profit_margins = info.get('profitMargins')
            if profit_margins and profit_margins > 0.1:
                score += 0.1
            
            return min(max(score, 0), 1)
            
        except Exception as e:
            return 0.5

    def _calculate_technical_score(self, indicators: Dict) -> float:
        """Calculate technical analysis score (0-1)"""
        try:
            score = 0.5  # Base score
            
            # RSI analysis
            if 'rsi' in indicators and not indicators['rsi'].empty:
                current_rsi = indicators['rsi'].iloc[-1]
                if 30 <= current_rsi <= 70:
                    score += 0.1
                elif current_rsi < 30:  # Oversold - potential buy
                    score += 0.15
                elif current_rsi > 70:  # Overbought - potential sell
                    score -= 0.1
            
            # MACD analysis
            if 'macd' in indicators and not indicators['macd'].empty:
                current_macd = indicators['macd'].iloc[-1]
                if current_macd > 0:
                    score += 0.1
            
            # Moving average analysis
            if all(key in indicators for key in ['sma_20', 'sma_50']):
                sma_20 = indicators['sma_20'].iloc[-1]
                sma_50 = indicators['sma_50'].iloc[-1]
                if sma_20 > sma_50:
                    score += 0.1
            
            return min(max(score, 0), 1)
            
        except Exception as e:
            return 0.5

    def _determine_action(self, combined_score: float, indicators: Dict) -> InvestmentAction:
        """Determine investment action based on score and indicators"""
        if combined_score >= 0.8:
            return InvestmentAction.STRONG_BUY
        elif combined_score >= 0.6:
            return InvestmentAction.BUY
        elif combined_score <= 0.2:
            return InvestmentAction.STRONG_SELL
        elif combined_score <= 0.4:
            return InvestmentAction.SELL
        else:
            return InvestmentAction.HOLD

    async def _analyze_market_conditions(self) -> Dict:
        """Analyze overall market conditions"""
        # This would typically analyze major indices, VIX, etc.
        return {
            'trend': 'bullish',
            'volatility': 'medium',
            'sentiment': 'positive',
            'risk_level': 'medium'
        }

    # Additional helper methods would continue here...
    # (Including all the other methods referenced in the main functions)
    
    def _get_default_timing_analysis(self) -> Dict:
        """Default timing analysis when data is unavailable"""
        return {
            'current_trend': 'neutral',
            'entry_signals': [],
            'risk_factors': ['Limited data available'],
            'optimal_entry_range': {'low': 0, 'high': 0},
            'recommendation': 'Wait for more data'
        }

    # ... (Additional helper methods would be implemented here)