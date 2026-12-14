from datetime import datetime, timedelta, timezone
import pandas as pd
from sqlalchemy.orm import Session
from app.models import Lead, DemoBooking, FollowUp, HumanEscalation, ActionEvent

def build_sales_summary(db: Session):
    lead_rows = db.query(Lead).all()
    lead_frame = pd.DataFrame([{"id": row.id, "status": row.status, "created_at": row.created_at} for row in lead_rows])
    status_counts = lead_frame["status"].value_counts().to_dict() if not lead_frame.empty else {}
    now = datetime.now(timezone.utc)
    days = [(now.date() - timedelta(days=offset)).isoformat() for offset in range(6, -1, -1)]
    if lead_frame.empty:
        daily_counts = {}
    else:
        dates = pd.to_datetime(lead_frame["created_at"], utc=True).dt.strftime("%Y-%m-%d")
        daily_counts = dates.value_counts().to_dict()
    followup_rows = db.query(FollowUp.status).all()
    followup_counts = pd.Series([row[0] for row in followup_rows]).value_counts().to_dict() if followup_rows else {}
    return {
        "generated_at": now.isoformat(),
        "source": "PostgreSQL records aggregated with Pandas",
        "metrics": {
            "total_leads": len(lead_rows),
            "qualified_leads": int(status_counts.get("qualified", 0)),
            "nurturing_leads": int(status_counts.get("nurturing", 0)),
            "new_leads": int(status_counts.get("new", 0)),
            "opted_out_leads": int(status_counts.get("do_not_contact", 0)),
            "demo_requests": db.query(DemoBooking).filter(DemoBooking.status == "requested").count(),
            "followups_scheduled": int(followup_counts.get("scheduled", 0)),
            "followups_due": int(followup_counts.get("due", 0)),
            "followups_cancelled": int(followup_counts.get("cancelled", 0)),
            "open_escalations": db.query(HumanEscalation).filter(HumanEscalation.status == "open").count(),
            "verified_conversions": db.query(ActionEvent).filter(ActionEvent.action_type == "conversion_confirmed").count(),
        },
        "daily_leads": [{"date": day, "count": int(daily_counts.get(day, 0))} for day in days],
        "pipeline": [{"stage": stage, "count": int(count)} for stage, count in sorted(status_counts.items())],
    }
