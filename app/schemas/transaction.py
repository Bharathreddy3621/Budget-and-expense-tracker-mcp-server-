from decimal import Decimal
from datetime import date
from pydantic import BaseModel, Field

class Transaction(BaseModel):
    id: int | None = None
    user_id:int=0
    category_id: int
    amount: Decimal = Field(ge=0)
    transaction_date: date
    description: str | None = Field(default=None)
