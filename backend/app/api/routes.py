from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, File, UploadFile
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models import Lead, Conversation, Message, ActionEvent, FollowUp, DemoBooking, HumanEscalation, ManagementReport
from app.schemas.sales import LeadCreate, LeadOut, ChatRequest, ChatResponse, QualificationOut, FollowUpCreate, DemoBookingCreate, HumanEscalationCreate, ConversionConfirm, LostSaleCreate
from app.services.catalog import PRODUCTS, CATALOG_SOURCE
from app.services.qualification import qualify_lead
from app.services.knowledge_base import search_products
from app.services.analytics import build_sales_summary
from app.services.lead_import import parse_leads_csv
from app.services.management_reports import persist_daily_report
from app.services.sales_signals import classify_sales_signals
from app.agent.orchestrator import run_agent

router = APIRouter()

def get_lead_or_404(lead_id: int, db: Session):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead

def require_future_aware_datetime(value: datetime, label: str):
    if value.tzinfo is None or value.utcoffset() is None:
        raise HTTPException(status_code=400, detail=f"{label} must include a timezone")
    if value.astimezone(timezone.utc) <= datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail=f"{label} must be in the future")

@router.get("/products")
def get_products():
    return {"source": CATALOG_SOURCE, "plans": PRODUCTS}

@router.get("/knowledge/search")
def search_knowledge(q: str = Query(min_length=2), top_k: int = Query(default=3, ge=1, le=5)):
    return {"query": q, "results": search_products(q, top_k)}

@router.get("/analytics/summary")
def analytics_summary(db: Session = Depends(get_db)):
    return build_sales_summary(db)

@router.get("/reports/latest")
def latest_management_report(db: Session = Depends(get_db)):
    latest = db.query(ManagementReport).order_by(ManagementReport.report_date.desc()).first()
    if not latest:
        return persist_daily_report(db)
    return {"id": latest.id, **latest.report}

@router.post("/reports/generate")
def generate_management_report(db: Session = Depends(get_db)):
    return persist_daily_report(db)

@router.get("/reports")
def list_management_reports(limit: int = Query(default=7, ge=1, le=30), db: Session = Depends(get_db)):
    rows = db.query(ManagementReport).order_by(ManagementReport.report_date.desc()).limit(limit).all()
    return [{"id": row.id, "report_date": row.report_date, "generated_at": row.generated_at, "report": row.report} for row in rows]

@router.get("/followups/due")
def list_due_followups(db: Session = Depends(get_db)):
    rows = db.query(FollowUp).filter(FollowUp.status == "due").order_by(FollowUp.scheduled_at.asc()).all()
    return [{"id": row.id, "lead_id": row.lead_id, "lead_name": db.get(Lead, row.lead_id).name if db.get(Lead, row.lead_id) else "Unknown", "scheduled_at": row.scheduled_at, "channel": row.channel, "message": row.message, "status": row.status} for row in rows]

@router.get("/leads", response_model=list[LeadOut])
def list_leads(db: Session = Depends(get_db)):
    return db.query(Lead).order_by(Lead.created_at.desc()).all()

@router.post("/leads", response_model=LeadOut, status_code=201)
def create_lead(payload: LeadCreate, db: Session = Depends(get_db)):
    lead = Lead(**payload.model_dump())
    db.add(lead)
    db.flush()
    db.add(ActionEvent(lead_id=lead.id, action_type="lead_created", status="completed", details={"company": lead.company, "consent_to_follow_up": lead.consent_to_follow_up}))
    db.commit()
    db.refresh(lead)
    return lead

