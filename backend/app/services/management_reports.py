from datetime import datetime, timedelta, timezone
from collections import Counter
from math import ceil
from app.core.config import settings
from sqlalchemy.orm import Session
from app.models import Lead, Conversation, Message, ActionEvent, ManagementReport
from app.services.analytics import build_sales_summary

def build_management_report(db: Session, report_date=None):
    now = datetime.now(timezone.utc)
    day = report_date or now.date()
    start = datetime.combine(day, datetime.min.time(), tzinfo=timezone.utc)
    end = start + timedelta(days=1)
    summary = build_sales_summary(db)
    events = db.query(ActionEvent).filter(ActionEvent.created_at >= start, ActionEvent.created_at < end).all()
    ai_events = [event for event in events if event.action_type == "ai_interaction_metrics"]
    latencies = [float(event.details.get("latency_ms", 0)) for event in ai_events if event.details.get("latency_ms") is not None]
    costs = [float(event.details.get("estimated_cost_usd", 0)) for event in ai_events]
    prompt_tokens = sum(int(event.details.get("prompt_tokens", 0)) for event in ai_events)
    completion_tokens = sum(int(event.details.get("completion_tokens", 0)) for event in ai_events)
    successful = sum(1 for event in ai_events if event.details.get("status") == "success")
    failed = sum(1 for event in ai_events if event.details.get("status") == "failed")
    tool_events = Counter(event.action_type for event in events)
    lead_rows = db.query(Lead).order_by(Lead.created_at.desc()).limit(20).all()
    lead_summaries = []
    for lead in lead_rows:
        conversations = db.query(Conversation).filter(Conversation.lead_id == lead.id).order_by(Conversation.created_at.desc()).all()
        latest = conversations[0] if conversations else None
        last_message = db.query(Message).filter(Message.conversation_id == latest.id).order_by(Message.created_at.desc()).first() if latest else None
        lead_summaries.append({
            "lead_id": lead.id, "name": lead.name, "company": lead.company,
            "disposition": lead.status, "qualification_score": lead.score,
            "consent_to_follow_up": lead.consent_to_follow_up,
            "do_not_contact": lead.do_not_contact,
            "latest_interaction": last_message.content[:350] if last_message else None,
        })
    recommendations = []
    metrics = summary["metrics"]
    if metrics["new_leads"] + metrics["nurturing_leads"]:
        recommendations.append("Prioritise discovery on new and nurturing leads; collect missing company, team size, budget, need and timeline.")
    if metrics["open_escalations"]:
        recommendations.append("Review open human escalations and assign an owner before the next sales cycle.")
    if metrics["followups_due"]:
        recommendations.append("Review due in-app follow-ups; only contact leads with valid recorded consent.")
    if failed:
        recommendations.append("Inspect failed AI interactions and confirm provider availability before relying on automated conversations.")
    if not recommendations:
        recommendations.append("Maintain current response quality and review lead progression and conversion evidence.")
    report = {
        "report_date": day.isoformat(),
        "generated_at": now.isoformat(),
        "delivery_channel": "in_app_management_dashboard",
        "business_summary": summary,
        "ai_performance": {
            "provider": "deepseek", "model": settings.deepseek_model,
            "interactions": len(ai_events), "successful_interactions": successful,
            "failed_interactions": failed,
            "success_rate": round(successful / len(ai_events), 4) if ai_events else None,
            "average_latency_ms": round(sum(latencies) / len(latencies), 2) if latencies else None,
            "p95_latency_ms": sorted(latencies)[max(0, ceil(len(latencies) * 0.95) - 1)] if latencies else None,
            "prompt_tokens": prompt_tokens, "completion_tokens": completion_tokens,
            "estimated_cost_usd": round(sum(costs), 8),
            "cost_per_verified_conversion_usd": summary["metrics"]["ai_cost_per_verified_conversion_usd"],
            "agent_tool_attempts": summary["metrics"]["agent_tool_attempts"],
            "agent_tool_completion_rate": summary["metrics"]["agent_tool_completion_rate"],
            "cost_basis": "Estimated from DeepSeek Flash published token rates and recorded cache-hit tokens; not an invoice.",
        },
        "activity": dict(tool_events),
        "lead_summaries": lead_summaries,
        "recommendations": recommendations,
        "limitations": ["Lead summaries are latest-message extracts, not LLM-generated summaries.", "Intent, objection and product-interest signals use keyword rules and may contain false positives or miss paraphrases.", "Cost estimates do not replace provider billing records."],
    }
    return report

def persist_daily_report(db: Session, report_date=None):
    report = build_management_report(db, report_date)
    existing = db.query(ManagementReport).filter(ManagementReport.report_date == report["report_date"]).first()
    if existing:
        existing.report = report
        existing.generated_at = datetime.now(timezone.utc)
    else:
        existing = ManagementReport(report_date=report["report_date"], report=report)
        db.add(existing)
    db.commit()
    db.refresh(existing)
    return {"id": existing.id, **existing.report}

def generate_scheduled_daily_report():
    from app.db.session import SessionLocal
    db = SessionLocal()
    try:
        return persist_daily_report(db)
    finally:
        db.close()
