# Agent Tool Calling

When an OpenAI-compatible API key is configured, SalesPilot uses the Chat Completions tool-calling interface. The model may request server-side functions; the backend validates and executes them, stores the result, and returns the tool result to the model before it writes its response.

## Registered tools
- `get_zoho_crm_plans`: returns the official-source plan snapshot.
- `qualify_current_lead`: calculates and persists the discovery-completeness score.
- `schedule_in_app_followup`: requires explicit consent, a future timezone-aware date, and an active contact status.
- `request_demo`: records a request pending human confirmation; it does not create a calendar event.
- `escalate_to_human`: adds a record to the local sales queue; it does not send an external notification.
- `record_opt_out`: disables future follow-ups and cancels scheduled items.

## Safety and verification
- Tools execute in the backend, not in model text.
- Each state-changing tool validates arguments and lead state.
- Results are persisted and returned to the model.
- Action events are recorded for auditability.
- The model must not claim a booking or external message was sent when the backend has not done so.
- If no API key is configured, the application uses the deterministic local response fallback; UI/API actions remain available.

## Follow-up lifecycle
A consented follow-up is stored as `scheduled`. APScheduler checks every 30 seconds. When due, it becomes `due` for in-app sales review. If consent is missing or the lead has opted out, it is cancelled. The scheduler never sends email or SMS.
