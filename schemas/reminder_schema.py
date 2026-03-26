from pydantic import BaseModel
from datetime import date
from uuid import UUID


class ReminderCreate(BaseModel):
    name: str
    amount: float
    dueDate: date  # frontend sends YYYY-MM-DD, Pydantic parses to date


class ReminderUpdate(BaseModel):
    name: str
    amount: float
    dueDate: date


class ReminderResponse(BaseModel):
    id: UUID
    name: str
    amount: float
    due_date: date
    is_paid: bool

    class Config:
        from_attributes = True