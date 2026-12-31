from fastmcp.server.sessions import get_session

def model_dict(model):
    return {column.name:getattr(model,column.name) for column in model.__table__.columns}

async def get_user_id(session_id:str)->int:
    session=await get_session(session_id)
    user_id=await session.get("budget_user_id")
    if not user_id:
        raise RuntimeError("Login first with the login tool")
    return user_id