@router.post("/leads/import")
async def import_leads(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Upload a .csv file.")
    raw = await file.read(2 * 1024 * 1024 + 1)
    if len(raw) > 2 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="CSV exceeds the 2 MB import limit.")
    try:
        content = raw.decode("utf-8-sig")
        rows, errors = parse_leads_csv(content)
    except (UnicodeDecodeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    imported = 0
    skipped = 0
    for item in rows:
        if db.query(Lead).filter(Lead.email == item["email"]).first():
            skipped += 1
            errors.append(f"Duplicate email skipped: {item['email']}")
            continue
        lead = Lead(**item)
        db.add(lead)
        db.flush()
        db.add(ActionEvent(lead_id=lead.id, action_type="lead_imported", status="completed", details={"source": "csv_import", "consent_to_follow_up": lead.consent_to_follow_up}))
        imported += 1
    db.commit()
    return {"imported": imported, "skipped": skipped, "errors": errors, "message": f"Imported {imported} leads; skipped {skipped} duplicates."}

@router.post("/leads/{lead_id}/qualify", response_model=QualificationOut)
def qualify(lead_id: int, db: Session = Depends(get_db)):
    lead = get_lead_or_404(lead_id, db)
    result = qualify_lead(lead)
    lead.score = result["score"]
    lead.status = result["status"]
    db.add(ActionEvent(lead_id=lead.id, action_type="lead_qualified", status="completed", details={"score": result["score"], "status": result["status"], "score_type": result["score_type"], "missing_information": result["missing_information"]}))
    db.commit()
    return result

@router.post("/leads/{lead_id}/conversion")
def confirm_conversion(lead_id: int, payload: ConversionConfirm, db: Session = Depends(get_db)):
    lead = get_lead_or_404(lead_id, db)
    lead.status = "converted"
    db.add(ActionEvent(lead_id=lead.id, action_type="conversion_confirmed", status="completed", details={"source": "human_confirmed", "confirmation_reference": payload.confirmation_reference}))
    db.commit()
    return {"lead_id": lead.id, "status": "converted", "verified": True, "source": "human_confirmed"}

@router.post("/leads/{lead_id}/lost-sale")
def record_lost_sale(lead_id: int, payload: LostSaleCreate, db: Session = Depends(get_db)):
    lead = get_lead_or_404(lead_id, db)
    if lead.do_not_contact:
        raise HTTPException(status_code=409, detail="An opted-out lead cannot be moved into an active sales disposition.")
    lead.status = "lost"
    db.add(ActionEvent(lead_id=lead.id, action_type="lost_sale_recorded", status="completed", details={"reason": payload.reason, "source": "human_sales_disposition"}))
    db.commit()
    return {"lead_id": lead.id, "status": "lost", "reason": payload.reason}

@router.get("/leads/{lead_id}/events")
def list_lead_events(lead_id: int, db: Session = Depends(get_db)):
    get_lead_or_404(lead_id, db)
    events = db.query(ActionEvent).filter(ActionEvent.lead_id == lead_id).order_by(ActionEvent.created_at.desc()).all()
    return [{"id": event.id, "action_type": event.action_type, "status": event.status, "details": event.details, "created_at": event.created_at} for event in events]

@router.post("/leads/{lead_id}/followups")
def schedule_followup(lead_id: int, payload: FollowUpCreate, db: Session = Depends(get_db)):
    lead = get_lead_or_404(lead_id, db)
    if lead.do_not_contact or not lead.consent_to_follow_up:
        raise HTTPException(status_code=409, detail="Follow-up requires explicit consent and an active contact status")
    require_future_aware_datetime(payload.scheduled_at, "scheduled_at")
    followup = FollowUp(lead_id=lead.id, scheduled_at=payload.scheduled_at, channel="in_app", message=payload.message, status="scheduled")
    db.add(followup)
    db.flush()
    db.add(ActionEvent(lead_id=lead.id, action_type="followup_scheduled", status="completed", details={"followup_id": followup.id, "scheduled_at": payload.scheduled_at.isoformat(), "channel": "in_app"}))
    db.commit()
    return {"id": followup.id, "lead_id": lead.id, "scheduled_at": followup.scheduled_at, "channel": followup.channel, "status": followup.status, "message": followup.message}

@router.get("/leads/{lead_id}/followups")
def list_followups(lead_id: int, db: Session = Depends(get_db)):
    get_lead_or_404(lead_id, db)
    rows = db.query(FollowUp).filter(FollowUp.lead_id == lead_id).order_by(FollowUp.scheduled_at.asc()).all()
    return [{"id": row.id, "scheduled_at": row.scheduled_at, "channel": row.channel, "message": row.message, "status": row.status} for row in rows]

@router.post("/leads/{lead_id}/demo-bookings")
def request_demo_booking(lead_id: int, payload: DemoBookingCreate, db: Session = Depends(get_db)):
    lead = get_lead_or_404(lead_id, db)
    require_future_aware_datetime(payload.requested_for, "requested_for")
    booking = DemoBooking(lead_id=lead.id, requested_for=payload.requested_for, status="requested", notes=payload.notes)
    db.add(booking)
    db.flush()
    db.add(ActionEvent(lead_id=lead.id, action_type="demo_booking_requested", status="completed", details={"booking_id": booking.id, "requested_for": payload.requested_for.isoformat(), "confirmation": "pending_human_confirmation"}))
    db.commit()
    return {"id": booking.id, "lead_id": lead.id, "requested_for": booking.requested_for, "status": booking.status, "message": "Demo request recorded; a human representative must confirm availability. No calendar event has been created."}

@router.get("/leads/{lead_id}/demo-bookings")
def list_demo_bookings(lead_id: int, db: Session = Depends(get_db)):
    get_lead_or_404(lead_id, db)
    rows = db.query(DemoBooking).filter(DemoBooking.lead_id == lead_id).order_by(DemoBooking.created_at.desc()).all()
    return [{"id": row.id, "requested_for": row.requested_for, "status": row.status, "notes": row.notes} for row in rows]

@router.post("/leads/{lead_id}/escalations")
def create_escalation(lead_id: int, payload: HumanEscalationCreate, db: Session = Depends(get_db)):
    lead = get_lead_or_404(lead_id, db)
    escalation = HumanEscalation(lead_id=lead.id, reason=payload.reason, priority=payload.priority, status="open")
    db.add(escalation)
    db.flush()
    db.add(ActionEvent(lead_id=lead.id, action_type="human_escalation_created", status="completed", details={"escalation_id": escalation.id, "priority": escalation.priority, "reason": escalation.reason}))
    db.commit()
    return {"id": escalation.id, "lead_id": lead.id, "reason": escalation.reason, "priority": escalation.priority, "status": escalation.status, "message": "Escalation recorded in the local sales queue; no external notification was sent."}

@router.get("/leads/{lead_id}/escalations")
def list_escalations(lead_id: int, db: Session = Depends(get_db)):
    get_lead_or_404(lead_id, db)
    rows = db.query(HumanEscalation).filter(HumanEscalation.lead_id == lead_id).order_by(HumanEscalation.created_at.desc()).all()
    return [{"id": row.id, "reason": row.reason, "priority": row.priority, "status": row.status, "created_at": row.created_at} for row in rows]

@router.post("/leads/{lead_id}/opt-out", response_model=LeadOut)
def opt_out(lead_id: int, db: Session = Depends(get_db)):
    lead = get_lead_or_404(lead_id, db)
    lead.do_not_contact = True
    lead.consent_to_follow_up = False
    lead.status = "do_not_contact"
    cancelled = 0
    for followup in lead.followups:
        if followup.status == "scheduled":
            followup.status = "cancelled"
            cancelled += 1
    db.add(ActionEvent(lead_id=lead.id, action_type="opt_out_recorded", status="completed", details={"cancelled_followups": cancelled}))
    db.commit()
    db.refresh(lead)
    return lead

@router.post("/leads/{lead_id}/chat", response_model=ChatResponse)
def chat(lead_id: int, payload: ChatRequest, db: Session = Depends(get_db)):
    lead = get_lead_or_404(lead_id, db)
    conversation = db.get(Conversation, payload.conversation_id) if payload.conversation_id else None
    if conversation and conversation.lead_id != lead_id:
        raise HTTPException(status_code=400, detail="Conversation does not belong to this lead")
    if not conversation:
        conversation = Conversation(lead_id=lead_id)
        db.add(conversation)
        db.flush()
    history = [{"role": m.role, "content": m.content} for m in conversation.messages]
    reply, agent_actions = run_agent(history, payload.message, lead, db)
    conversation.messages.append(Message(role="user", content=payload.message))
    conversation.messages.append(Message(role="assistant", content=reply))
    actions = list(agent_actions)
    lowered = payload.message.lower()
    if not lead.do_not_contact and any(x in lowered for x in ["stop", "unsubscribe", "don't contact", "do not contact"]):
        lead.do_not_contact = True
        lead.consent_to_follow_up = False
        lead.status = "do_not_contact"
        cancelled = 0
        for followup in lead.followups:
            if followup.status == "scheduled":
                followup.status = "cancelled"
                cancelled += 1
        actions.append("opt_out_recorded")
        db.add(ActionEvent(lead_id=lead.id, action_type="opt_out_recorded", status="completed", details={"source": "chat", "cancelled_followups": cancelled}))
    signals = classify_sales_signals(payload.message)
    db.add(ActionEvent(lead_id=lead.id, action_type="conversation_turn", status="completed", details={"conversation_id": conversation.id, "assistant_reply_stored": True, "actions": actions, **signals}))
    db.commit()
    return ChatResponse(conversation_id=conversation.id, reply=reply, actions=actions)
