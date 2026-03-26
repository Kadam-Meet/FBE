from pydantic import BaseModel


class InvestmentCreate(BaseModel):
    stockName: str
    buyPrice: float
    sellPrice: float
    quantity: int
    taxSlab: float


class InvestmentResponse(BaseModel):
    id: str
    stock_name: str
    buy_price: float
    sell_price: float
    quantity: int
    tax_slab: float

    class Config:
        from_attributes = True