from datetime import datetime
from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel

InvestmentType = Literal['stocks', 'crypto', 'mutual_funds', 'fd', 'rd', 'sip', 'gold']


class InvestmentCreate(BaseModel):
    stockName: str
    investmentType: InvestmentType = 'stocks'
    buyPrice: float
    sellPrice: Optional[float] = None
    quantity: int
    taxSlab: float
    buyDate: Optional[datetime] = None
    sellDate: Optional[datetime] = None
    status: Optional[str] = None


class InvestmentUpdate(BaseModel):
    stockName: str
    investmentType: InvestmentType = 'stocks'
    buyPrice: float
    sellPrice: Optional[float] = None
    quantity: int
    taxSlab: float
    buyDate: Optional[datetime] = None
    sellDate: Optional[datetime] = None
    status: Optional[str] = None


class InvestmentResponse(BaseModel):
    id: UUID
    user_id: UUID
    stock_name: str
    investment_type: InvestmentType
    buy_price: float
    sell_price: Optional[float] = None
    quantity: int
    buy_date: datetime
    sell_date: Optional[datetime] = None
    tax_slab: float
    status: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True