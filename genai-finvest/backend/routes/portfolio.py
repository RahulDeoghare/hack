from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

# Database and models
from database.connection import get_db
from database.models import Portfolio as PortfolioModel, Transaction as TransactionModel
from models.user_schemas import Portfolio, PortfolioCreate, Transaction, TransactionCreate
from routes.auth import get_current_user
from database.models import User as UserModel

router = APIRouter(prefix="/api/portfolio", tags=["Portfolio Management"])

@router.get("/", response_model=List[Portfolio])
async def get_user_portfolios(
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all portfolios for the current user"""
    portfolios = db.query(PortfolioModel).filter(PortfolioModel.user_id == current_user.id).all()
    return [Portfolio.from_orm(portfolio) for portfolio in portfolios]

@router.post("/", response_model=Portfolio)
async def create_portfolio(
    portfolio: PortfolioCreate,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new portfolio"""
    try:
        db_portfolio = PortfolioModel(
            name=portfolio.name,
            description=portfolio.description,
            user_id=current_user.id
        )
        db.add(db_portfolio)
        db.commit()
        db.refresh(db_portfolio)
        
        return Portfolio.from_orm(db_portfolio)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating portfolio: {str(e)}"
        )

@router.get("/{portfolio_id}", response_model=Portfolio)
async def get_portfolio(
    portfolio_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific portfolio"""
    portfolio = db.query(PortfolioModel).filter(
        PortfolioModel.id == portfolio_id,
        PortfolioModel.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Portfolio not found"
        )
    
    return Portfolio.from_orm(portfolio)

@router.get("/{portfolio_id}/transactions", response_model=List[Transaction])
async def get_portfolio_transactions(
    portfolio_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all transactions for a specific portfolio"""
    # Verify portfolio ownership
    portfolio = db.query(PortfolioModel).filter(
        PortfolioModel.id == portfolio_id,
        PortfolioModel.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Portfolio not found"
        )
    
    transactions = db.query(TransactionModel).filter(
        TransactionModel.portfolio_id == portfolio_id
    ).order_by(TransactionModel.transaction_date.desc()).all()
    
    return [Transaction.from_orm(transaction) for transaction in transactions]

@router.post("/{portfolio_id}/transactions", response_model=Transaction)
async def add_transaction(
    portfolio_id: int,
    transaction: TransactionCreate,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a new transaction to a portfolio"""
    # Verify portfolio ownership
    portfolio = db.query(PortfolioModel).filter(
        PortfolioModel.id == portfolio_id,
        PortfolioModel.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Portfolio not found"
        )
    
    try:
        db_transaction = TransactionModel(
            user_id=current_user.id,
            portfolio_id=portfolio_id,
            stock_symbol=transaction.stock_symbol,
            transaction_type=transaction.transaction_type,
            quantity=transaction.quantity,
            price=transaction.price,
            total_amount=transaction.total_amount,
            fees=transaction.fees,
            notes=transaction.notes
        )
        
        db.add(db_transaction)
        db.commit()
        db.refresh(db_transaction)
        
        # Update portfolio totals
        await update_portfolio_totals(portfolio_id, db)
        
        return Transaction.from_orm(db_transaction)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error adding transaction: {str(e)}"
        )

@router.delete("/{portfolio_id}")
async def delete_portfolio(
    portfolio_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a portfolio"""
    portfolio = db.query(PortfolioModel).filter(
        PortfolioModel.id == portfolio_id,
        PortfolioModel.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Portfolio not found"
        )
    
    try:
        db.delete(portfolio)
        db.commit()
        return {"message": "Portfolio deleted successfully"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting portfolio: {str(e)}"
        )

async def update_portfolio_totals(portfolio_id: int, db: Session):
    """Update portfolio totals based on transactions"""
    try:
        # Get all transactions for this portfolio
        transactions = db.query(TransactionModel).filter(
            TransactionModel.portfolio_id == portfolio_id
        ).all()
        
        total_invested = 0.0
        
        for transaction in transactions:
            if transaction.transaction_type == "BUY":
                total_invested += transaction.total_amount
            elif transaction.transaction_type == "SELL":
                total_invested -= transaction.total_amount
        
        # Update portfolio
        portfolio = db.query(PortfolioModel).filter(PortfolioModel.id == portfolio_id).first()
        if portfolio:
            portfolio.total_invested = total_invested
            portfolio.updated_at = datetime.utcnow()
            db.commit()
            
    except Exception as e:
        print(f"Error updating portfolio totals: {e}")

@router.get("/{portfolio_id}/analysis")
async def get_portfolio_analysis(
    portfolio_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get detailed portfolio analysis including performance metrics"""
    # Verify portfolio ownership
    portfolio = db.query(PortfolioModel).filter(
        PortfolioModel.id == portfolio_id,
        PortfolioModel.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Portfolio not found"
        )
    
    try:
        # Get transactions and calculate holdings
        transactions = db.query(TransactionModel).filter(
            TransactionModel.portfolio_id == portfolio_id
        ).all()
        
        # Calculate holdings by stock
        holdings = {}
        for transaction in transactions:
            symbol = transaction.stock_symbol
            
            if symbol not in holdings:
                holdings[symbol] = {
                    "symbol": symbol,
                    "quantity": 0,
                    "total_cost": 0,
                    "transactions": []
                }
            
            if transaction.transaction_type == "BUY":
                holdings[symbol]["quantity"] += transaction.quantity
                holdings[symbol]["total_cost"] += transaction.total_amount
            elif transaction.transaction_type == "SELL":
                holdings[symbol]["quantity"] -= transaction.quantity
                holdings[symbol]["total_cost"] -= transaction.total_amount
            
            holdings[symbol]["transactions"].append(transaction)
        
        # Remove holdings with zero quantity
        active_holdings = {k: v for k, v in holdings.items() if v["quantity"] > 0}
        
        # Calculate average prices
        for holding in active_holdings.values():
            if holding["quantity"] > 0:
                holding["average_price"] = holding["total_cost"] / holding["quantity"]
            else:
                holding["average_price"] = 0
        
        # For demo purposes, add mock current prices and calculations
        # In production, fetch real-time prices from market service
        for symbol, holding in active_holdings.items():
            # Mock current price (in production, fetch from market service)
            mock_current_price = holding["average_price"] * (1 + (hash(symbol) % 20 - 10) / 100)
            
            holding["current_price"] = round(mock_current_price, 2)
            holding["current_value"] = holding["quantity"] * holding["current_price"]
            holding["unrealized_pnl"] = holding["current_value"] - holding["total_cost"]
            holding["unrealized_pnl_percent"] = (holding["unrealized_pnl"] / holding["total_cost"]) * 100 if holding["total_cost"] > 0 else 0
        
        # Calculate portfolio totals
        total_invested = sum(holding["total_cost"] for holding in active_holdings.values())
        current_value = sum(holding["current_value"] for holding in active_holdings.values())
        total_return = current_value - total_invested
        return_percent = (total_return / total_invested) * 100 if total_invested > 0 else 0
        
        return {
            "portfolio_id": portfolio_id,
            "portfolio_name": portfolio.name,
            "total_invested": round(total_invested, 2),
            "current_value": round(current_value, 2),
            "total_return": round(total_return, 2),
            "return_percent": round(return_percent, 2),
            "holdings": list(active_holdings.values()),
            "holdings_count": len(active_holdings),
            "analysis_date": datetime.utcnow(),
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error analyzing portfolio: {str(e)}"
        )