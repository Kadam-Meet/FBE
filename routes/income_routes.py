from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from database import get_db
from auth.dependencies import get_current_user
from models.user_model import User
from models.income_model import Income
from schemas.income_schema import IncomeCreate, IncomeUpdate, IncomeResponse

router = APIRouter(
    prefix="/income",
    tags=["Income"]
)


@router.get("/", response_model=List[IncomeResponse])
def list_income(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return (
        db.query(Income)
        .filter(Income.user_id == current_user.id)
        .order_by(Income.date.desc())
        .all()
    )


@router.post("/", response_model=IncomeResponse)
def create_income(
    payload: IncomeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    income = Income(
        user_id=current_user.id,
        amount=payload.amount,
        source=payload.source,
        description=payload.description,
        date=payload.date,
    )

    db.add(income)
    db.commit()
    db.refresh(income)
    return income


@router.put("/{income_id}", response_model=IncomeResponse)
def update_income(
    income_id: UUID,
    payload: IncomeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    income = db.query(Income).filter(
        Income.id == income_id,
        Income.user_id == current_user.id,
    ).first()

    if not income:
        raise HTTPException(status_code=404, detail="Income entry not found")

    income.amount = payload.amount
    income.source = payload.source
    income.description = payload.description
    income.date = payload.date

    db.commit()
    db.refresh(income)
    return income


@router.delete("/{income_id}")
def delete_income(
    income_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    income = db.query(Income).filter(
        Income.id == income_id,
        Income.user_id == current_user.id,
    ).first()

    if not income:
        raise HTTPException(status_code=404, detail="Income entry not found")

    db.delete(income)
    db.commit()
    return {"message": "Income deleted successfully"}