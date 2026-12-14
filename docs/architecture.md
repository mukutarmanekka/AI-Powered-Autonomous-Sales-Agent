# System Architecture

## Current architecture
Browser (Next.js) → FastAPI REST API → AI adapter / domain services → SQLAlchemy → PostgreSQL.

Current capabilities:
- Lead creation and listing
- Persistent conversations and messages
- Official-source Zoho CRM India plan snapshot
- Deterministic, auditable discovery-completeness qualification
- Persisted action-event audit trail for lead creation, qualification, conversations and opt-outs
- Demo booking requests stored as pending human confirmation (no calendar event is fabricated)
- Consent-gated in-app follow-up scheduling
- APScheduler moves due follow-ups into the in-app review queue; no external messages are sent
- Human escalation requests stored in a local sales queue
- Optional OpenAI-compatible model with deterministic local fallback

## Planned extensions
1. Agent tool registry and server-validated action execution.
2. Embeddings + FAISS retrieval with source citations.
3. Dashboard for demo requests, follow-up queue and escalations.
4. Synthetic evaluation harness and two-model comparison.
5. Deployment and final technical documentation.

## Reliability principles
Verify tool outcomes before reporting success. Validate model-proposed actions server-side. Persist conversation history and action events. Respect opt-outs and cancel scheduled contact. Record model/API failures and expose safe recovery paths. No real customer data or unsolicited external communication is enabled in the assignment demo.
