from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class ChatManagementBase(BaseModel):
    min_lines: int = Field(..., gt=0, description="Minimum lines required to generate a journal")
    min_words: int = Field(..., gt=0, description="Minimum words required to generate a journal")
    dairy_count: int = Field(..., gt=0, description="Jouranl count by admin")
    call_duration_minutes: int = Field(..., gt=0, description="AI call duration limit in minutes")

class ChatManagementCreate(ChatManagementBase):
    pass

class ChatManagementUpdate(BaseModel):
    min_lines: Optional[int] = Field(None, gt=0)
    min_words: Optional[int] = Field(None, gt=0)
    dairy_count: Optional[int] = Field(None, gt=0)
    call_duration_minutes: Optional[int] = Field(None, gt=0)

class ChatManagementResponse(ChatManagementBase):
    id: str
    created_at: datetime
    updated_at: datetime
