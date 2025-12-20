from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, Table
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

# Association table for user portfolios and stocks
portfolio_stocks = Table('portfolio_stocks', Base.metadata,
    Column('portfolio_id', Integer, ForeignKey('portfolios.id')),
    Column('stock_id', Integer, ForeignKey('stocks.id')),
    Column('quantity', Float),
    Column('purchase_price', Float),
    Column('purchase_date', DateTime)
)

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    first_name = Column(String)
    last_name = Column(String)
    phone = Column(String)
    date_of_birth = Column(DateTime)
    risk_profile = Column(String)  # Conservative, Moderate, Aggressive
    annual_income = Column(Float)
    investment_experience = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    portfolios = relationship("Portfolio", back_populates="user")
    transactions = relationship("Transaction", back_populates="user")
    watchlists = relationship("Watchlist", back_populates="user")
    ai_recommendations = relationship("AIRecommendation", back_populates="user")
    investment_strategies = relationship("InvestmentStrategy", back_populates="user")

class Stock(Base):
    __tablename__ = "stocks"
    
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    exchange = Column(String)  # NSE, BSE, etc.
    sector = Column(String)
    industry = Column(String)
    market_cap = Column(Float)
    current_price = Column(Float)
    previous_close = Column(Float)
    day_change = Column(Float)
    day_change_percent = Column(Float)
    week_52_high = Column(Float)
    week_52_low = Column(Float)
    pe_ratio = Column(Float)
    dividend_yield = Column(Float)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    transactions = relationship("Transaction", back_populates="stock")
    price_history = relationship("PriceHistory", back_populates="stock")

class Portfolio(Base):
    __tablename__ = "portfolios"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String, nullable=False)
    description = Column(Text)
    total_invested = Column(Float, default=0.0)
    current_value = Column(Float, default=0.0)
    total_return = Column(Float, default=0.0)
    return_percentage = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="portfolios")
    transactions = relationship("Transaction", back_populates="portfolio")

class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"))
    stock_id = Column(Integer, ForeignKey("stocks.id"))
    transaction_type = Column(String)  # BUY, SELL
    quantity = Column(Float, nullable=False)
    price = Column(Float, nullable=False)
    total_amount = Column(Float, nullable=False)
    fees = Column(Float, default=0.0)
    transaction_date = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text)
    
    # Relationships
    user = relationship("User", back_populates="transactions")
    portfolio = relationship("Portfolio", back_populates="transactions")
    stock = relationship("Stock", back_populates="transactions")

class PriceHistory(Base):
    __tablename__ = "price_history"
    
    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"))
    date = Column(DateTime, nullable=False)
    open_price = Column(Float)
    high_price = Column(Float)
    low_price = Column(Float)
    close_price = Column(Float)
    volume = Column(Integer)
    
    # Relationships
    stock = relationship("Stock", back_populates="price_history")

class Watchlist(Base):
    __tablename__ = "watchlists"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String, nullable=False)
    stocks = Column(Text)  # JSON string of stock symbols
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="watchlists")

class MarketNews(Base):
    __tablename__ = "market_news"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    url = Column(String)
    source = Column(String)
    published_at = Column(DateTime)
    sentiment_score = Column(Float)  # -1 to 1
    category = Column(String)  # Market, Stock, Economy, etc.
    created_at = Column(DateTime, default=datetime.utcnow)

class AIRecommendation(Base):
    __tablename__ = "ai_recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_symbol = Column(String)
    recommendation_type = Column(String)  # BUY, SELL, HOLD, STRONG_BUY, STRONG_SELL
    confidence_score = Column(Float)  # 0 to 1
    reasoning = Column(Text)
    target_price = Column(Float)
    stop_loss = Column(Float)
    entry_price = Column(Float)
    expected_return = Column(Float)
    time_horizon = Column(String)  # short_term, medium_term, long_term
    risk_level = Column(String)  # LOW, MEDIUM, HIGH, VERY_HIGH
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    user = relationship("User", back_populates="ai_recommendations")

class InvestmentSignal(Base):
    __tablename__ = "investment_signals"
    
    id = Column(Integer, primary_key=True, index=True)
    stock_symbol = Column(String, nullable=False)
    signal_type = Column(String)  # technical, fundamental, sentiment, ai_generated
    action = Column(String)  # BUY, SELL, HOLD
    strength = Column(Float)  # 0-1 signal strength
    indicators_data = Column(Text)  # JSON string of technical indicators
    market_conditions = Column(Text)  # JSON string of market context
    generated_at = Column(DateTime, default=datetime.utcnow)
    valid_until = Column(DateTime)
    is_processed = Column(Boolean, default=False)

class MarketTrendAnalysis(Base):
    __tablename__ = "market_trend_analysis"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_date = Column(DateTime, default=datetime.utcnow)
    market_trend = Column(String)  # bullish, bearish, sideways
    trend_strength = Column(Float)  # 0-1
    volatility_level = Column(Float)
    support_level = Column(Float)
    resistance_level = Column(Float)
    sentiment_score = Column(Float)  # -1 to 1
    key_drivers = Column(Text)  # JSON array of key market drivers
    risk_factors = Column(Text)  # JSON array of risk factors
    opportunities = Column(Text)  # JSON array of opportunities
    ai_analysis = Column(Text)  # AI-generated market analysis
    created_at = Column(DateTime, default=datetime.utcnow)

class InvestmentStrategy(Base):
    __tablename__ = "investment_strategies"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    strategy_name = Column(String, nullable=False)
    strategy_type = Column(String)  # momentum, value, growth, dividend, ai_optimized
    target_allocation = Column(Text)  # JSON of sector/stock allocations
    risk_parameters = Column(Text)  # JSON of risk management rules
    performance_targets = Column(Text)  # JSON of expected returns, timeframes
    rebalancing_rules = Column(Text)  # JSON of rebalancing criteria
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_rebalanced = Column(DateTime)
    
    # Relationships
    user = relationship("User", back_populates="investment_strategies")

class AIInsight(Base):
    __tablename__ = "ai_insights"
    
    id = Column(Integer, primary_key=True, index=True)
    insight_type = Column(String)  # market_outlook, stock_analysis, portfolio_optimization
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)  # AI-generated insight content
    relevance_score = Column(Float)  # 0-1 how relevant to current market
    affected_symbols = Column(Text)  # JSON array of relevant stock symbols
    time_sensitivity = Column(String)  # immediate, short_term, long_term
    confidence_level = Column(Float)  # 0-1 AI confidence in the insight
    source_data = Column(Text)  # JSON of data sources used
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)
    view_count = Column(Integer, default=0)
    is_featured = Column(Boolean, default=False)