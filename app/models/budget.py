from sqlalchemy import Column, Integer, ForeignKey, Date, Numeric, String
from app.db.base import base

class Budget(base):
    __tablename__ = "budgets"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    planned_amount = Column(Numeric(10, 2), nullable=False)

