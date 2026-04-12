from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from auth.dependencies import get_current_user
from database import get_db
from models.investment_model import Investment
from models.user_model import User
from schemas.investment_schema import InvestmentCreate, InvestmentResponse, InvestmentUpdate

router = APIRouter(prefix="/investments", tags=["Investments"])


@router.get("/", response_model=List[InvestmentResponse])
def get_investments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Investment)
        .filter(Investment.user_id == current_user.id)
        .order_by(Investment.created_at.desc())
        .all()
    )


@router.post("/", response_model=InvestmentResponse)
def create_investment(
    payload: InvestmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    now = datetime.utcnow()
    investment = Investment(
        user_id=current_user.id,
        stock_name=payload.stockName,
        investment_type=payload.investmentType,
        buy_price=payload.buyPrice,
        sell_price=payload.sellPrice,
        quantity=payload.quantity,
        buy_date=payload.buyDate or now,
        sell_date=payload.sellDate,
        tax_slab=payload.taxSlab,
        status=payload.status,
    )

    db.add(investment)
    db.commit()
    db.refresh(investment)
    return investment


@router.put("/{investment_id}", response_model=InvestmentResponse)
def update_investment(
    investment_id: str,
    payload: InvestmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    investment = (
        db.query(Investment)
        .filter(Investment.id == investment_id, Investment.user_id == current_user.id)
        .first()
    )

    if not investment:
        raise HTTPException(status_code=404, detail="Investment not found")

    investment.stock_name = payload.stockName
    investment.investment_type = payload.investmentType
    investment.buy_price = payload.buyPrice
    investment.sell_price = payload.sellPrice
    investment.quantity = payload.quantity
    investment.buy_date = payload.buyDate or investment.buy_date
    investment.sell_date = payload.sellDate
    investment.tax_slab = payload.taxSlab
    investment.status = payload.status
    investment.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(investment)
    return investment


@router.delete("/{investment_id}")
def delete_investment(
    investment_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    investment = (
        db.query(Investment)
        .filter(Investment.id == investment_id, Investment.user_id == current_user.id)
        .first()
    )

    if not investment:
        raise HTTPException(status_code=404, detail="Investment not found")

    db.delete(investment)
    db.commit()
    return {"message": "Investment deleted successfully"}


@router.post("/analyze")
def analyze_investment(
    data: InvestmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    effective_sell_price = data.sellPrice if data.sellPrice is not None else data.buyPrice

    profit = (effective_sell_price - data.buyPrice) * data.quantity
    tax = profit * (data.taxSlab / 100)
    net_profit = profit - tax

    now = datetime.utcnow()
    investment = Investment(
        user_id=current_user.id,
        stock_name=data.stockName,
        investment_type=data.investmentType,
        buy_price=data.buyPrice,
        sell_price=effective_sell_price,
        quantity=data.quantity,
        buy_date=data.buyDate or now,
        sell_date=data.sellDate,
        tax_slab=data.taxSlab,
        status=data.status,
    )

    db.add(investment)
    db.commit()
    db.refresh(investment)

    return {
        "investment": investment,
        "result": {
            "profit": profit,
            "tax": tax,
            "netProfit": net_profit,
            "aiInsight": "This investment shows positive returns. Consider holding long-term for better gains."
        }
    }