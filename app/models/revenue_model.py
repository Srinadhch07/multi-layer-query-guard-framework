from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class RevenueFilter(BaseModel):
    filter_type: Optional[str] = Field(None, description="daily, monthly, yearly, or custom")
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
