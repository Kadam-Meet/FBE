from pydantic import BaseModel
from typing import List


class ChartData(BaseModel):
    month: str
    income: float
    expense: float


class ForecastItem(BaseModel):
    month: str
    predictedAmount: float
    confidence: float


class Insight(BaseModel):
    type: str
    title: str
    description: str


class ForecastResponse(BaseModel):
    chartData: List[ChartData]
    forecast: List[ForecastItem]
    insights: List[Insight]