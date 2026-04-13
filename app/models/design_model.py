from pydantic import BaseModel, Field
from typing import Optional

class DesignBase(BaseModel):
    name: str = Field(..., example="Calm Sunset")
    package_name: str = Field(..., example="premium")
    category: str = Field(..., example="cover")  # "cover" or "theme"

class DesignCreate(DesignBase):
    pass

class DesignResponse(DesignBase):
    id: str
    image_path: str
