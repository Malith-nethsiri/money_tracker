from datetime import datetime

from pydantic import BaseModel, ConfigDict
from uuid import UUID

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
    
