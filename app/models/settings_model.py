from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from app.config.config import ist_time

class SupportSettingsBase(BaseModel):
    support_email: EmailStr
    support_phone: str
    razor_key_id: Optional[str] = None
    razorpay_secret_key: Optional[str] = None

class SupportSettingsCreate(SupportSettingsBase):
    pass

class SupportSettingsUpdate(BaseModel):
    support_email: Optional[str] = None
    support_phone: Optional[str] = None
    razor_key_id: Optional[str] = None
    razorpay_secret_key: Optional[str] = None
    updated_at: datetime = Field(default_factory=ist_time)

class DairySchedule(BaseModel):
    start_dairy_time: str
    end_dairy_time: str
