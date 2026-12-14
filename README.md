# Autonomous Sales Agent

A functional autonomous sales agent demonstration for a Zoho CRM reference workflow, using synthetic prospects and conversations.

## Stack
- Frontend: Next.js + TypeScript
- Backend: FastAPI + SQLAlchemy
- Database: PostgreSQL in Docker
- AI: DeepSeek Chat Completions (`deepseek-flash`) with function/tool calling and deterministic local fallback
- Retrieval: FAISS with deterministic token-hash vectors; retrieval remains available without a second paid embedding API
- Scheduling: APScheduler (in-app follow-up queue only)
- Analytics: PostgreSQL + Pandas

## Run locally
1. Copy .env.example to .env and set `DEEPSEEK_API_KEY`; `DEEPSEEK_MODEL` defaults to `deepseek-flash`.
2. Run `docker compose up --build -d`.
3. Frontend: http://localhost:3000
4. API docs: http://localhost:8000/docs

## Current functionality
- Create and list synthetic leads with qualification fields
- Import CSV leads with duplicate checks, row validation and consent defaults
- Persist conversations and action audit events
- Retrieve Zoho CRM India plan catalogue with official-source metadata
- Search product knowledge with FAISS vector retrieval
- Run deterministic, auditable discovery-completeness qualification
- DeepSeek function/tool calling for product retrieval, qualification, demo requests, follow-ups, opt-out and escalation when a key is configured
- Create demo requests pending human confirmation
- Schedule consent-gated in-app follow-ups and move due items into an in-app review queue
- Record human escalation requests and opt-outs
- Record manually human-confirmed conversions
- Display sales pipeline, seven-day lead intake and operational KPIs using Pandas

## Safety
No real customer data or unsolicited external communication. Follow-ups require explicit consent and remain in-app. Demo requests are not confirmed calendar bookings. Human escalations are local records only. Conversions require manual confirmation references. Never report a conversion unless a backend record verifies it.

See `docs/` for business context, architecture, retrieval, tool-calling behavior, analytics and evaluation plans.
