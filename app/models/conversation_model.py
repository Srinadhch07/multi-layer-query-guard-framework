from pydantic import BaseModel, Field
from typing import List, Union, Optional, Any
from datetime import datetime

class Message(BaseModel):
    role: str
    content: Optional[Union[str, List[Any]]] = None
    image_url: Optional[str] = None  
    audio_url: Optional[str] = None   
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())

class Conversation(BaseModel):
    user_id: str
    date: str
    context: List[Message] = Field(default_factory=list)
    last_message: Optional[str] = None
    last_reply: Optional[str] = None
