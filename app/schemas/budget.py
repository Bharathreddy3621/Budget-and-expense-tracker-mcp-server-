from decimal import Decimal
from pydantic import BaseModel, Field

class Budget(BaseModel):
    id: int | None = None
    user_id:int=0
    category_id: int
    year: int = Field(gt=0)
    month: int = Field(ge=1, le=12)
    planned_amount: Decimal = Field(ge=0)