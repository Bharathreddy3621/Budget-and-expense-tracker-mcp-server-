from fastmcp import Context

from app.db.context import get_db
from app.mcp_instance import mcp
from app.models import Category as CategoryModel
from app.schemas import Category
from app.tools.helpers import get_user_id,model_dict

@mcp.tool()
async def create_category(category:Category,ctx:Context)->dict:
    category.user_id=await get_user_id(ctx)
    with get_db() as db:
        try:
            db.add(CategoryModel(**category.model_dump(exclude={"id"})))
            db.commit()
        except Exception:
            db.rollback()
            raise
        return {"message":"Category created successfully"}

@mcp.tool()
async def get_categories(ctx:Context)->list[dict]:
    user_id=await get_user_id(ctx)
    with get_db() as db:
        categories=db.query(CategoryModel).filter(CategoryModel.user_id==user_id).all()
        return [model_dict(category) for category in categories]

@mcp.tool()
async def get_category(id:int,ctx:Context)->dict:
    user_id=await get_user_id(ctx)
    with get_db() as db:
        category=db.query(CategoryModel).filter(CategoryModel.id==id,CategoryModel.user_id==user_id).first()
        if not category:
            raise ValueError("Category not found")
        return model_dict(category)
