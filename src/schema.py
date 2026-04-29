from datetime import datetime
from pydantic import BaseModel, ConfigDict
from uuid import UUID
from fastapi_users import schemas

class Accountcreate(BaseModel):
    name: str
    balance: int

class Accountread(Accountcreate):
    id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class Money(BaseModel):
    transactional_amount: int
    title: str
    
class UserRead(schemas.BaseUser[UUID]):
    username: str
    
class UserCreate(schemas.BaseUserCreate):
    username: str
    

class UserUpdate(schemas.BaseUserUpdate):
    username: str | None = None
    

