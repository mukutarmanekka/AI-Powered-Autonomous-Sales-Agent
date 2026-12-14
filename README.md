# Autonomous Sales Agent

A functional autonomous sales agent demonstration for a Zoho CRM reference workflow, using synthetic prospects and conversations.

## Stack
- Frontend: Next.js + TypeScript
- Backend: FastAPI + SQLAlchemy
- Database: PostgreSQL in Docker
- AI: DeepSeek Chat Completions (deepseek-flash) with function/tool calling and deterministic local fallback
- Retrieval: FAISS with deterministic token-hash vectors; no second paid embedding API required
- Scheduling: APScheduler for consent-gated in-app follow-up queue and daily management reports
- Analytics: PostgreSQL + Pandas

## Run locally
1. Copy .env.example to .env and set DEEPSEEK_API_KEY; DEEPSEEK_MODEL defaults to deepseek-flash.
2. Run docker compose up --build -d.
3. Frontend: http://localhost:3000
4. API docs: http://localhost:8000/docs

## Current functionality
- Create and list synthetic leads; import CSV with validation, duplicate checks and consent defaults
- Persist conversations, cross-turn context and action audit events
- Retrieve Zoho CRM India plan catalogue and source-backed product information
- Search product knowledge with FAISS
- Run deterministic, auditable discovery-completeness qualification
- DeepSeek tool calling for catalogue retrieval, qualification, demo requests, follow-ups, opt-out and escalation
- Request demos pending human confirmation
- Schedule consent-gated in-app follow-ups and move due items into a review queue
- Record human escalations, opt-outs, human-confirmed conversions and lost-sale reasons
- Track AI latency, token usage, estimated cost, success and failure
- Generate daily management reports with lead dispositions, customer intents, objections, product demand and recommendations
- Display pipeline, lead intake, AI metrics, management report and due follow-up queue

## Validation
- Backend unit suite: docker compose exec -T backend python -m unittest discover -s tests -v
- Live scenario harness: python scripts/run_demo_scenarios.py
- Model comparison: docker compose exec -T backend sh -lc 'PYTHONPATH=/app python /app/tests/benchmark_models.py'
- Demo instructions: docs/demo-runbook.md

## Safety and scope
No real customer data or unsolicited external communication. Follow-ups require explicit consent and remain in-app; no email or SMS is sent. Demo requests are not confirmed calendar bookings. Human escalations are local records only. Conversions and lost-sale dispositions require human confirmation. Never report a conversion unless a backend record verifies it.

## Known limitations
The app is currently a Docker-hosted local demonstration, not a public production deployment. FAISS retrieval uses lexical token-hash vectors rather than a neural embedding model. Sales-signal classification is keyword-based. External CRM synchronization, calendar integration and external follow-up delivery are not enabled.

See docs/ for business context, architecture, model selection, tool calling, retrieval, analytics, evaluation, unit economics, benchmark results and the demo runbook.
