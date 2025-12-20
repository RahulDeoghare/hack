from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Dict, Optional
import uvicorn
from datetime import datetime

# Import our services
from services.market_service import MarketDataService
from services.sentiment_service import SentimentService
from services.portfolio_service import PortfolioOptimizer
from services.ai_explanation_service import AIExplanationService
from services.news_service import NewsService
from services.analytics_service import AdvancedAnalyticsService

# Import routes
from routes.auth import router as auth_router
from routes.portfolio import router as portfolio_router
from routes.ai_recommendations import router as ai_router
from models.schemas import (
    PortfolioRequest, PortfolioResponse, SentimentAnalysis, 
    InvestmentStrategy, MarketData
)

# Security
security = HTTPBearer()

app = FastAPI(
    title="GenAI FinVest - Professional Investment Platform",
    description="Advanced AI-Powered Investment Advisory and Portfolio Management System",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
market_service = MarketDataService()
sentiment_service = SentimentService()
portfolio_optimizer = PortfolioOptimizer()
ai_explanation_service = AIExplanationService()
news_service = NewsService()
analytics_service = AdvancedAnalyticsService()

# Include routers
app.include_router(auth_router)
app.include_router(portfolio_router)
app.include_router(ai_router)

# Enhanced Request Models
class UserProfileRequest(BaseModel):
    age: int
    annual_income: float
    risk_tolerance: str  # conservative, moderate, aggressive
    investment_horizon: str  # short, medium, long
    investment_goals: List[str]
    current_investments: Optional[float] = 0

class StockAnalysisRequest(BaseModel):
    symbol: str
    analysis_type: str = "comprehensive"  # basic, technical, fundamental, comprehensive

class PortfolioAnalysisRequest(BaseModel):
    holdings: List[Dict]  # [{"symbol": "TCS.NS", "quantity": 100, "purchase_price": 3500}]
    total_investment: float

class NewsRequest(BaseModel):
    category: str = "market"  # market, stocks, economy, company
    limit: int = 10

class SIPRequest(BaseModel):
    monthly_income: float
    monthly_expenses: float
    risk_profile: str
    sip_amount: Optional[float] = None
    investment_duration: Optional[int] = 12  # months

# Root endpoints
@app.get("/")
async def root():
    return {
        "message": "GenAI FinVest - Professional Investment Advisory Platform",
        "status": "active",
        "version": "2.0.0",
        "timestamp": datetime.now(),
        "features": [
            "Real-time Market Data",
            "AI-Powered Recommendations", 
            "Portfolio Analytics",
            "Risk Assessment",
            "SIP Planning",
            "Market Sentiment Analysis",
            "Multi-asset Coverage",
            "Advanced Charting"
        ]
    }

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "services": {
            "market_data": "operational",
            "ai_analysis": "operational", 
            "portfolio_optimizer": "operational",
            "sentiment_analyzer": "operational"
        }
    }

