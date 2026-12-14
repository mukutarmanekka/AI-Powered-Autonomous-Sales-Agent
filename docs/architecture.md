# System Architecture

## Deployed demonstration topology

Browser (Next.js 15) → FastAPI REST API → DeepSeek Chat Completions (deepseek-flash) → validated server-side tools and domain services → SQLAlchemy → PostgreSQL.

FAISS provides local product-document retrieval. The current vectorizer is deterministic token hashing, not a neural embedding model. Exact commercial facts are supplied from a separately maintained official-source Zoho CRM India catalogue snapshot.

## Implemented capabilities

- Lead creation, CSV ingestion, duplicate checks and explicit consent capture.
- Persistent lead conversations and cross-turn conversation history.
- DeepSeek tool calling for product retrieval, qualification, demo requests, consent-gated follow-ups, opt-out and human escalation.
- Server-side validation and audit events for every material action.
- Deterministic discovery-completeness scoring with field-level evidence; this is not a conversion-probability model.
- Human-confirmed conversion and human-recorded lost-sale disposition with a reason.
- Consent-gated in-app follow-up queue. APScheduler marks due items for review; no external email/SMS is sent.
- Product/price catalogue retrieval and FAISS knowledge search.
- Customer intent, objection and plan-interest signals recorded from inbound messages using transparent keyword rules.
- AI interaction telemetry: provider/model, status, latency, input/output tokens, cache-hit tokens and estimated cost.
- Daily management reports persisted in PostgreSQL and automatically surfaced in the dashboard. A UTC 00:05 scheduler refreshes the report; a report is also generated on service startup.
- Health/readiness endpoints and deterministic fallback responses when the model service is unavailable.

## Scheduled jobs

- Every 30 seconds: move eligible, consented follow-ups into the in-app due queue; cancel any item whose lead has opted out or lacks consent.
- Daily at 00:05 UTC: generate and persist the management report for the current UTC date.

## Reliability and safety

- Validate all model-proposed tool arguments on the server.
- Never infer conversion from positive conversation sentiment; conversion requires a human confirmation reference.
- Do not fabricate demo bookings; demo requests remain pending human confirmation.
- Respect opt-outs and cancel scheduled follow-ups.
- Do not send external customer communications in this assignment build.
- Model failures are logged and receive a safe local fallback response.
- AI cost is an estimate using published DeepSeek token rates; it is not a billing invoice.
- Sales-signal tagging is rule-based and should be reviewed before operational use.

## Known boundaries

The application is currently a Docker-hosted local demonstration, not a public production deployment. External CRM synchronization, email/SMS delivery, calendar booking, neural embeddings, and model-based conversion prediction are not implemented.
