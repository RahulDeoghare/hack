from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime

class MarketData(BaseModel):
    symbol: str
    price: float
    change: float
    change_percent: float
    volume: int
    timestamp: datetime

class PortfolioRequest(BaseModel):
    risk_tolerance: str  # "low", "medium", "high"
    investment_amount: float
    time_horizon: str  # "short", "medium", "long"
    preferred_sectors: List[str]

class PortfolioAllocation(BaseModel):
    asset: str
    allocation_percent: float
    expected_return: float
    risk_score: float

class PortfolioResponse(BaseModel):
    allocations: List[PortfolioAllocation]
    total_expected_return: float
    total_risk_score: float
    explanation: str

class SentimentAnalysis(BaseModel):
    overall_sentiment: float  # -1 to 1
    bullish_percent: float
    bearish_percent: float
    neutral_percent: float
    key_themes: List[str]

class InvestmentStrategy(BaseModel):
    title: str
    description: str
    rationale: str
    recommended_actions: List[str]
    risk_level: str
    expected_timeline: str