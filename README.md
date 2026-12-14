# SalesPilot — Autonomous AI Sales Agent

<p align="center">
  <strong>An end-to-end AI sales workflow: from lead intake and qualification to product recommendations, follow-ups, escalation, and sales intelligence.</strong>
</p>

<p align="center">
  <a href="https://salespilot-web-uyj7.onrender.com"><strong>Live Demo</strong></a> ·
  <a href="https://salespilot-api-z7ru.onrender.com/docs">API Documentation</a> ·
  <a href="https://github.com/mukutarmanekka/AI-Powered-Autonomous-Sales-Agent">Source Code</a>
</p>

## Overview

SalesPilot is a deployed AI-powered sales agent built around a Zoho CRM reference workflow. Using synthetic prospect data, it demonstrates how an AI agent can conduct discovery, understand customer intent, qualify leads, recommend relevant plans, handle objections, and coordinate the next sales action.

The application combines LLM-driven conversation and tool calling with deterministic business rules, persistent application state, product knowledge retrieval, and sales analytics. Human approval remains part of sensitive or consequential actions.

## Live application

| Resource | Link |
|---|---|
| **Web application** | [salespilot-web-uyj7.onrender.com](https://salespilot-web-uyj7.onrender.com) |
| **Backend API** | [salespilot-api-z7ru.onrender.com](https://salespilot-api-z7ru.onrender.com) |
| **Interactive API docs** | [OpenAPI / Swagger UI](https://salespilot-api-z7ru.onrender.com/docs) |

## Sales workflow

1. **Lead intake:** Create prospects or import a validated CSV.
2. **Discovery:** Converse with the prospect, preserve context, and clarify missing or contradictory information.
3. **Product guidance:** Retrieve plan and product information before making recommendations.
4. **Qualification:** Calculate an auditable discovery-completeness score from captured lead information.
5. **Sales actions:** Request a demo, schedule a consent-gated in-app follow-up, record an escalation, or capture opt-out.
6. **Human-controlled outcomes:** Demo requests remain pending confirmation; conversions and lost-sale dispositions require human confirmation.
7. **Sales intelligence:** Review pipeline metrics, AI performance, interaction outcomes, follow-up queue, and generated management reports.

## Architecture

~~~text
Next.js + TypeScript
        |
        v
     FastAPI -------------------- DeepSeek Chat Completions
        |                           (tool calling)
        |
        +---- PostgreSQL
        |     Leads, conversations, audit events,
        |     follow-ups, outcomes and reporting data
        |
        +---- FAISS product knowledge retrieval
        |
        +---- APScheduler
        |     Due follow-up processing and daily reports
        |
        +---- Pandas analytics
~~~

## Technology stack

| Layer | Technologies |
|---|---|
| Frontend | Next.js, TypeScript |
| Backend | Python, FastAPI, SQLAlchemy |
| Database | PostgreSQL |
| AI | DeepSeek Chat Completions, tool/function calling |
| Retrieval | FAISS with deterministic token-hash vectors |
| Scheduling | APScheduler |
| Analytics | PostgreSQL, Pandas |
| Deployment | Render |

## Agent tools and controls

The agent can use application tools for product catalogue retrieval, product knowledge search, lead qualification, demo requests, follow-up scheduling, human escalation, and opt-out recording.

Business actions are validated and persisted by the backend. Follow-ups require explicit consent and remain in the in-app queue; the application does not send email or SMS. Demo requests are not represented as confirmed calendar bookings. Escalations create records for human handling. An opt-out records a do-not-contact state and cancels pending follow-ups. Conversion and lost-sale outcomes require human confirmation.

## Running locally

### Prerequisites

- Docker and Docker Compose
- A DeepSeek API key for live LLM responses (the application also has a deterministic local fallback)

### Start the application

~~~bash
git clone https://github.com/mukutarmanekka/AI-Powered-Autonomous-Sales-Agent.git
cd AI-Powered-Autonomous-Sales-Agent
cp .env.example .env
~~~

Add your own <code>DEEPSEEK_API_KEY</code> to <code>.env</code>, then run:

~~~bash
docker compose up --build -d
~~~

- Web application: http://localhost:3000
- Backend API: http://localhost:8000
- API documentation: http://localhost:8000/docs

Do not commit <code>.env</code> or API keys. Configure deployment secrets through the hosting provider's environment settings.

## Validation

Run the backend unit tests:

~~~bash
docker compose exec -T backend python -m unittest discover -s tests -v
~~~

Run the synthetic sales scenario harness:

~~~bash
python scripts/run_demo_scenarios.py
~~~

Run the model comparison:

~~~bash
docker compose exec -T backend sh -lc 'PYTHONPATH=/app python /app/tests/benchmark_models.py'
~~~

See [docs/demo-runbook.md](docs/demo-runbook.md) for the guided evaluation scenarios and the <code>docs/</code> directory for business context, architecture, model selection, evaluation, benchmark results, unit economics, retrieval, tool calling, and analytics.

## Known limitations

- Follow-ups are scheduled and processed in an in-app queue; external email/SMS delivery is not enabled.
- CRM plan information is used as a reference catalogue; live Zoho CRM synchronization is not enabled.
- Demo requests are recorded for human confirmation rather than booking an external calendar event.
- Retrieval uses deterministic token-hash vectors with FAISS, not a neural embedding model.
- Sales-signal classification includes keyword-based logic.
- The benchmark and phrase-based evaluation rubric are indicative engineering checks, not a statistically representative customer study.

## Data and responsible use

The demonstration uses synthetic prospects and conversations. It does not perform unsolicited external outreach. Consent, opt-out, auditability, and human confirmation are built into the relevant workflows.
