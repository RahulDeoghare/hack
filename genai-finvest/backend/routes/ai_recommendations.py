from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import json

from database.connection import get_db
from database.models import User, AIRecommendation, InvestmentSignal, MarketTrendAnalysis, InvestmentStrategy, AIInsight
from routes.auth import get_current_user
from services.ai_investment_strategy_service import AIInvestmentStrategyService

router = APIRouter(prefix="/api/v1/ai", tags=["AI Investment Strategies"])

# Initialize AI service
ai_service = AIInvestmentStrategyService()

@router.get("/recommendations", response_model=List[Dict[str, Any]])
async def get_investment_recommendations(
    time_horizon: str = Query("medium_term", description="Investment time horizon: short_term, medium_term, long_term"),
    risk_tolerance: Optional[str] = Query(None, description="Risk tolerance: conservative, moderate, aggressive"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get AI-powered investment recommendations based on user profile and market analysis
    """
    try:
        # Prepare user profile for AI analysis
        user_profile = {
            'risk_profile': risk_tolerance or current_user.risk_profile or 'moderate',
            'annual_income': current_user.annual_income,
            'investment_experience': current_user.investment_experience,
            'user_id': current_user.id
        }
        
        # Get user's current portfolio data
        portfolio_data = await _get_user_portfolio_data(current_user.id, db)
        
        # Generate AI recommendations
        recommendations = await ai_service.get_investment_recommendations(
            user_profile=user_profile,
            portfolio_data=portfolio_data
        )
        
        # Store recommendations in database for future reference
        await _store_recommendations(recommendations, current_user.id, db)
        
        # Convert to response format
        response_data = []
        for rec in recommendations:
            response_data.append({
                "symbol": rec.symbol,
                "action": rec.action.value,
                "confidence": round(rec.confidence, 3),
                "target_price": round(rec.target_price, 2),
                "current_price": round(rec.entry_price, 2),
                "stop_loss": round(rec.stop_loss, 2),
                "expected_return": round(rec.expected_return, 2),
                "risk_level": rec.risk_level.value,
                "time_horizon": rec.time_horizon,
                "reasoning": rec.reasoning,
                "upside_potential": round(((rec.target_price - rec.entry_price) / rec.entry_price) * 100, 2),
                "risk_reward_ratio": round((rec.target_price - rec.entry_price) / (rec.entry_price - rec.stop_loss), 2) if rec.stop_loss < rec.entry_price else 0
            })
        
        return response_data
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate AI recommendations: {str(e)}"
        )

@router.get("/market-timing/{symbol}")
async def get_market_timing_analysis(
    symbol: str,
    time_horizon: str = Query("medium_term", description="Analysis time horizon"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get AI analysis on optimal timing to invest in a specific stock
    """
    try:
        timing_analysis = await ai_service.analyze_when_to_invest(symbol, time_horizon)
        
        return {
            "symbol": symbol,
            "analysis_date": datetime.utcnow().isoformat(),
            "time_horizon": time_horizon,
            "current_trend": timing_analysis.get("current_trend", {}),
            "entry_signals": timing_analysis.get("entry_signals", []),
            "risk_factors": timing_analysis.get("risk_factors", []),
            "optimal_entry_range": timing_analysis.get("optimal_entry_range", {}),
            "market_cycle_position": timing_analysis.get("market_cycle_position", ""),
            "volatility_forecast": timing_analysis.get("volatility_forecast", {}),
            "recommendation": timing_analysis.get("recommendation", ""),
            "confidence_score": timing_analysis.get("confidence_score", 0.5)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze market timing: {str(e)}"
        )

@router.get("/investment-allocation")
async def get_investment_allocation_strategy(
    investment_amount: float = Query(..., description="Amount to invest"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get AI-powered advice on where to allocate investment funds
    """
    try:
        user_profile = {
            'risk_profile': current_user.risk_profile or 'moderate',
            'annual_income': current_user.annual_income,
            'investment_experience': current_user.investment_experience,
            'user_id': current_user.id
        }
        
        portfolio_data = await _get_user_portfolio_data(current_user.id, db)
        
        allocation_strategy = await ai_service.analyze_where_to_invest(
            user_profile=user_profile,
            investment_amount=investment_amount,
            portfolio_data=portfolio_data
        )
        
        return {
            "investment_amount": investment_amount,
            "analysis_date": datetime.utcnow().isoformat(),
            "sector_allocation": allocation_strategy.get("sector_allocation", {}),
            "diversification_opportunities": allocation_strategy.get("diversification_opportunities", {}),
            "risk_based_allocation": allocation_strategy.get("risk_based_allocation", {}),
            "recommended_stocks": allocation_strategy.get("recommended_stocks", []),
            "alternative_investments": allocation_strategy.get("alternative_investments", []),
            "rebalancing_recommendations": allocation_strategy.get("rebalancing_recommendations", [])
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate allocation strategy: {str(e)}"
        )

@router.get("/holding-duration/{symbol}")
async def get_holding_duration_analysis(
    symbol: str,
    entry_price: float = Query(..., description="Your entry price for the stock"),
    target_return: float = Query(15.0, description="Target return percentage"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get AI analysis on optimal holding duration and exit strategy
    """
    try:
        user_goals = {
            'target_return': target_return,
            'risk_tolerance': current_user.risk_profile or 'moderate',
            'time_preference': 'flexible'  # Could be made configurable
        }
        
        duration_analysis = await ai_service.analyze_investment_duration(
            symbol=symbol,
            entry_price=entry_price,
            user_goals=user_goals
        )
        
        return {
            "symbol": symbol,
            "entry_price": entry_price,
            "target_return": target_return,
            "analysis_date": datetime.utcnow().isoformat(),
            "fundamental_outlook": duration_analysis.get("fundamental_outlook", {}),
            "technical_targets": duration_analysis.get("technical_targets", {}),
            "exit_strategies": duration_analysis.get("exit_strategies", []),
            "milestone_targets": duration_analysis.get("milestone_targets", []),
            "recommended_holding_period": duration_analysis.get("recommended_holding_period", {}),
            "risk_timeline": duration_analysis.get("risk_timeline", {}),
            "dividend_timeline": duration_analysis.get("dividend_timeline", {})
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze holding duration: {str(e)}"
        )

@router.get("/market-outlook")
async def get_market_outlook(
    time_horizon: str = Query("medium_term", description="Outlook time horizon"),
    sectors: Optional[List[str]] = Query(None, description="Specific sectors to analyze"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get comprehensive AI-powered market outlook and trends
    """
    try:
        market_outlook = await ai_service.get_market_outlook(time_horizon)
        
        # Store market analysis in database
        market_trend = MarketTrendAnalysis(
            analysis_date=datetime.utcnow(),
            market_trend=market_outlook.get("overall_direction", {}).get("trend", "neutral"),
            trend_strength=market_outlook.get("overall_direction", {}).get("strength", 0.5),
            volatility_level=market_outlook.get("volatility_forecast", {}).get("level", 0.5),
            sentiment_score=market_outlook.get("sentiment_analysis", {}).get("score", 0.0),
            key_drivers=json.dumps(market_outlook.get("key_drivers", [])),
            risk_factors=json.dumps(market_outlook.get("risk_factors", [])),
            opportunities=json.dumps(market_outlook.get("opportunities", [])),
            ai_analysis=json.dumps(market_outlook.get("actionable_insights", []))
        )
        
        db.add(market_trend)
        db.commit()
        
        return {
            "time_horizon": time_horizon,
            "analysis_date": datetime.utcnow().isoformat(),
            "overall_direction": market_outlook.get("overall_direction", {}),
            "key_drivers": market_outlook.get("key_drivers", []),
            "risk_factors": market_outlook.get("risk_factors", []),
            "opportunities": market_outlook.get("opportunities", []),
            "sector_outlook": market_outlook.get("sector_outlook", {}),
            "volatility_forecast": market_outlook.get("volatility_forecast", {}),
            "sentiment_analysis": market_outlook.get("sentiment_analysis", {}),
            "actionable_insights": market_outlook.get("actionable_insights", [])
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate market outlook: {str(e)}"
        )

@router.get("/insights")
async def get_ai_insights(
    insight_type: Optional[str] = Query(None, description="Filter by insight type"),
    limit: int = Query(10, description="Number of insights to return"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get recent AI-generated market and investment insights
    """
    try:
        query = db.query(AIInsight).filter(
            AIInsight.expires_at > datetime.utcnow()
        )
        
        if insight_type:
            query = query.filter(AIInsight.insight_type == insight_type)
        
        insights = query.order_by(
            AIInsight.is_featured.desc(),
            AIInsight.relevance_score.desc(),
            AIInsight.created_at.desc()
        ).limit(limit).all()
        
        return [
            {
                "id": insight.id,
                "type": insight.insight_type,
                "title": insight.title,
                "content": insight.content,
                "relevance_score": insight.relevance_score,
                "confidence_level": insight.confidence_level,
                "time_sensitivity": insight.time_sensitivity,
                "affected_symbols": json.loads(insight.affected_symbols) if insight.affected_symbols else [],
                "created_at": insight.created_at.isoformat(),
                "is_featured": insight.is_featured
            }
            for insight in insights
        ]
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch AI insights: {str(e)}"
        )

@router.post("/strategy")
async def create_investment_strategy(
    strategy_data: Dict[str, Any],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new AI-optimized investment strategy for the user
    """
    try:
        # Create investment strategy
        investment_strategy = InvestmentStrategy(
            user_id=current_user.id,
            strategy_name=strategy_data.get("name", f"AI Strategy {datetime.now().strftime('%Y%m%d')}"),
            strategy_type=strategy_data.get("type", "ai_optimized"),
            target_allocation=json.dumps(strategy_data.get("allocation", {})),
            risk_parameters=json.dumps(strategy_data.get("risk_params", {})),
            performance_targets=json.dumps(strategy_data.get("targets", {})),
            rebalancing_rules=json.dumps(strategy_data.get("rebalancing", {}))
        )
        
        db.add(investment_strategy)
        db.commit()
        db.refresh(investment_strategy)
        
        return {
            "strategy_id": investment_strategy.id,
            "message": "Investment strategy created successfully",
            "strategy": {
                "name": investment_strategy.strategy_name,
                "type": investment_strategy.strategy_type,
                "created_at": investment_strategy.created_at.isoformat()
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create investment strategy: {str(e)}"
        )

@router.get("/recommendations/history")
async def get_recommendation_history(
    limit: int = Query(20, description="Number of recommendations to return"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's AI recommendation history with performance tracking
    """
    try:
        recommendations = db.query(AIRecommendation).filter(
            AIRecommendation.user_id == current_user.id
        ).order_by(
            AIRecommendation.created_at.desc()
        ).limit(limit).all()
        
        history = []
        for rec in recommendations:
            history.append({
                "id": rec.id,
                "symbol": rec.stock_symbol,
                "action": rec.recommendation_type,
                "confidence": rec.confidence_score,
                "target_price": rec.target_price,
                "entry_price": rec.entry_price,
                "expected_return": rec.expected_return,
                "risk_level": rec.risk_level,
                "reasoning": rec.reasoning,
                "created_at": rec.created_at.isoformat(),
                "expires_at": rec.expires_at.isoformat() if rec.expires_at else None,
                "is_active": rec.is_active,
                "time_horizon": rec.time_horizon
            })
        
        return {
            "recommendations": history,
            "total_count": len(history)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch recommendation history: {str(e)}"
        )

# Helper functions
async def _get_user_portfolio_data(user_id: int, db: Session) -> Optional[Dict]:
    """Get user's current portfolio data for AI analysis"""
    try:
        # This would fetch actual portfolio data from database
        # For now, returning a placeholder structure
        return {
            "total_value": 0,
            "holdings": [],
            "cash_balance": 0,
            "sector_allocation": {},
            "risk_metrics": {}
        }
    except Exception:
        return None

async def _store_recommendations(recommendations: List, user_id: int, db: Session):
    """Store AI recommendations in the database"""
    try:
        for rec in recommendations:
            db_rec = AIRecommendation(
                user_id=user_id,
                stock_symbol=rec.symbol,
                recommendation_type=rec.action.value,
                confidence_score=rec.confidence,
                reasoning=rec.reasoning,
                target_price=rec.target_price,
                stop_loss=rec.stop_loss,
                entry_price=rec.entry_price,
                expected_return=rec.expected_return,
                time_horizon=rec.time_horizon,
                risk_level=rec.risk_level.value,
                expires_at=datetime.utcnow() + timedelta(days=30)  # 30 days validity
            )
            db.add(db_rec)
        
        db.commit()
    except Exception as e:
        print(f"Error storing recommendations: {e}")
        db.rollback()