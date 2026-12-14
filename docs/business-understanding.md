# Business Understanding

## Assignment scenario

Build a functional autonomous sales agent for a real-world Zoho CRM reference workflow. The implementation is independent and uses synthetic customers and conversations; it is not an official Zoho integration.

## Target customer segments (working assumptions)

- Small businesses and early sales teams that need a shared place to manage leads, contacts and deals.
- Growing sales teams that need process automation, forecasting, scoring, dashboards and team-level visibility.
- Larger or process-heavy sales organisations that need more advanced customisation, governance and workflow controls.

These segments are used to guide discovery questions and are not a claim about Zoho's complete customer segmentation.

## Sales journey

Lead ingestion → discovery conversation → qualification → product recommendation → objection handling → demo request / human sales review → human-confirmed purchase or lost-sale disposition → consent-based in-app follow-up → management reporting.

## Customer pain points and common objections

Working assumptions for this reference workflow:
- Lead and deal information may be fragmented across spreadsheets or disconnected tools.
- Sales managers may lack a consistent view of pipeline progress and follow-up ownership.
- Repetitive data entry and manual follow-up can slow response time.
- Buyers may be uncertain which CRM edition fits their team size, process complexity and budget.
- Common objections include price/budget, implementation effort, switching from a competitor, missing capabilities, timing and data-security concerns.

The agent should discover the buyer's actual pain point instead of assuming that every prospect has all of these problems.

## Zoho CRM product knowledge

The catalogue snapshot is sourced from Zoho's official India edition comparison:
https://www.zoho.com/crm/complete-feature-list.html

The retrieved comparison page did not display a publisher update date. Snapshot verified: 14 December 2026.

Prices in INR per user/month:
- Free: up to 3 users
- Standard: ₹800 annual billing / ₹1,300 monthly billing
- Professional: ₹1,400 annual billing / ₹2,100 monthly billing
- Enterprise: ₹2,400 annual billing / ₹3,000 monthly billing
- Ultimate: ₹2,600 annual billing / ₹3,200 monthly billing

Local taxes are additional. The catalogue stores the source URL and verification metadata. Recheck official pricing before live quoting.

## Qualification model

The first-pass score is a deterministic discovery-completeness score, not a machine-learning conversion prediction. Company, team size, budget, need, and timeline each contribute 20 points. Scores of 80–100 are marked qualified; 40–60 nurturing; 0–20 new. A do-not-contact lead remains excluded regardless of score. The API returns field-level evidence and missing information.

## Conversion and disposition definitions

- A conversion is a purchase outcome confirmed by a human with a reference.
- A demo request is a sales milestone, not a completed conversion; it remains pending human confirmation.
- A lost sale is recorded by a human with an explicit reason.
- A positive chat response or model-generated statement is never enough to count a conversion.

## AI value hypothesis

The agent can reduce repetitive discovery work, make product information easier to retrieve, standardise qualification evidence, capture objections and route requests to a human. Value should be measured through task completion, response latency, product-answer accuracy, qualification agreement, conversion outcomes and cost per interaction rather than assumed.

## Guardrails

Use synthetic prospects only. Do not use real customer data or send unsolicited external communications. Follow-up requires recorded consent and remains in-app. Opt-out must cancel pending follow-ups. Do not fabricate bookings, analytics, or deployment claims. Every important AI action must be persisted, verified, and traceable.
