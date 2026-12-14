from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models import Lead, Conversation, Message
from app.schemas.sales import LeadCreate, LeadOut, ChatRequest, ChatResponse
from app.services.catalog import PRODUCTS
from app.agent.sales_agent import generate_reply

router = APIRouter()

@router.get("/products")
def get_products():
    return PRODUCTS

@router.get("/leads", response_model=list[LeadOut])
def list_leads(db: Session = Depends(get_db)):
    return db.query(Lead).order_by(Lead.created_at.desc()).all()

@router.post("/leads", response_model=LeadOut, status_code=201)
def create_lead(payload: LeadCreate, db: Session = Depends(get_db)):
    lead = Lead(**payload.model_dump())
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead

@router.post("/leads/{lead_id}/opt-out", response_model=LeadOut)
def opt_out(lead_id: int, db: Session = Depends(get_db)):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    lead.do_not_contact = True
    lead.consent_to_follow_up = False
    for followup in lead.followups:
        if followup.status == "scheduled": followup.status = "cancelled"
    db.commit(); db.refresh(lead)
    return lead

@router.post("/leads/{lead_id}/chat", response_model=ChatResponse)
def chat(lead_id: int, payload: ChatRequest, db: Session = Depends(get_db)):
    lead = db.get(Lead, lead_id)
    if not lead: raise HTTPException(status_code=404, detail="Lead not found")
    conversation = db.get(Conversation, payload.conversation_id) if payload.conversation_id else None
    if conversation and conversation.lead_id != lead_id: raise HTTPException(status_code=400, detail="Conversation does not belong to this lead")
    if not conversation:
        conversation = Conversation(lead_id=lead_id); db.add(conversation); db.flush()
    history = [{"role": m.role, "content": m.content} for m in conversation.messages]
    reply = generate_reply(history, payload.message)
    conversation.messages.append(Message(role="user", content=payload.message))
    conversation.messages.append(Message(role="assistant", content=reply))
    actions = []
    lowered = payload.message.lower()
    if any(x in lowered for x in ["stop", "unsubscribe", "don't contact", "do not contact"]):
        lead.do_not_contact = True; lead.consent_to_follow_up = False
        for followup in lead.followups:
            if followup.status == "scheduled": followup.status = "cancelled"
        actions.append("opt_out_recorded")
    db.commit()
    return ChatResponse(conversation_id=conversation.id, reply=reply, actions=actions)
