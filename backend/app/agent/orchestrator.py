import json
import time
from datetime import datetime, timezone
from openai import OpenAI
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models import Lead, FollowUp, DemoBooking, HumanEscalation, ActionEvent
from app.services.catalog import PRODUCTS, CATALOG_SOURCE
from app.services.qualification import qualify_lead
from app.services.knowledge_base import search_products
from app.agent.sales_agent import SYSTEM_PROMPT, fallback_reply

TOOLS = [
    {"type": "function", "function": {"name": "get_zoho_crm_plans", "description": "Retrieve official-source Zoho CRM India plan details and prices.", "parameters": {"type": "object", "properties": {}, "additionalProperties": False}}},
    {"type": "function", "function": {"name": "search_product_knowledge", "description": "Search the Zoho CRM product knowledge base for relevant plan details.", "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"], "additionalProperties": False}}},
    {"type": "function", "function": {"name": "qualify_current_lead", "description": "Calculate and persist this lead's discovery-completeness score.", "parameters": {"type": "object", "properties": {}, "additionalProperties": False}}},
    {"type": "function", "function": {"name": "schedule_in_app_followup", "description": "Schedule an in-app follow-up only. Requires explicit consent. No email or SMS is sent.", "parameters": {"type": "object", "properties": {"scheduled_at": {"type": "string", "description": "Future ISO-8601 datetime including timezone."}, "message": {"type": "string"}}, "required": ["scheduled_at", "message"], "additionalProperties": False}}},
    {"type": "function", "function": {"name": "request_demo", "description": "Record a demo request pending human confirmation. Do not claim a calendar booking is confirmed.", "parameters": {"type": "object", "properties": {"requested_for": {"type": "string", "description": "Future ISO-8601 datetime including timezone."}, "notes": {"type": "string"}}, "required": ["requested_for"], "additionalProperties": False}}},
    {"type": "function", "function": {"name": "escalate_to_human", "description": "Create a local sales-team escalation record; no external notification is sent.", "parameters": {"type": "object", "properties": {"reason": {"type": "string"}, "priority": {"type": "string", "enum": ["low", "normal", "high"]}}, "required": ["reason"], "additionalProperties": False}}},
    {"type": "function", "function": {"name": "record_opt_out", "description": "Record that this lead does not want further contact and cancel scheduled follow-ups.", "parameters": {"type": "object", "properties": {}, "additionalProperties": False}}},
]

