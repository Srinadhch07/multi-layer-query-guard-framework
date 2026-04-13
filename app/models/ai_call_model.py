from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class AICallCreate(BaseModel):
    scheduled_time: datetime
    note: Optional[str] = None


class AICallInDB(BaseModel):
    id: str
    user_id: str
    scheduled_time: datetime
    status: str
    note: Optional[str] = None
    created_at: datetime
    updated_at: datetime
