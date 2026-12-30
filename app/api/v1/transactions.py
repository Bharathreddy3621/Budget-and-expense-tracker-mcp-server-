from fastapi import APIRouter,Depends,HTTPException
from app.schemas import Transaction
from app.models import Transaction as TransactionModel
from app.models import Category as CategoryModel
from sqlalchemy.orm import Session
from app.api import get_db, get_current_user
from app.schemas import User

transaction_router  = APIRouter()

@transaction_router.post("/create")
def create_trasaction(transaction: Transaction, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    transaction.user_id = current_user.id
    category = db.query(CategoryModel).filter(
        CategoryModel.id == transaction.category_id,
        CategoryModel.user_id == current_user.id,
    ).first()
    if not category:
        raise HTTPException(status_code=400, detail="Category does not belong to current user")

    try:
        transaction_data = transaction.model_dump(exclude={"id", "transaction_date"})
        db.add(TransactionModel(**transaction_data, date=transaction.transaction_date))
        db.commit() 
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500,detail={str(e)})

    return {"message":"Transaction created successfully"}

@transaction_router.get("/list")
def get_transactions(db:Session = Depends(get_db),user: User = Depends(get_current_user)):
    transactions = db.query(TransactionModel).filter(TransactionModel.user_id == user.id).all()
    return transactions

@transaction_router.get("/{id}")
def get_transaction(id: int, db:Session = Depends(get_db),user: User = Depends(get_current_user)):
    transaction = db.query(TransactionModel).filter(TransactionModel.id == id, TransactionModel.user_id == user.id).first()
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction

@transaction_router.patch("/{id}")
def update_transaction(id: int, transaction_data: Transaction, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    transaction = db.query(TransactionModel).filter(
        TransactionModel.id == id,
        TransactionModel.user_id == current_user.id,
    ).first()
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    category = db.query(CategoryModel).filter(
        CategoryModel.id == transaction_data.category_id,
        CategoryModel.user_id == current_user.id,
    ).first()
    if not category:
        raise HTTPException(status_code=400, detail="Category does not belong to current user")

    try:
        transaction.category_id = transaction_data.category_id
        transaction.amount = transaction_data.amount
        transaction.date = transaction_data.transaction_date
        transaction.description = transaction_data.description
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail={str(e)})
    db.commit()
    return transaction

@transaction_router.delete("/{id}")
def delete_transaction(id: int, db:Session = Depends(get_db),user: User = Depends(get_current_user)):
    transaction = db.query(TransactionModel).filter(TransactionModel.id == id, TransactionModel.user_id == user.id).first()
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    try:
        db.delete(transaction)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail={str(e)})
    return {"message":"Transaction deleted successfully"}

