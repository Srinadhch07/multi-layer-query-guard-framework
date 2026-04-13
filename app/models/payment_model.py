from pydantic import BaseModel
from typing import Optional

class PaymentSettings(BaseModel):
    razorpay_key_id: str
    razorpay_secret_key: str
    description: Optional[str] = None
