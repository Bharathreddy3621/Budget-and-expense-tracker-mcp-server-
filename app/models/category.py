from sqlalchemy import Column, Integer, ForeignKey, Date, Numeric, String
from app.db.base import base

class Category(base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)