from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId


class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")
        
class UserProfile(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    name: str
    age: Optional[int] = None
    email: EmailStr
    password: Optional[str] = None
    signup_method: str = "credentials"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    firebase_uid: Optional[str] = None

    class Config:
        validate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class UserBase(BaseModel):
    full_name: Optional[str] = None
    nick_name: Optional[str] = None
    email: EmailStr
    phone_number: Optional[str] = None
    location: Optional[str] = None
    DOB: Optional[str] = None  
    bio: Optional[str] = None
    profile_photo: Optional[str] = None 

    # Verification
    otp: Optional[str] = None
    otp_expiry: Optional[datetime] = None
    is_verified: bool = False

    # Schedule Preferences
    schedule_call_time: Optional[str] = None 
    schedule_dairy_time: Optional[str] = None

    # Subscription Info
    subscription_type: Optional[str] = "Free"
    num_journals: int = 0
    num_books: int = 0

    # Status Flags
    is_blocked: bool = False
    is_active: bool = True
    is_auth: bool = False

    created_at: datetime
    updated_at: datetime


class UserResponse(UserBase):
    id: str

