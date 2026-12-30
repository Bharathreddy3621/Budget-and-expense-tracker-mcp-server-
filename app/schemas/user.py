from pydantic import BaseModel, EmailStr, Field

class User(BaseModel):
    id: int | None = None
    name: str
    email: EmailStr
    password_hash: str