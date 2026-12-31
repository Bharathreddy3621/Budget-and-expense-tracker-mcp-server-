import bcrypt
from dotenv import load_dotenv
from fastmcp import Context
from fastmcp.server.sessions import SessionId,get_session

from app.db.context import get_db
from app.mcp_instance import mcp
from app.models import User as UserModel
from app.schemas import User

load_dotenv()

@mcp.tool()
def register_user(user:User)->dict:
    with get_db() as db:
        existing=db.query(UserModel).filter(UserModel.email==user.email).first()
        if existing:
            raise ValueError("User already exists")

        password=bcrypt.hashpw(user.password_hash.encode("utf-8"),bcrypt.gensalt(rounds=12)).decode("utf-8")
        try:
            db.add(UserModel(name=user.name,email=user.email,password_hash=password))
            db.commit()
        except Exception:
            db.rollback()
            raise
        return {"message":"User registered successfully"}

@mcp.tool()
async def login(email:str,password:str,session_id:SessionId,ctx:Context)->dict:
    with get_db() as db:
        existing=db.query(UserModel).filter(UserModel.email==email).first()
        if not existing:
            raise ValueError("User does not exist")
        if not bcrypt.checkpw(password.encode("utf-8"),existing.password_hash.encode("utf-8")):
            raise ValueError("Incorrect password")

        session=await get_session(session_id)
        await session.set("budget_user_id",existing.id)
        return {"message":"User logged in successfully","session_id":session_id}

@mcp.tool()
async def logout_user(session_id:SessionId,ctx:Context)->dict:
    session=await get_session(session_id)
    await session.delete("budget_user_id")
    return {"message":"User logged out successfully"}
