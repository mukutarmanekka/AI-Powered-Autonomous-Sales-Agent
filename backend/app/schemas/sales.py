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
    consent_to_follow_up: bool
    do_not_contact: bool
    created_at: datetime

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: int | None = None

class ChatResponse(BaseModel):
    conversation_id: int
    reply: str
    actions: list[str] = []

class QualificationEvidence(BaseModel):
    field: str
    label: str
    provided: bool
    points: int
    value: str | None = None

class QualificationOut(BaseModel):
    lead_id: int
    score: int
    status: str
    score_type: str
    evidence: list[QualificationEvidence]
    missing_information: list[str]
    recommendation: str

class FollowUpCreate(BaseModel):
    scheduled_at: datetime
    message: str = Field(min_length=1, max_length=2000)

class DemoBookingCreate(BaseModel):
    requested_for: datetime
    notes: str = Field(default="", max_length=2000)

class HumanEscalationCreate(BaseModel):
    reason: str = Field(min_length=5, max_length=2000)
    priority: str = Field(default="normal", pattern="^(low|normal|high)$")

class ConversionConfirm(BaseModel):
    confirmation_reference: str = Field(min_length=4, max_length=160)

class LostSaleCreate(BaseModel):
    reason: str = Field(min_length=5, max_length=1000)
