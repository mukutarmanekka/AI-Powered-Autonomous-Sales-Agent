# Autonomous Sales Agent

An end-to-end AI sales agent demonstration using synthetic prospects and a configurable SaaS product catalogue.

## Stack
- Frontend: Next.js + TypeScript
- Backend: FastAPI + SQLAlchemy
- Database: PostgreSQL in Docker; SQLite fallback for local development
- AI: Optional OpenAI-compatible model with deterministic local fallback

## Quick start
1. Copy .env.example to .env and optionally add an LLM API key.
2. Run docker compose up --build.
3. Open http://localhost:3000 and http://localhost:8000/docs.

See docs/ for business, architecture and evaluation notes.