# Market Data Endpoints
@app.get("/api/market/indices")
async def get_market_indices():
    """Get major Indian market indices with real-time data"""
    try:
        indices_data = market_service.get_market_indices()
        return {
            "data": indices_data,
            "status": "success",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching indices: {str(e)}")

@app.get("/api/market/overview")
async def get_market_overview():
    """Get comprehensive market overview"""
    try:
        overview = market_service.get_market_overview()
        return {
            "data": overview,
            "status": "success",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching market overview: {str(e)}")

@app.get("/api/market/gainers-losers")
async def get_gainers_losers(limit: int = 10):
    """Get top gainers and losers in the market"""
    try:
        data = market_service.get_top_gainers_losers(limit)
        return {
            "data": data,
            "status": "success",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching gainers/losers: {str(e)}")

@app.get("/api/market/sectors")
async def get_sector_performance():
    """Get sector-wise performance analysis"""
    try:
        sector_data = market_service.get_sector_performance()
        return {
            "data": sector_data,
            "status": "success",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching sector performance: {str(e)}")

@app.get("/api/stocks/{symbol}")
async def get_stock_data(symbol: str):
    """Get detailed stock data"""
    try:
        data = await market_service.get_market_data(symbol)
        return {
            "data": data,
            "status": "success",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching stock data: {str(e)}")

@app.get("/api/stocks/{symbol}/historical")
async def get_historical_data(symbol: str, period: str = "1y"):
    """Get historical price data for charting"""
    valid_periods = ["1mo", "3mo", "6mo", "1y", "2y"]
    if period not in valid_periods:
        raise HTTPException(status_code=400, detail=f"Invalid period. Valid options: {valid_periods}")
    
    try:
        data = market_service.get_historical_data(symbol, period)
        return {
            "data": data,
            "status": "success",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching historical data: {str(e)}")

@app.get("/api/recommendations")
async def get_stock_recommendations(risk_profile: str = "moderate"):
    """Get AI-powered stock recommendations"""
    valid_profiles = ["conservative", "moderate", "aggressive"]
    if risk_profile.lower() not in valid_profiles:
        raise HTTPException(status_code=400, detail=f"Invalid risk profile. Valid options: {valid_profiles}")
    
    try:
        recommendations = market_service.get_stock_recommendations(risk_profile)
        return {
            "recommendations": recommendations,
            "risk_profile": risk_profile,
            "status": "success",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {str(e)}")

# Portfolio & Analysis Endpoints
@app.post("/api/portfolio/optimize")
async def optimize_portfolio(request: PortfolioRequest):
    """Optimize portfolio allocation"""
    try:
        result = portfolio_optimizer.optimize_portfolio(request.holdings)
        explanation = ai_explanation_service.explain_investment_decision(
            "PORTFOLIO", request.dict(), result
        )
        
        return {
            "optimization": result,
            "explanation": explanation,
            "status": "success",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error optimizing portfolio: {str(e)}")

@app.post("/api/sip/calculate")
async def calculate_sip(request: SIPRequest):
    """Calculate SIP recommendations"""
    try:
        # Calculate available amount for SIP
        available_amount = request.monthly_income - request.monthly_expenses
        
        # Determine SIP amount based on risk profile
        if request.sip_amount:
            sip_amount = request.sip_amount
        else:
            if request.risk_profile.lower() == "conservative":
                sip_amount = min(available_amount * 0.15, available_amount - 5000)
            elif request.risk_profile.lower() == "aggressive":
                sip_amount = min(available_amount * 0.35, available_amount - 3000)
            else:  # moderate
                sip_amount = min(available_amount * 0.25, available_amount - 4000)
        
        sip_amount = max(500, sip_amount)  # Minimum SIP amount
        
        # Get fund recommendations based on risk profile
        recommendations = market_service.get_stock_recommendations(request.risk_profile)
        
        # Calculate projections
        annual_investment = sip_amount * 12
        expected_return = 0.12 if request.risk_profile == "aggressive" else 0.10 if request.risk_profile == "moderate" else 0.08
        
        future_value = annual_investment * (((1 + expected_return) ** request.investment_duration - 1) / expected_return)
        
        return {
            "sip_calculation": {
                "recommended_amount": round(sip_amount, 2),
                "annual_investment": round(annual_investment, 2),
                "investment_duration": request.investment_duration,
                "expected_return_rate": expected_return,
                "projected_value": round(future_value, 2),
                "total_invested": round(annual_investment * request.investment_duration, 2),
                "estimated_gains": round(future_value - (annual_investment * request.investment_duration), 2)
            },
            "fund_recommendations": recommendations,
            "risk_profile": request.risk_profile,
            "status": "success",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating SIP: {str(e)}")

@app.get("/api/sentiment/market")
async def get_market_sentiment():
    """Get overall market sentiment analysis"""
    try:
        sentiment = sentiment_service.analyze_market_sentiment()
        insights = sentiment_service.generate_sentiment_insights()
        
        return {
            "sentiment": sentiment,
            "insights": insights,
            "status": "success",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing sentiment: {str(e)}")

@app.get("/api/stocks/top-performers")
async def get_top_performers():
    """Get top performing stocks"""
    try:
        stocks = market_service.get_top_stocks()
        return {
            "stocks": stocks,
            "status": "success",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching top performers: {str(e)}")

# News & Information Endpoints
@app.get("/api/news/market")
async def get_market_news(limit: int = 20, category: str = "all"):
    """Get latest market news and updates"""
    try:
        if category.lower() == "all":
            news = await news_service.get_market_news(limit)
        else:
            news = news_service.get_news_by_category(category, limit)
        
        return {
            "news": news,
            "category": category,
            "total_count": len(news),
            "status": "success",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching news: {str(e)}")

@app.get("/api/news/sentiment-summary") 
async def get_news_sentiment_summary():
    """Get market sentiment analysis from news"""
    try:
        sentiment_data = news_service.get_sentiment_summary()
        return {
            "sentiment_analysis": sentiment_data,
            "status": "success",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing news sentiment: {str(e)}")

@app.get("/api/market/overview-complete")
async def get_complete_market_overview():
    """Get comprehensive market overview with news and sentiment"""
    try:
        # Get market data
        indices = market_service.get_market_indices()
        sectors = market_service.get_sector_performance() 
        gainers_losers = market_service.get_top_gainers_losers(5)
        
        # Get news and sentiment
        news = await news_service.get_market_news(10)
        news_sentiment = news_service.get_sentiment_summary()
        market_sentiment = sentiment_service.analyze_market_sentiment()
        
        return {
            "market_data": {
                "indices": indices,
                "sectors": sectors,
                "movers": gainers_losers
            },
            "news": {
                "articles": news[:5],  # Top 5 news
                "sentiment": news_sentiment
            },
            "sentiment": market_sentiment,
            "status": "success", 
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching complete overview: {str(e)}")

@app.post("/api/analytics/portfolio-risk")
async def analyze_portfolio_risk(holdings: List[Dict]):
    """Analyze portfolio risk metrics using advanced analytics"""
    try:
        risk_metrics = analytics_service.calculate_portfolio_risk_metrics(holdings)
        
        return {
            "risk_analysis": risk_metrics,
            "status": "success",
            "timestamp": datetime.now(),
            "analysis_type": "comprehensive_risk_assessment"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing portfolio risk: {str(e)}")

@app.get("/api/analytics/market-efficiency")
async def get_market_efficiency_metrics():
    """Get market efficiency and performance metrics"""
    try:
        # Mock market efficiency data
        efficiency_metrics = {
            "market_volatility": 18.5,
            "risk_adjusted_return": 0.76,
            "market_beta": 1.0,
            "correlation_to_global_markets": 0.65,
            "liquidity_index": 85.2,
            "efficiency_score": 7.8,
            "market_sentiment_score": 6.5
        }
        
        return {
            "efficiency_metrics": efficiency_metrics,
            "status": "success",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching market efficiency: {str(e)}")

# Run the application
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)