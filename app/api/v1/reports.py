from fastapi import APIRouter,Depends,HTTPException
from app.schemas import Category
from app.models import Category as BudgetModel
from sqlalchemy.orm import Session
from app.api import get_db, get_current_user
from app.schemas import User
from app.schemas import BudgetVsActualResponse as Report
from app.schemas import MonthlyReportItem as MonthlyReport
from app.services import budget_vs_actual, get_monthly_report as get_monthly_report_service

report_router = APIRouter()

@report_router.get("/actual_vs_planned")
def get_budget_vs_actual(year: int, month: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    try:
        report_data = budget_vs_actual(db, user.id, year, month)
        return Report(**report_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@report_router.get("/monthly_report")
def monthly_report(year: int, month: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    try:
        report_data = get_monthly_report_service(db, user.id, year, month)
        return MonthlyReport(**report_data)
    except Exception as e:
        raise HTTPException(status_code=500 , detail=str(e))

