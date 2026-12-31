from fastmcp import Context
from fastmcp.server.sessions import SessionId

from app.db.context import get_db
from app.mcp_instance import mcp
from app.models import Category as CategoryModel
from app.models import Transaction as TransactionModel
from app.schemas import Transaction
from app.tools.helpers import get_user_id,model_dict

@mcp.tool()
async def create_transaction(transaction:Transaction,session_id:SessionId,ctx:Context)->dict:
    transaction.user_id=await get_user_id(session_id)
    with get_db() as db:
        category=db.query(CategoryModel).filter(CategoryModel.id==transaction.category_id,CategoryModel.user_id==transaction.user_id).first()
        if not category:
            raise ValueError("Category does not belong to user")
        try:
            db.add(TransactionModel(**transaction.model_dump(exclude={"id","transaction_date"}),date=transaction.transaction_date))
            db.commit()
        except Exception:
            db.rollback()
            raise
        return {"message":"Transaction created successfully"}

@mcp.tool()
async def get_transactions(session_id:SessionId,ctx:Context)->list[dict]:
    user_id=await get_user_id(session_id)
    with get_db() as db:
        transactions=db.query(TransactionModel).filter(TransactionModel.user_id==user_id).all()
        return [model_dict(transaction) for transaction in transactions]

@mcp.tool()
async def get_transaction(id:int,session_id:SessionId,ctx:Context)->dict:
    user_id=await get_user_id(session_id)
    with get_db() as db:
        transaction=db.query(TransactionModel).filter(TransactionModel.id==id,TransactionModel.user_id==user_id).first()
        if not transaction:
            raise ValueError("Transaction not found")
        return model_dict(transaction)

@mcp.tool()
async def update_transaction(id:int,transaction_data:Transaction,session_id:SessionId,ctx:Context)->dict:
    user_id=await get_user_id(session_id)
    transaction_data.user_id=user_id
    with get_db() as db:
        transaction=db.query(TransactionModel).filter(TransactionModel.id==id,TransactionModel.user_id==user_id).first()
        if not transaction:
            raise ValueError("Transaction not found")
        category=db.query(CategoryModel).filter(CategoryModel.id==transaction_data.category_id,CategoryModel.user_id==transaction_data.user_id).first()
        if not category:
            raise ValueError("Category does not belong to user")
        try:
            transaction.category_id=transaction_data.category_id
            transaction.amount=transaction_data.amount
            transaction.date=transaction_data.transaction_date
            transaction.description=transaction_data.description
            db.commit()
        except Exception:
            db.rollback()
            raise
        return {"message":"Transaction updated successfully"}

@mcp.tool()
async def delete_transaction(id:int,session_id:SessionId,ctx:Context)->dict:
    user_id=await get_user_id(session_id)
    with get_db() as db:
        transaction=db.query(TransactionModel).filter(TransactionModel.id==id,TransactionModel.user_id==user_id).first()
        if not transaction:
            raise ValueError("Transaction not found")
        try:
            db.delete(transaction)
            db.commit()
        except Exception:
            db.rollback()
            raise
        return {"message":"Transaction deleted successfully"}
