from fastapi import APIRouter,Depends,HTTPException
from app.schemas import Category
from app.models import Category as BudgetModel
from sqlalchemy.orm import Session
from app.api import get_db, get_current_user
from app.schemas import User

category_router  = APIRouter()

@category_router.post("/create")
def create_category(category: Category, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    category.user_id = current_user.id

    try:
        db.add(BudgetModel(**category.model_dump(exclude={"id"})))
        db.commit() 
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500,detail={str(e)})

    return {"message":"Category created successfully"}

@category_router.get("/list")
def get_categories(db:Session = Depends(get_db),user: User = Depends(get_current_user)):
    categories = db.query(BudgetModel).filter(BudgetModel.user_id == user.id).all()
    return categories   

@category_router.get("/{id}")
def get_category(id: int, db:Session = Depends(get_db),user: User = Depends(get_current_user)):
    category = db.query(BudgetModel).filter(BudgetModel.id == id, BudgetModel.user_id == user.id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category



