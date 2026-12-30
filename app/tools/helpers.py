from fastmcp import Context

def model_dict(model):
    return {column.name:getattr(model,column.name) for column in model.__table__.columns}

async def get_user_id(ctx:Context)->int:
    user_id=await ctx.get_state("budget_user_id")
    if not user_id:
        raise RuntimeError("Login first with the login tool")
    return user_id
