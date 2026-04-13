from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class NotificationBase(BaseModel):
    title: str
    message: str
    target_audience: str = Field(..., description="all | city | package")
    target_value: Optional[str] = None
    schedule_time: Optional[datetime] = None
    icon: Optional[str] = None

class NotificationCreate(NotificationBase):
    pass

class NotificationUpdate(BaseModel):
    title: Optional[str] = None
    message: Optional[str] = None
    target_audience: Optional[str] = None
    target_value: Optional[str] = None
    schedule_time: Optional[datetime] = None
    status: Optional[str] = None

class NotificationResponse(NotificationBase):
    id: str
    status: str
    created_at: datetime