# Business Understanding

## Assignment scenario
Build a functional autonomous sales agent for a real-world Zoho CRM reference workflow. The implementation is independent and uses synthetic customers and conversations; it is not an official Zoho integration.

## Sales journey
Lead ingestion → discovery conversation → qualification → product recommendation → objection handling → verified conversion or human escalation → consent-based follow-up → sales reporting.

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

## Conversion definition
A conversion is a verified demo booking or a human-confirmed purchase outcome. A positive chat response alone is not a conversion.

## Guardrails
Use synthetic prospects only. Do not use real customer data or send unsolicited external communications. Follow-up requires recorded consent. Opt-out must cancel pending follow-ups. Do not fabricate bookings, analytics, or deployment claims. Every important AI action must be persisted, verified, and traceable.
