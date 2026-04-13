from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class TransactionBase(BaseModel):
    user_id: str
    order_id: str
    payment_id: Optional[str] = None
    signature: Optional[str] = None
    package_id: str
    amount: float
    currency: str = "INR"
    status: str = "created"  # created, paid, failed
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
