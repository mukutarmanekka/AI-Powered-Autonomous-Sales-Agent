# Sales Analytics and Management Reporting

## Operational dashboard

GET /api/analytics/summary reads PostgreSQL records and aggregates them with Pandas.

Metrics include:
- Total, qualified, nurturing, new, opted-out and lost leads
- Demo requests awaiting human confirmation
- Scheduled, due and cancelled in-app follow-ups
- Open human escalations
- Human-confirmed conversion records only
- AI interaction count, failure count, success rate, average latency, token usage and estimated cost
- Seven-day lead intake and current pipeline stages

The API also reports customer intent, objection, product-interest and lost-sale reason counts. These signals are generated from a transparent keyword taxonomy applied to inbound messages; they are not a trained classifier and may require human correction.

## Daily management report

- GET /api/reports/latest returns the latest persisted report.
- POST /api/reports/generate generates or refreshes today's report.
- GET /api/reports returns recent report history.
- APScheduler generates a report daily at 00:05 UTC and stores it in PostgreSQL.
- The dashboard loads the report automatically and displays management recommendations, recent lead dispositions, AI performance and signal summaries.

Report delivery is in-app. No external email or messaging channel is configured.

## AI telemetry

Each model interaction stores provider, model, status, latency, model call count, prompt/completion/total tokens, cache-hit tokens, estimated USD cost and pricing tier. Estimated costs use published DeepSeek Flash rates and are not invoices.

## Conversion and lost sales

A conversion is counted only when a human records a confirmation reference through POST /api/leads/{lead_id}/conversion. A demo request or positive conversation is not a conversion.

A lost sale is recorded by a human disposition through POST /api/leads/{lead_id}/lost-sale with a reason. The reason is included in management analytics.

## Caveats

The report uses persisted activity and does not invent sales outcomes. Lead-level summaries are latest-message extracts, not LLM-generated summaries. Intent/objection/product-interest tags are rule-based and should be reviewed. Cost estimates do not replace provider billing records.
