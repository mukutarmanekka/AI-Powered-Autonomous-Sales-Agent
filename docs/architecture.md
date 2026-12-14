# System Architecture

## Current architecture
Browser (Next.js) → FastAPI REST API → AI adapter → SQLAlchemy → PostgreSQL.

The initial API provides health, product catalogue, lead creation/listing, conversation persistence and opt-out recording. The AI adapter supports an optional OpenAI-compatible model and a deterministic local fallback.

## Planned extensions
1. Explicit backend tools for booking, CRM updates and escalation.
2. Consent-aware follow-up scheduler.
3. Product knowledge retrieval and source attribution.
4. Analytics aggregation and scheduled management reports.
5. Evaluation harness for accuracy, task completion, latency and cost.

## Reliability principles
Verify tool outcomes before reporting success. Validate model-proposed actions server-side. Persist conversation history. Respect opt-outs and cancel scheduled contact. Record model/API failures and expose safe recovery paths.
