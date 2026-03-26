from pydantic import BaseModel
from typing import List
from datetime import datetime


class GroupCreate(BaseModel):
    name: str
    description: str


class GroupResponse(BaseModel):
    id: int
    name: str
    description: str

    class Config:
        from_attributes = True


class AddMember(BaseModel):
    email: str


class GroupMemberResponse(BaseModel):
    user_id: str
    name: str
    email: str

    class Config:
        from_attributes = True


class GroupExpenseSplitInput(BaseModel):
    user_id: str
    amount: float


class GroupExpenseSplitResponse(BaseModel):
    user_id: str
    amount: float

    class Config:
        from_attributes = True


class GroupExpenseCreate(BaseModel):
    group_id: int
    description: str
    amount: float
    split_type: str = "equal"
    splits: List[GroupExpenseSplitInput] = []


class GroupExpenseResponse(BaseModel):
    id: int
    group_id: int
    description: str
    amount: float
    paid_by: str
    paid_by_name: str
    created_at: datetime
    split_type: str
    splits: List[GroupExpenseSplitResponse]

    class Config:
        from_attributes = True


class GroupSettlementCreate(BaseModel):
    from_user_id: str
    to_user_id: str
    amount: float


class GroupSettlementResponse(BaseModel):
    id: int
    group_id: int
    from_user_id: str
    to_user_id: str
    from_user_name: str
    to_user_name: str
    amount: float
    created_at: datetime

    class Config:
        from_attributes = True