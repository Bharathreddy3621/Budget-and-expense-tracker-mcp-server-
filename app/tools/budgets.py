from fastmcp import Context
from fastmcp.server.sessions import SessionId

from app.db.context import get_db
from app.mcp_instance import mcp
from app.models import Budget as BudgetModel
from app.models import Category as CategoryModel
from app.schemas import Budget
from app.tools.helpers import get_user_id,model_dict

@mcp.tool()
async def create_budget(budget:Budget,session_id:SessionId,ctx:Context)->dict:
    budget.user_id=await get_user_id(session_id)
    with get_db() as db:
        category=db.query(CategoryModel).filter(CategoryModel.id==budget.category_id,CategoryModel.user_id==budget.user_id).first()
        if not category:
            raise ValueError("Category does not belong to user")
        try:
            db.add(BudgetModel(**budget.model_dump(exclude={"id"})))
            db.commit()
        except Exception:
            db.rollback()
            raise
        return {"message":"Budget created successfully"}

@mcp.tool()
async def get_budgets(session_id:SessionId,ctx:Context)->list[dict]:
    user_id=await get_user_id(session_id)
    with get_db() as db:
        budgets=db.query(BudgetModel).filter(BudgetModel.user_id==user_id).all()
        return [model_dict(budget) for budget in budgets]

@mcp.tool()
async def get_budget_by_id(id:int,session_id:SessionId,ctx:Context)->dict:
    user_id=await get_user_id(session_id)
    with get_db() as db:
        budget=db.query(BudgetModel).filter(BudgetModel.id==id,BudgetModel.user_id==user_id).first()
        if not budget:
            raise ValueError("Budget not found")
        return model_dict(budget)

@mcp.tool()
async def update_budget(id:int,budget:Budget,session_id:SessionId,ctx:Context)->dict:
    user_id=await get_user_id(session_id)
    budget.user_id=user_id
    with get_db() as db:
        existing=db.query(BudgetModel).filter(BudgetModel.id==id,BudgetModel.user_id==user_id).first()
        if not existing:
            raise ValueError("Budget not found")
        category=db.query(CategoryModel).filter(CategoryModel.id==budget.category_id,CategoryModel.user_id==budget.user_id).first()
        if not category:
            raise ValueError("Category does not belong to user")
        try:
            existing.category_id=budget.category_id
            existing.year=budget.year
            existing.month=budget.month
            existing.planned_amount=budget.planned_amount
            db.commit()
        except Exception:
            db.rollback()
            raise
        return {"message":"Budget updated successfully"}

@mcp.tool()
async def delete_budget(id:int,session_id:SessionId,ctx:Context)->dict:
    user_id=await get_user_id(session_id)
    with get_db() as db:
        budget=db.query(BudgetModel).filter(BudgetModel.id==id,BudgetModel.user_id==user_id).first()
        if not budget:
            raise ValueError("Budget not found")
        try:
            db.delete(budget)
            db.commit()
        except Exception:
            db.rollback()
            raise
        return {"message":"Budget deleted successfully"}
