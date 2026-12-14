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
    ai_events = db.query(ActionEvent).filter(ActionEvent.action_type == "ai_interaction_metrics").all()
    ai_latencies = [float(row.details.get("latency_ms", 0)) for row in ai_events if row.details.get("latency_ms") is not None]
    ai_costs = [float(row.details.get("estimated_cost_usd", 0)) for row in ai_events]
    successful = sum(1 for row in ai_events if row.details.get("status") == "success")
    signal_events = db.query(ActionEvent).filter(ActionEvent.action_type == "conversation_turn").all()
    intent_counts = {}
    objection_counts = {}
    product_counts = {}
    for event in signal_events:
        for key, target in [("intents", intent_counts), ("objections", objection_counts), ("product_interest", product_counts)]:
            for value in event.details.get(key, []):
                target[value] = target.get(value, 0) + 1
    lost_events = db.query(ActionEvent).filter(ActionEvent.action_type == "lost_sale_recorded").all()
    tool_events = db.query(ActionEvent).filter(ActionEvent.action_type == "agent_tool_execution").all()
    successful_tools = sum(1 for row in tool_events if row.details.get("status") == "success")
    verified_conversions = db.query(ActionEvent).filter(ActionEvent.action_type == "conversion_confirmed").count()
    estimated_ai_cost = round(sum(ai_costs), 8)
    lost_reasons = {}
    for event in lost_events:
        reason = event.details.get("reason", "unspecified")
        lost_reasons[reason] = lost_reasons.get(reason, 0) + 1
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
            "verified_conversions": verified_conversions,
            "ai_interactions": len(ai_events),
            "ai_failed_interactions": sum(1 for row in ai_events if row.details.get("status") == "failed"),
            "ai_success_rate": round(successful / len(ai_events), 4) if ai_events else None,
            "ai_average_latency_ms": round(sum(ai_latencies) / len(ai_latencies), 2) if ai_latencies else None,
            "ai_estimated_cost_usd": estimated_ai_cost,
            "ai_total_tokens": sum(int(row.details.get("total_tokens", 0)) for row in ai_events),
            "agent_tool_attempts": len(tool_events),
            "agent_tool_successes": successful_tools,
            "agent_tool_completion_rate": round(successful_tools / len(tool_events), 4) if tool_events else None,
            "ai_cost_per_verified_conversion_usd": round(estimated_ai_cost / verified_conversions, 8) if verified_conversions else None,
        },
        "daily_leads": [{"date": day, "count": int(daily_counts.get(day, 0))} for day in days],
        "pipeline": [{"stage": stage, "count": int(count)} for stage, count in sorted(status_counts.items())],
        "customer_intents": [{"intent": key, "count": value} for key, value in sorted(intent_counts.items(), key=lambda item: item[1], reverse=True)],
        "objections": [{"objection": key, "count": value} for key, value in sorted(objection_counts.items(), key=lambda item: item[1], reverse=True)],
        "product_demand": [{"product": key, "count": value} for key, value in sorted(product_counts.items(), key=lambda item: item[1], reverse=True)],
        "lost_sales": {"count": len(lost_events), "reasons": [{"reason": key, "count": value} for key, value in sorted(lost_reasons.items(), key=lambda item: item[1], reverse=True)]},
    }
