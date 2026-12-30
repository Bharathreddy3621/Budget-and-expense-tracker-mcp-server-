from fastapi import APIRouter, Depends
from app.api.v1 import auth_router
from app.api.v1 import budget_router
from app.api.v1 import category_router
from app.api.v1 import report_router
from app.api.v1 import transaction_router
from app.api import get_current_user

public_router = APIRouter()
public_router.include_router(auth_router,prefix="/auth",tags=["auth"])

protected_router = APIRouter(dependencies=[Depends(get_current_user)])
protected_router.include_router(budget_router,prefix="/budgets",tags=["budgets"])
protected_router.include_router(category_router,prefix="/categories",tags=["categories"])       
protected_router.include_router(report_router,prefix="/reports",tags=["reports"])
protected_router.include_router(transaction_router,prefix="/transactions",tags=["transactions"])

api_router = APIRouter()

api_router.include_router(public_router)
api_router.include_router(protected_router)