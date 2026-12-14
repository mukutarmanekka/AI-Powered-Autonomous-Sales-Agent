# Sales Analytics

The API endpoint `GET /api/analytics/summary` reads operational records from PostgreSQL and uses Pandas to aggregate lead stages and the seven-day lead intake trend.

Metrics include:
- Total, qualified, nurturing, new and opted-out leads
- Demo requests awaiting human confirmation
- Scheduled, due and cancelled in-app follow-ups
- Open human escalations
- Human-confirmed conversion records only

A conversion is counted only when a user records a manual confirmation reference through `POST /api/leads/{lead_id}/conversion`. A demo request or positive conversation is not a conversion.

The dashboard labels these values as recorded system activity. It does not fabricate conversion rates or extrapolate outcomes from chat sentiment.