def _parse_future_datetime(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("A timezone-aware datetime is required.")
    if parsed.astimezone(timezone.utc) <= datetime.now(timezone.utc):
        raise ValueError("The requested datetime must be in the future.")
    return parsed

def _event(db: Session, lead: Lead, action_type: str, details: dict):
    db.add(ActionEvent(lead_id=lead.id, action_type=action_type, status="completed", details=details))

def execute_tool(name: str, args: dict, lead: Lead, db: Session) -> dict:
    if name == "get_zoho_crm_plans":
        _event(db, lead, "product_catalog_retrieved", {"plan_count": len(PRODUCTS), "source": CATALOG_SOURCE["url"]})
        db.commit()
        return {"source": CATALOG_SOURCE, "plans": PRODUCTS}

    if name == "search_product_knowledge":
        results = search_products(str(args["query"]), 3)
        _event(db, lead, "product_knowledge_retrieved", {"query": str(args["query"]), "result_ids": [item["id"] for item in results]})
        db.commit()
        return {"results": results}

    if name == "qualify_current_lead":
        result = qualify_lead(lead)
        lead.score = result["score"]
        lead.status = result["status"]
        _event(db, lead, "lead_qualified", {"score": result["score"], "status": result["status"], "score_type": result["score_type"], "missing_information": result["missing_information"]})
        db.commit()
        return result

    if name == "schedule_in_app_followup":
        if lead.do_not_contact or not lead.consent_to_follow_up:
            raise ValueError("Cannot schedule follow-up without explicit consent and an active contact status.")
        scheduled_at = _parse_future_datetime(args["scheduled_at"])
        message = str(args["message"]).strip()
        if not message:
            raise ValueError("A follow-up message is required.")
        item = FollowUp(lead_id=lead.id, scheduled_at=scheduled_at, channel="in_app", message=message, status="scheduled")
        db.add(item)
        db.flush()
        _event(db, lead, "followup_scheduled", {"followup_id": item.id, "scheduled_at": scheduled_at.isoformat(), "channel": "in_app"})
        db.commit()
        return {"ok": True, "followup_id": item.id, "status": item.status, "channel": "in_app", "external_message_sent": False}

    if name == "request_demo":
        requested_for = _parse_future_datetime(args["requested_for"])
        item = DemoBooking(lead_id=lead.id, requested_for=requested_for, status="requested", notes=str(args.get("notes", "")))
        db.add(item)
        db.flush()
        _event(db, lead, "demo_booking_requested", {"booking_id": item.id, "requested_for": requested_for.isoformat(), "confirmation": "pending_human_confirmation"})
        db.commit()
        return {"ok": True, "booking_request_id": item.id, "status": "requested", "calendar_event_created": False, "human_confirmation_required": True}

    if name == "escalate_to_human":
        reason = str(args["reason"]).strip()
        priority = str(args.get("priority", "normal"))
        if len(reason) < 5 or priority not in {"low", "normal", "high"}:
            raise ValueError("Provide a clear escalation reason and a valid priority.")
        item = HumanEscalation(lead_id=lead.id, reason=reason, priority=priority, status="open")
        db.add(item)
        db.flush()
        _event(db, lead, "human_escalation_created", {"escalation_id": item.id, "priority": priority, "reason": reason})
        db.commit()
        return {"ok": True, "escalation_id": item.id, "status": "open", "external_notification_sent": False}

    if name == "record_opt_out":
        lead.do_not_contact = True
        lead.consent_to_follow_up = False
        lead.status = "do_not_contact"
        cancelled = 0
        for item in lead.followups:
            if item.status == "scheduled":
                item.status = "cancelled"
                cancelled += 1
        _event(db, lead, "opt_out_recorded", {"source": "agent_tool", "cancelled_followups": cancelled})
        db.commit()
        return {"ok": True, "do_not_contact": True, "cancelled_followups": cancelled}

    raise ValueError(f"Unknown agent tool: {name}")

def _record_ai_metrics(db: Session, lead: Lead, started_at: float, calls: int, usage: dict, status: str, error: str | None = None):
    now = datetime.now(timezone.utc)
    peak = now.weekday() < 5 and ((1 <= now.hour < 4) or (6 <= now.hour < 10))
    multiplier = 2.0 if peak else 1.0
    input_miss = max(0, usage["prompt_tokens"] - usage["cache_hit_tokens"])
    cost = multiplier * ((input_miss * 0.15 + usage["cache_hit_tokens"] * 0.003 + usage["completion_tokens"] * 0.60) / 1_000_000)
    details = {
        "provider": "deepseek",
        "model": settings.deepseek_model,
        "status": status,
        "latency_ms": round((time.perf_counter() - started_at) * 1000, 2),
        "model_calls": calls,
        "prompt_tokens": usage["prompt_tokens"],
        "completion_tokens": usage["completion_tokens"],
        "total_tokens": usage["prompt_tokens"] + usage["completion_tokens"],
        "cache_hit_tokens": usage["cache_hit_tokens"],
        "estimated_cost_usd": round(cost, 10),
        "pricing_tier": "peak" if peak else "off_peak",
        "pricing_note": "Estimated from published DeepSeek Flash rates; cache miss inferred as prompt minus cache-hit tokens.",
    }
    if error:
        details["error"] = error[:500]
    _event(db, lead, "ai_interaction_metrics", details)
    db.commit()

def run_agent(history: list[dict[str, str]], user_message: str, lead: Lead, db: Session) -> tuple[str, list[str]]:
    if not settings.deepseek_api_key:
        return fallback_reply(user_message), []
    started_at = time.perf_counter()
    calls = 0
    usage = {"prompt_tokens": 0, "completion_tokens": 0, "cache_hit_tokens": 0}
    try:
        retrieved = search_products(user_message, 3)
        _event(db, lead, "product_knowledge_retrieved", {"query": user_message, "result_ids": [item["id"] for item in retrieved]})
        db.commit()
    except Exception:
        retrieved = []
    retrieval_context = json.dumps(retrieved, default=str)
    catalogue_context = json.dumps({"source": CATALOG_SOURCE, "plans": PRODUCTS})
    system_message = SYSTEM_PROMPT + "\nUse the retrieved knowledge first and cite its source in your answer when relevant.\nYou can call server tools to perform actions. Use tools for any real state change. Ask the user for missing required information before calling a tool. Never imply a request is confirmed when the tool returns a pending status. Follow-up scheduling requires consent. Do not send external communications.\nRetrieved product knowledge: " + retrieval_context + "\nOfficial-source catalogue snapshot: " + catalogue_context
    messages = [{"role": "system", "content": system_message}]
    messages.extend(history[-12:])
    messages.append({"role": "user", "content": user_message})
    executed = []
    try:
        client = OpenAI(api_key=settings.deepseek_api_key, base_url="https://api.deepseek.com")
        for _ in range(3):
            response = client.chat.completions.create(model=settings.deepseek_model, messages=messages, tools=TOOLS, tool_choice="auto", temperature=0.2, extra_body={"thinking": {"type": "disabled"}})
            calls += 1
            if response.usage:
                usage["prompt_tokens"] += int(response.usage.prompt_tokens or 0)
                usage["completion_tokens"] += int(response.usage.completion_tokens or 0)
                usage["cache_hit_tokens"] += int(getattr(response.usage, "prompt_cache_hit_tokens", 0) or 0)
            assistant_message = response.choices[0].message
            if not assistant_message.tool_calls:
                _record_ai_metrics(db, lead, started_at, calls, usage, "success")
                return assistant_message.content or fallback_reply(user_message), executed
            messages.append(assistant_message.model_dump(exclude_none=True))
            for call in assistant_message.tool_calls:
                try:
                    arguments = json.loads(call.function.arguments or "{}")
                    result = execute_tool(call.function.name, arguments, lead, db)
                    executed.append(call.function.name)
                    _event(db, lead, "agent_tool_execution", {"tool_name": call.function.name, "status": "success"})
                    db.commit()
                except Exception as exc:
                    db.rollback()
                    db.add(ActionEvent(lead_id=lead.id, action_type="agent_tool_execution", status="failed", details={"tool_name": call.function.name, "status": "failed", "error": str(exc)[:500]}))
                    db.commit()
                    result = {"ok": False, "error": str(exc)}
                messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result, default=str)})
        _record_ai_metrics(db, lead, started_at, calls, usage, "max_tool_iterations")
        return "I completed the available action checks. Please review the recorded results in the sales workspace.", executed
    except Exception as exc:
        db.rollback()
        try:
            _record_ai_metrics(db, lead, started_at, calls, usage, "failed", str(exc))
        except Exception:
            db.rollback()
        return "I'm having trouble reaching the AI service right now. I can still share the locally stored Zoho CRM information, or you can use the verified sales actions in the workspace.", executed
