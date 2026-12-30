from pydantic import BaseModel
from decimal import Decimal


class MonthlyReportItem(BaseModel):
    year: int
    month: int
    total_planned: Decimal
    total_actual: Decimal
    remaining: Decimal
    transaction_count: int


class BudgetVsActual(BaseModel):
    category_id: int
    category_name: str
    planned_amount: Decimal
    actual_amount: Decimal
    remaining: Decimal
    percentage_used: float
    over_budget: bool


class BudgetVsActualResponse(BaseModel):
    year: int
    month: int
    total_planned: Decimal
    total_actual: Decimal
    total_remaining: Decimal
    categories: list[BudgetVsActual]
