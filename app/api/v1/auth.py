from fastapi import APIRouter,Depends,HTTPException
from app.schemas import User
from app.models import User as UserModel
from sqlalchemy.orm import Session
import bcrypt
from app.api import get_db
from fastapi.security import OAuth2PasswordRequestForm
import jwt
from dotenv import load_dotenv
import os

load_dotenv()

jwt_secret_key = os.getenv("JWT_SECRET_KEY")

auth_router  = APIRouter()

@auth_router.post("/register")
def register_user(user:User,db:Session = Depends(get_db)):

    existing_user = db.query(UserModel).filter(user.email == UserModel.email).first()
    
    if existing_user:
        raise HTTPException(status_code=400,detail="User already exists")
    
    try:
        user.password_hash = bcrypt.hashpw(user.password_hash.encode("utf-8"),bcrypt.gensalt(rounds=12)).decode("utf-8")
        db.add(UserModel(**user.model_dump()))
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500,detail="error while registering user")
    
    return {"message":"User registered successfully"}


@auth_router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(),db: Session = Depends(get_db)):
    existing_user = db.query(UserModel).filter(form_data.username == UserModel.email).first()

    if not existing_user:
        raise HTTPException(status_code=400,detail="User does not exist")

    check = bcrypt.checkpw(form_data.password.encode("utf-8"),existing_user.password_hash.encode("utf-8"))

    if not check:
        raise HTTPException(status_code=400,detail="Incorrect password")

    token = jwt.encode({"user_id":existing_user.id}, jwt_secret_key, algorithm="HS256")

    return {"message":"User logged in successfully", "token": token}


@auth_router.post("/logout")
def logout_user():
    return {"message":"User logged out successfully"}