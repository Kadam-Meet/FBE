# from fastapi import APIRouter, Depends
# from sqlalchemy.orm import Session
# from typing import List
# from database import get_db
# from models.expense_model import Expense
# from schemas.expense_schema import ExpenseCreate, ExpenseResponse
# from auth.dependencies import get_current_user

# router = APIRouter(prefix="/expenses", tags=["Expenses"])


# @router.post("/", response_model=ExpenseResponse)
# def add_expense(
#     expense: ExpenseCreate,
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user)
# ):
#     new_expense = Expense(
#         user_id=current_user.id,
#         amount=expense.amount,
#         category=expense.category,
#         description=expense.description,
#         date=expense.date,
#         payment_method=expense.payment_method
#     )

#     db.add(new_expense)
#     db.commit()
#     db.refresh(new_expense)

#     return new_expense


# @router.get("/", response_model=List[ExpenseResponse])
# def get_expenses(
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user)
# ):
#     return db.query(Expense).filter(Expense.user_id == current_user.id).all()


# @router.delete("/{expense_id}")
# def delete_expense(
#     expense_id: str,
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user)
# ):
#     expense = db.query(Expense).filter(
#         Expense.id == expense_id,
#         Expense.user_id == current_user.id
#     ).first()

#     db.delete(expense)
#     db.commit()

#     return {"message": "Expense deleted"}

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from database import get_db
from models.expense_model import Expense
from schemas.expense_schema import ExpenseCreate, ExpenseResponse
from auth.dependencies import get_current_user

router = APIRouter(prefix="/expenses", tags=["Expenses"])


# ADD EXPENSE
@router.post("/", response_model=ExpenseResponse)
def add_expense(
    expense: ExpenseCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    new_expense = Expense(
        user_id=current_user.id,
        amount=expense.amount,
        category=expense.category,
        description=expense.description,
        date=expense.date,
        payment_method=expense.payment_method
    )

    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)

    return new_expense


# GET USER EXPENSES
@router.get("/", response_model=List[ExpenseResponse])
def get_expenses(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    expenses = db.query(Expense).filter(
        Expense.user_id == current_user.id
    ).all()

    return expenses


# UPDATE EXPENSE
@router.put("/{expense_id}", response_model=ExpenseResponse)
def update_expense(
    expense_id: UUID,
    expense: ExpenseCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    db_expense = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.user_id == current_user.id
    ).first()

    if not db_expense:
        raise HTTPException(status_code=404, detail="Expense not found")

    db_expense.amount = expense.amount
    db_expense.category = expense.category
    db_expense.description = expense.description
    db_expense.date = expense.date
    db_expense.payment_method = expense.payment_method

    db.commit()
    db.refresh(db_expense)

    return db_expense


# DELETE EXPENSE
@router.delete("/{expense_id}")
def delete_expense(
    expense_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    expense = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.user_id == current_user.id
    ).first()

    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")

    db.delete(expense)
    db.commit()

    return {"message": "Expense deleted successfully"}