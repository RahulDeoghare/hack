from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# User Models
class UserBase(BaseModel):
    email: EmailStr
    username: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    is_active: bool = True

class UserCreate(UserBase):
    password: str
    date_of_birth: Optional[datetime] = None
    annual_income: Optional[float] = None
    risk_profile: Optional[str] = "moderate"  # conservative, moderate, aggressive
    investment_experience: Optional[str] = "beginner"  # beginner, intermediate, expert

class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    annual_income: Optional[float] = None
    risk_profile: Optional[str] = None
    investment_experience: Optional[str] = None

class User(UserBase):
    id: int
    date_of_birth: Optional[datetime] = None
    risk_profile: Optional[str] = None
    annual_income: Optional[float] = None
    investment_experience: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    email: EmailStr
    password: str

# Token Models
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

# Portfolio Models
class PortfolioBase(BaseModel):
    name: str
    description: Optional[str] = None

class PortfolioCreate(PortfolioBase):
    pass

class Portfolio(PortfolioBase):
    id: int
    user_id: int
    total_invested: float = 0.0
    current_value: float = 0.0
    total_return: float = 0.0
    return_percentage: float = 0.0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Transaction Models
class TransactionBase(BaseModel):
    stock_symbol: str
    transaction_type: str  # BUY, SELL
    quantity: float
    price: float
    total_amount: float
    fees: Optional[float] = 0.0
    notes: Optional[str] = None

class TransactionCreate(TransactionBase):
    portfolio_id: int

class Transaction(TransactionBase):
    id: int
    user_id: int
    portfolio_id: int
    transaction_date: datetime

    class Config:
        from_attributes = True

# Watchlist Models
class WatchlistBase(BaseModel):
    name: str
    stocks: List[str]  # List of stock symbols

class WatchlistCreate(WatchlistBase):
    pass

class Watchlist(WatchlistBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Stock Analysis Models
class StockAnalysis(BaseModel):
    symbol: str
    name: str
    current_price: float
    price_change: float
    price_change_percent: float
    market_cap: Optional[float] = None
    pe_ratio: Optional[float] = None
    dividend_yield: Optional[float] = None
    recommendation: Optional[str] = None
    target_price: Optional[float] = None
    analyst_score: Optional[float] = None

# Investment Recommendation Models
class InvestmentRecommendation(BaseModel):
    symbol: str
    name: str
    recommendation_type: str  # BUY, SELL, HOLD
    confidence_score: float
    target_price: Optional[float] = None
    current_price: float
    potential_return: Optional[float] = None
    risk_level: str
    reasoning: str
    time_horizon: Optional[str] = None  # short, medium, long

# Market Data Models
class MarketIndex(BaseModel):
    symbol: str
    name: str
    value: float
    change: float
    change_percent: float
    volume: Optional[int] = None
    timestamp: datetime

class StockQuote(BaseModel):
    symbol: str
    name: str
    price: float
    change: float
    change_percent: float
    volume: int
    market_cap: Optional[float] = None
    pe_ratio: Optional[float] = None
    dividend_yield: Optional[float] = None
    week_52_high: Optional[float] = None
    week_52_low: Optional[float] = None
    timestamp: datetime

# Portfolio Analysis Models
class PortfolioHolding(BaseModel):
    symbol: str
    name: str
    quantity: float
    average_price: float
    current_price: float
    total_value: float
    unrealized_pnl: float
    unrealized_pnl_percent: float
    sector: Optional[str] = None

class PortfolioAnalysis(BaseModel):
    portfolio_id: int
    total_invested: float
    current_value: float
    total_return: float
    return_percent: float
    holdings: List[PortfolioHolding]
    sector_allocation: dict
    risk_metrics: dict
    performance_metrics: dict

# News Models
class NewsArticle(BaseModel):
    title: str
    description: Optional[str] = None
    url: str
    source: str
    published_at: datetime
    sentiment_score: Optional[float] = None
    category: Optional[str] = None
    relevance_score: Optional[float] = None

# Sentiment Analysis Models
class SentimentAnalysis(BaseModel):
    overall_sentiment: str  # Positive, Negative, Neutral
    sentiment_score: float  # -1 to 1
    confidence: float  # 0 to 1
    positive_indicators: List[str]
    negative_indicators: List[str]
    analysis_date: datetime

# SIP Planning Models
class SIPPlan(BaseModel):
    monthly_amount: float
    investment_duration_months: int
    expected_annual_return: float
    target_amount: Optional[float] = None
    risk_profile: str
    recommended_funds: List[str]

class SIPProjection(BaseModel):
    monthly_investment: float
    total_invested: float
    projected_value: float
    total_returns: float
    return_percent: float
    investment_duration: int
    milestones: List[dict]  # Monthly projections

# Risk Assessment Models
class RiskProfile(BaseModel):
    risk_tolerance: str  # conservative, moderate, aggressive
    investment_horizon: str  # short, medium, long
    age: int
    annual_income: float
    investment_experience: str
    risk_score: float  # 1-10 scale

class RiskMetrics(BaseModel):
    portfolio_beta: float
    sharpe_ratio: float
    max_drawdown: float
    volatility: float
    var_95: float  # Value at Risk 95%
    risk_grade: str  # A, B, C, D, E

# API Response Models
class APIResponse(BaseModel):
    status: str
    message: Optional[str] = None
    data: Optional[dict] = None
    timestamp: datetime
    
class ErrorResponse(BaseModel):
    status: str = "error"
    error_code: Optional[str] = None
    message: str
    details: Optional[dict] = None
    timestamp: datetime