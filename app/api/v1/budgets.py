from fastapi import APIRouter,Depends,HTTPException
from app.schemas import Budget
from app.models import Budget as BudgetModel
from app.models import Category as CategoryModel
from sqlalchemy.orm import Session
from app.api import get_db, get_current_user
from app.schemas import User


budget_router  = APIRouter()

@budget_router.post("/create")
def create_budget(budget: Budget, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    budget.user_id = current_user.id
    category = db.query(CategoryModel).filter(CategoryModel.id == budget.category_id,CategoryModel.user_id == current_user.id,).first()
    if not category:
        raise HTTPException(status_code=400, detail="Category does not belong to current user")

    try:
        db.add(BudgetModel(**budget.model_dump(exclude={"id"})))
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500,detail={str(e)})   
    return {"message":"Budget created successfully"}

@budget_router.get("/list")
def get_budgets(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    budgets = db.query(BudgetModel).filter(BudgetModel.user_id == current_user.id).all()
    return budgets

@budget_router.get("/{id}")
def get_budget_by_id(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    budget = db.query(BudgetModel).filter(BudgetModel.id == id,BudgetModel.user_id == current_user.id).first()
    if not budget:
        raise HTTPException(status_code=404,detail="Budget not found")
    return budget

@budget_router.put("/{id}")
def update_budget(id: int, budget: Budget, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    existing_budget = db.query(BudgetModel).filter(BudgetModel.id == id,BudgetModel.user_id == current_user.id,).first()
    if not existing_budget:
        raise HTTPException(status_code=404,detail="Budget not found")

    category = db.query(CategoryModel).filter(CategoryModel.id == budget.category_id, CategoryModel.user_id == current_user.id).first()
    if not category:
        raise HTTPException(status_code=400, detail="Category does not belong to current user")

    try:
        existing_budget.category_id = budget.category_id
        existing_budget.year = budget.year
        existing_budget.month = budget.month
        existing_budget.planned_amount = budget.planned_amount
        db.commit()     
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500,detail={str(e)})
    
    return {"message":"Budget updated successfully"}

@budget_router.delete("/{id}")
def delete_budget(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    existing_budget = db.query(BudgetModel).filter(BudgetModel.id == id,BudgetModel.user_id == current_user.id).first()
    if not existing_budget:
        raise HTTPException(status_code=404,detail="Budget not found")

    try:
        db.delete(existing_budget)
        db.commit()     
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500,detail={str(e)})

    return {"message":"Budget deleted successfully"}


