from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import uvicorn
from datetime import datetime
import asyncio

# Import our services
from services.market_service import MarketDataService
from services.sentiment_service import SentimentService
from services.portfolio_service import PortfolioOptimizer
from services.ai_explanation_service import AIExplanationService

try:
    from services.news_service import NewsService
    news_service_available = True
except ImportError:
    news_service_available = False

app = FastAPI(
    title="GenAI FinVest API",
    description="Professional Autonomous Investment Advisory Platform",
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

if news_service_available:
    news_service = NewsService()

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
            "Market Sentiment Analysis"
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
            "sentiment_analyzer": "operational",
            "news_service": "operational" if news_service_available else "unavailable"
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

@app.get("/api/stocks/{symbol}/historical")
async def get_historical_data(symbol: str, period: str = "1y"):
    """Get historical price data for a stock"""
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
    """Get AI-powered stock recommendations based on risk profile"""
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

@app.post("/api/stocks/analysis")
async def analyze_stock(request: StockAnalysisRequest):
    """Get comprehensive stock analysis"""
    try:
        market_data = await market_service.get_market_data(request.symbol)
        sentiment_data = sentiment_service.analyze_stock_sentiment(request.symbol)
        
        analysis = {
            "market_data": market_data,
            "sentiment": sentiment_data,
            "analysis_type": request.analysis_type,
            "timestamp": datetime.now()
        }
        
        # Add AI explanation if comprehensive analysis
        if request.analysis_type == "comprehensive":
            explanation = ai_explanation_service.explain_investment_decision(
                request.symbol, market_data, {"sentiment": sentiment_data}
            )
            analysis["ai_explanation"] = explanation
        
        return {
            "data": analysis,
            "status": "success"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing stock: {str(e)}")

@app.post("/api/portfolio/analysis")
async def analyze_portfolio(request: PortfolioAnalysisRequest):
    """Analyze user portfolio performance and risk"""
    try:
        # Get current market data for all holdings
        portfolio_data = []
        total_current_value = 0
        
        for holding in request.holdings:
            symbol = holding["symbol"]
            quantity = holding["quantity"]
            purchase_price = holding["purchase_price"]
            
            current_data = await market_service.get_market_data(symbol)
            current_price = current_data["price"]
            current_value = current_price * quantity
            invested_value = purchase_price * quantity
            
            portfolio_data.append({
                "symbol": symbol,
                "name": current_data["name"],
                "quantity": quantity,
                "purchase_price": purchase_price,
                "current_price": current_price,
                "invested_value": invested_value,
                "current_value": current_value,
                "return_amount": current_value - invested_value,
                "return_percent": ((current_value - invested_value) / invested_value) * 100,
                "sector": current_data.get("sector", "Unknown")
            })
            
            total_current_value += current_value
        
        # Calculate portfolio metrics
        total_return = total_current_value - request.total_investment
        return_percent = (total_return / request.total_investment) * 100
        
        # Risk analysis
        portfolio_optimizer_result = portfolio_optimizer.optimize_portfolio([
            {"symbol": holding["symbol"], "allocation": holding["quantity"]} 
            for holding in request.holdings
        ])
        
        return {
            "portfolio_summary": {
                "total_invested": request.total_investment,
                "current_value": round(total_current_value, 2),
                "total_return": round(total_return, 2),
                "return_percent": round(return_percent, 2),
                "holdings_count": len(request.holdings)
            },
            "holdings": portfolio_data,
            "risk_analysis": portfolio_optimizer_result,
            "status": "success",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing portfolio: {str(e)}")

# News & Information Endpoints (only if news service is available)
if news_service_available:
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

@app.get("/market-overview")
async def get_market_overview():
    """Get Indian market overview including major indices"""
    try:
        overview = market_service.get_market_overview()
        return {
            "indices": overview,
            "timestamp": datetime.now(),
            "status": "success"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching market overview: {str(e)}")

@app.get("/market-data/{symbol}")
async def get_market_data(symbol: str):
    """Get market data for a specific symbol"""
    try:
        data = await market_service.get_market_data(symbol)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching market data: {str(e)}")

@app.get("/top-stocks")
async def get_top_stocks():
    """Get top performing Indian stocks"""
    try:
        stocks = market_service.get_top_stocks()
        return {
            "stocks": stocks,
            "timestamp": datetime.now(),
            "status": "success"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching top stocks: {str(e)}")

@app.get("/sentiment/market")
async def analyze_market_sentiment():
    """Analyze overall market sentiment"""
    try:
        sentiment = sentiment_service.analyze_market_sentiment()
        insights = sentiment_service.generate_sentiment_insights()
        
        return {
            "sentiment": sentiment,
            "insights": insights,
            "timestamp": datetime.now(),
            "status": "success"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing market sentiment: {str(e)}")

@app.post("/sip/calculate")
async def calculate_sip(request: SIPRequest):
    """Calculate SIP returns and projections"""
    try:
        # Extract parameters
        monthly_income = request.monthly_income
        monthly_expenses = request.monthly_expenses
        risk_profile = request.risk_profile.lower()
        
        # Calculate available amount for investment
        available_amount = monthly_income - monthly_expenses
        suggested_sip = min(available_amount * 0.2, available_amount - 10000)  # 20% or keep 10k buffer
        
        sip_amount = request.sip_amount if request.sip_amount else max(suggested_sip, 1000)
        investment_duration = request.investment_duration
        
        # Expected returns based on risk profile
        expected_returns = {
            "conservative": 0.08,
            "moderate": 0.12,
            "aggressive": 0.15
        }
        
        annual_return = expected_returns.get(risk_profile, 0.12)
        monthly_return = annual_return / 12
        
        # SIP calculation
        total_months = investment_duration
        future_value = sip_amount * (((1 + monthly_return) ** total_months - 1) / monthly_return) * (1 + monthly_return)
        total_invested = sip_amount * total_months
        total_returns = future_value - total_invested
        
        return {
            "sip_calculation": {
                "monthly_sip": sip_amount,
                "investment_duration_months": total_months,
                "expected_annual_return": annual_return,
                "total_invested": round(total_invested, 2),
                "future_value": round(future_value, 2),
                "total_returns": round(total_returns, 2),
                "return_percentage": round((total_returns / total_invested) * 100, 2)
            },
            "recommendations": portfolio_optimizer.optimize_portfolio([]),
            "status": "success",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating SIP: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)