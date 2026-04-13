from pydantic import BaseModel, Field
from typing import Optional

class GoogleLoginRequest(BaseModel):
    token: str
    email: Optional[str] = None
    name: Optional[str] = None
    fcm_token: Optional[str] = None
    platform: Optional[str] = None

class AppleLoginRequest(BaseModel):
    token: str
    email: Optional[str] = None
    name: Optional[str] = None
    fcm_token: Optional[str] = None
    platform: Optional[str] = None

