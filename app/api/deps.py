from app.db import session_manager
from fastapi import Depends ,HTTPException
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordBearer
import jwt
from dotenv import load_dotenv
import os
from app.models import User as UserModel

load_dotenv()

jwt_secret_key = os.getenv("JWT_SECRET_KEY")


auth_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_db():
    db = session_manager()
    try:
        yield db
    finally:
        db.close()


def get_current_user(token:str = Depends(auth_scheme),db:Session=Depends(get_db)):
    try:
        payload = jwt.decode(token, jwt_secret_key, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception as e:
        raise HTTPException(status_code= 401, detail = str(e))
    
    user_id = payload.get("user_id")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid user")

    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=401, detail="user not found")

    return user

