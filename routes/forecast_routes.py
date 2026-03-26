from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.expense_model import Expense
from models.income_model import Income
from auth.dependencies import get_current_user
from schemas.forecast_schema import ForecastResponse
from collections import defaultdict

router = APIRouter(prefix="/forecast", tags=["Forecast"])


@router.get("/", response_model=ForecastResponse)
def get_forecast(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):

    expenses = db.query(Expense).filter(
        Expense.user_id == current_user.id
    ).all()

    income = db.query(Income).filter(
        Income.user_id == current_user.id
    ).all()

    monthly_expense = defaultdict(float)
    monthly_income = defaultdict(float)

    for e in expenses:
        month = e.date.strftime("%b")
        monthly_expense[month] += float(e.amount)

    for i in income:
        month = i.date.strftime("%b")
        monthly_income[month] += float(i.amount)

    chart_data = []

    for month in monthly_expense:
        chart_data.append({
            "month": month,
            "income": float(monthly_income.get(month, 0)),
            "expense": float(monthly_expense.get(month, 0))
        })

    avg_expense = sum(monthly_expense.values()) / max(len(monthly_expense), 1)

    forecast = [
        {
            "month": "Next Month",
            "predictedAmount": avg_expense,
            "confidence": 0.8
        }
    ]

    insights = [
        {
            "type": "tip",
            "title": "Monitor shopping",
            "description": "Shopping expenses increased recently."
        }
    ]

    return {
        "chartData": chart_data,
        "forecast": forecast,
        "insights": insights
    }