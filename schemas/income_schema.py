from pydantic import BaseModel
from datetime import date
from uuid import UUID

class IncomeCreate(BaseModel):
    amount: float
    source: str
    description: str
    date: date

class IncomeUpdate(BaseModel):
    amount: float
    source: str
    description: str
    date: date

class IncomeResponse(BaseModel):
    id: UUID
    amount: float
    source: str
    description: str
    date: date

    class Config:
        from_attributes = True