from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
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

app = FastAPI(
    title="GenAI FinVest API",
    description="Autonomous Generative Investment Advisor for Retail India",
    version="1.0.0"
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

class SIPRequest(BaseModel):
    monthly_income: float
    monthly_expenses: float
    risk_profile: str

@app.get("/")
async def root():
    return {"message": "GenAI FinVest API", "status": "active", "timestamp": datetime.now()}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now()}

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