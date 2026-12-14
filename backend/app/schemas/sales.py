from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class LeadCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    email: str = Field(min_length=3, max_length=255)
    company: str = ""
    team_size: str = ""
    budget: str = ""
    need: str = ""
    timeline: str = ""
    consent_to_follow_up: bool = False

class LeadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    company: str
    status: str
    score: int
    do_not_contact: bool
    created_at: datetime

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: int | None = None

class ChatResponse(BaseModel):
    conversation_id: int
    reply: str
    actions: list[str] = []
