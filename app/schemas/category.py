from pydantic import BaseModel, Field

class Category(BaseModel):
    id: int | None = None
    user_id:int=0
    name: str