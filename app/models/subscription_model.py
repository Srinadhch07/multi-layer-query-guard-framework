
from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime


# Admin models
class SubscriptionBase(BaseModel):
    package_name: str = Field(..., example="Premium Plan")
    price: float = Field(..., example=499.0)
    validity_days: int = Field(..., example=30)
    call_duration_minutes: int = Field(..., example=15)
    create_book_enable: bool = Field(..., example=True)
    book_count: Optional[int] = Field(None)
    theme_count: Optional[int] = Field(None)
    cover_count: Optional[int] = Field(None)



class SubscriptionCreate(SubscriptionBase):
    pass

class SubscriptionUpdate(BaseModel):
    package_name: Optional[str] = Field(None)
    price: Optional[float] = Field(None)
    validity_days: Optional[int] = Field(None)
    call_duration_minutes: Optional[int] = Field(None)
    create_book_enable: Optional[bool] = Field(None)
    book_count: Optional[int] = Field(None)
    theme_count: Optional[int] = Field(None)
    cover_count: Optional[int] = Field(None)
    is_active: Optional[bool] = Field(None)
    
class SubscriptionResponse(SubscriptionBase):
    id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

# user models

class SubscriptionPackage(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    package_name: str
    price: float
    validity_days: int
    call_duration_minutes: Optional[int]
    create_book_enable: bool
    is_active: bool
    book_count: Optional[int] = Field(None)
    theme_count: Optional[int] = Field(None)
    cover_count: Optional[int] = Field(None)
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True
        validate_by_name = True
        
class UserSubscription(BaseModel):
    package_id: str
    package_name: str
    price: float
    activated_at: datetime
    expires_at: datetime
    status: str = "active"

class TransactionModel(BaseModel):
    payment_id: str
    user_id: str
    package_id: str
    amount: float
    status: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    raw_data: Optional[Any] = None

