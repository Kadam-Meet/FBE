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
        month_key = e.date.strftime("%Y-%m")
        monthly_expense[month_key] += float(e.amount)

    for i in income:
        month_key = i.date.strftime("%Y-%m")
        monthly_income[month_key] += float(i.amount)

    all_months = sorted(set(monthly_expense.keys()) | set(monthly_income.keys()))

    chart_data = []
    monthly_points = []

    for month_key in all_months:
        month_label = month_key[5:7] + "-" + month_key[:4]
        income_value = float(monthly_income.get(month_key, 0))
        expense_value = float(monthly_expense.get(month_key, 0))

        chart_data.append({
            "month": month_label,
            "income": income_value,
            "expense": expense_value
        })
        monthly_points.append({
            "key": month_key,
            "label": month_label,
            "income": income_value,
            "expense": expense_value,
        })

    expense_series = [point["expense"] for point in monthly_points if point["expense"] > 0]
    recent_expenses = expense_series[-3:] if len(expense_series) >= 3 else expense_series
    avg_expense = sum(recent_expenses) / max(len(recent_expenses), 1)

    if monthly_points:
        latest_income = monthly_points[-1]["income"]
        latest_expense = monthly_points[-1]["expense"]
        confidence = 0.9 if len(monthly_points) >= 6 else 0.82 if len(monthly_points) >= 3 else 0.72
    else:
        latest_income = 0.0
        latest_expense = 0.0
        confidence = 0.65

    predicted_amount = avg_expense
    if latest_expense > 0:
        # Blend recent average with the latest month for smoother predictions.
        predicted_amount = (avg_expense * 0.7) + (latest_expense * 0.3)

    forecast = [
        {
            "month": "Next Month",
            "predictedAmount": round(predicted_amount, 2),
            "confidence": round(confidence, 2)
        }
    ]

    insights = []

    if not monthly_points:
        insights.append(
            {
                "type": "tip",
                "title": "Add transactions to unlock insights",
                "description": "Log income and expenses to receive personalized forecast insights."
            }
        )
    else:
        if len(monthly_points) >= 2:
            prev_expense = monthly_points[-2]["expense"]
            curr_expense = monthly_points[-1]["expense"]
            if prev_expense > 0:
                delta_pct = ((curr_expense - prev_expense) / prev_expense) * 100
                if delta_pct >= 8:
                    insights.append(
                        {
                            "type": "warning",
                            "title": "Spending trend is rising",
                            "description": f"Your latest monthly spending is up {delta_pct:.1f}% compared to the previous month."
                        }
                    )
                elif delta_pct <= -8:
                    insights.append(
                        {
                            "type": "achievement",
                            "title": "Great spending control",
                            "description": f"Your latest monthly spending is down {abs(delta_pct):.1f}% from the previous month."
                        }
                    )

        overspending_months = [point for point in monthly_points if point["income"] > 0 and point["expense"] > point["income"]]
        if overspending_months:
            insights.append(
                {
                    "type": "warning",
                    "title": "Overspending detected",
                    "description": f"You spent more than your income in {len(overspending_months)} month(s)."
                }
            )

        if latest_income > 0 and predicted_amount > latest_income:
            gap = predicted_amount - latest_income
            insights.append(
                {
                    "type": "tip",
                    "title": "Close your projected gap",
                    "description": f"Projected spending is about {gap:.0f} above your latest income. Consider trimming flexible expenses."
                }
            )
        else:
            potential_buffer = max(latest_income - predicted_amount, 0)
            insights.append(
                {
                    "type": "achievement",
                    "title": "You are on a sustainable track",
                    "description": f"Your forecast suggests a positive monthly buffer of around {potential_buffer:.0f}."
                }
            )

    # Keep payload compact and predictable for the frontend.
    insights = insights[:3]

    return {
        "chartData": chart_data,
        "forecast": forecast,
        "insights": insights
    }