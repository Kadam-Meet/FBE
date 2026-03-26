from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.investment_model import Investment
from schemas.investment_schema import InvestmentCreate
from datetime import datetime
import uuid

router = APIRouter(prefix="/investments", tags=["Investments"])


# GET ALL INVESTMENTS
@router.get("/")
def get_investments(db: Session = Depends(get_db)):
    investments = db.query(Investment).all()
    return investments


# ANALYZE INVESTMENT
@router.post("/analyze")
def analyze_investment(data: InvestmentCreate, db: Session = Depends(get_db)):

    profit = (data.sellPrice - data.buyPrice) * data.quantity
    tax = profit * (data.taxSlab / 100)
    net_profit = profit - tax

    investment = Investment(
        id=str(uuid.uuid4()),
        stock_name=data.stockName,
        buy_price=data.buyPrice,
        sell_price=data.sellPrice,
        quantity=data.quantity,
        tax_slab=data.taxSlab,
        created_at=datetime.utcnow()
    )

    db.add(investment)
    db.commit()

    return {
        "investment": investment,
        "result": {
            "profit": profit,
            "tax": tax,
            "netProfit": net_profit,
            "aiInsight": "This investment shows positive returns. Consider holding long-term for better gains."
        }
    }