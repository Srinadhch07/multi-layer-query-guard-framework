from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ReportFilter(BaseModel):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    package_id: Optional[str] = None
    location: Optional[str] = None
