from datetime import datetime, timezone
from app.db.session import SessionLocal
from app.models import FollowUp, Lead, ActionEvent

def process_due_followups():
    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc)
        due = db.query(FollowUp).filter(FollowUp.status == "scheduled", FollowUp.scheduled_at <= now).all()
        for item in due:
            lead = db.get(Lead, item.lead_id)
            if not lead or lead.do_not_contact or not lead.consent_to_follow_up:
                item.status = "cancelled"
                action = "followup_cancelled"
                details = {"followup_id": item.id, "reason": "consent_missing_or_opted_out"}
            else:
                item.status = "due"
                action = "followup_became_due"
                details = {"followup_id": item.id, "channel": "in_app", "external_message_sent": False}
            db.add(ActionEvent(lead_id=item.lead_id, action_type=action, status="completed", details=details))
        if due:
            db.commit()
        return len(due)
    finally:
        db.close()
