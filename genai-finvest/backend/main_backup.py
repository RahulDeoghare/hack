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
from models.schemas import (
    PortfolioRequest, PortfolioResponse, SentimentAnalysis, 
    InvestmentStrategy, MarketData
)

# Security
security = HTTPBearer()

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
        raise HTTPException(status_code=500, detail=f"Error analyzing portfolio: {str(e)}")TTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Dict, Optional
import uvicorn
from datetime import datetime

# Import our services
from services.market_service import MarketDataService
from services.sentiment_service import SentimentService
from services.portfolio_service import PortfolioOptimizer
from services.ai_explanation_service import AIExplanationService
from models.schemas import (
    PortfolioRequest, PortfolioResponse, SentimentAnalysis, 
    InvestmentStrategy, MarketData
)

# Security
security = HTTPBearer()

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
            "sentiment_analyzer": "operational"
        }
    }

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
        data = market_service.get_market_data(symbol)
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
        raise HTTPException(status_code=500, detail=f"Error analyzing sentiment: {str(e)}")

@app.get("/sentiment/sector/{sector}")
async def analyze_sector_sentiment(sector: str):
    """Analyze sentiment for a specific sector"""
    try:
        sentiment = sentiment_service.analyze_sector_sentiment(sector)
        return sentiment
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing sector sentiment: {str(e)}")

@app.get("/sentiment/news")
async def get_news_sentiment():
    """Get sentiment summary from news sources"""
    try:
        news_sentiment = sentiment_service.get_news_sentiment_summary()
        return {
            "news_sources": news_sentiment,
            "timestamp": datetime.now(),
            "status": "success"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching news sentiment: {str(e)}")

@app.post("/portfolio/optimize")
async def optimize_portfolio(request: PortfolioRequest):
    """Optimize portfolio allocation based on user preferences"""
    try:
        # Get market context
        market_sentiment = sentiment_service.analyze_market_sentiment()
        
        # Optimize portfolio
        portfolio = portfolio_optimizer.optimize_portfolio(
            risk_tolerance=request.risk_tolerance,
            investment_amount=request.investment_amount,
            time_horizon=request.time_horizon,
            preferred_sectors=request.preferred_sectors
        )
        
        # Generate AI explanation
        explanation = ai_explanation_service.generate_portfolio_explanation(
            portfolio_data=portfolio,
            user_preferences={
                "risk_tolerance": request.risk_tolerance,
                "time_horizon": request.time_horizon,
                "investment_amount": request.investment_amount
            }
        )
        
        portfolio['explanation'] = explanation
        return portfolio
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error optimizing portfolio: {str(e)}")

@app.post("/strategy/generate")
async def generate_investment_strategy():
    """Generate investment strategy based on current market conditions"""
    try:
        # Analyze market conditions
        market_sentiment = sentiment_service.analyze_market_sentiment()
        market_overview = market_service.get_market_overview()
        
        # Generate strategy based on sentiment
        if market_sentiment['overall_sentiment'] > 0.3:
            strategy = {
                "title": "Aggressive Growth Strategy",
                "description": "Capitalize on strong market momentum with equity-focused allocation",
                "rationale": "Current bullish sentiment and positive market indicators support equity overweighting",
                "recommended_actions": [
                    "Increase large-cap equity allocation to 45%",
                    "Add mid-cap exposure for higher returns (15%)",
                    "Maintain 25% in debt for stability",
                    "Consider 10% in gold ETF for diversification",
                    "Keep 5% cash for opportunities"
                ],
                "risk_level": "High",
                "expected_timeline": "6-12 months"
            }
        elif market_sentiment['overall_sentiment'] < -0.3:
            strategy = {
                "title": "Defensive Positioning Strategy",
                "description": "Protect capital during market uncertainty with defensive assets",
                "rationale": "Bearish sentiment and market volatility warrant defensive positioning",
                "recommended_actions": [
                    "Reduce equity exposure to 30%",
                    "Increase debt allocation to 50%",
                    "Add 15% gold allocation as hedge",
                    "Keep 5% international equity for diversification"
                ],
                "risk_level": "Low",
                "expected_timeline": "3-6 months"
            }
        else:
            strategy = {
                "title": "Balanced Growth Strategy",
                "description": "Maintain balanced allocation during neutral market conditions",
                "rationale": "Neutral sentiment supports balanced approach with regular rebalancing",
                "recommended_actions": [
                    "Maintain 60% equity allocation across cap sizes",
                    "Keep 30% in quality debt instruments",
                    "Allocate 10% to alternative assets (gold, REITs)"
                ],
                "risk_level": "Medium",
                "expected_timeline": "6-9 months"
            }
        
        # Generate AI explanation
        explanation = ai_explanation_service.generate_investment_strategy_explanation(
            strategy=strategy,
            market_context=market_sentiment
        )
        
        strategy['explanation'] = explanation
        strategy['market_context'] = market_sentiment
        
        return {
            "strategy": strategy,
            "timestamp": datetime.now(),
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating strategy: {str(e)}")

@app.post("/sip/recommend")
async def recommend_sip(request: SIPRequest):
    """Recommend SIP amount based on income and expenses"""
    try:
        sip_recommendation = portfolio_optimizer.calculate_sip_recommendation(
            monthly_income=request.monthly_income,
            expenses=request.monthly_expenses,
            risk_profile=request.risk_profile
        )
        
        # Generate explanation
        explanation = ai_explanation_service.generate_sip_explanation(
            sip_recommendation=sip_recommendation,
            user_profile=request.dict()
        )
        
        sip_recommendation['explanation'] = explanation
        
        return {
            "recommendation": sip_recommendation,
            "timestamp": datetime.now(),
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating SIP recommendation: {str(e)}")

@app.get("/portfolio/rebalance")
async def get_rebalancing_suggestions():
    """Get portfolio rebalancing suggestions"""
    try:
        market_conditions = sentiment_service.analyze_market_sentiment()
        
        # Mock current portfolio for demo
        current_portfolio = {
            "equity": 60,
            "debt": 30,
            "others": 10
        }
        
        suggestions = portfolio_optimizer.generate_rebalancing_suggestions(
            current_portfolio=current_portfolio,
            market_conditions=market_conditions
        )
        
        # Generate explanation
        explanation = ai_explanation_service.generate_rebalancing_explanation(
            suggestions=suggestions,
            current_allocation=current_portfolio
        )
        
        return {
            "suggestions": suggestions,
            "explanation": explanation,
            "current_allocation": current_portfolio,
            "market_conditions": market_conditions,
            "timestamp": datetime.now(),
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating rebalancing suggestions: {str(e)}")

@app.get("/insights/market")
async def get_market_insights():
    """Get comprehensive market insights with AI explanations"""
    try:
        market_data = market_service.get_market_overview()
        sentiment_data = sentiment_service.analyze_market_sentiment()
        
        explanation = ai_explanation_service.generate_market_insight_explanation(
            market_data=market_data,
            sentiment_data=sentiment_data
        )
        
        return {
            "market_data": market_data,
            "sentiment_data": sentiment_data,
            "explanation": explanation,
            "timestamp": datetime.now(),
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating market insights: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)