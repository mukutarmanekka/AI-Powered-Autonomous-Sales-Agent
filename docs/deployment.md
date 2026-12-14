# Deployment Guide (Render)

The repository includes render.yaml for a two-service Render Blueprint and managed PostgreSQL database.

## Before deploying

1. Push the project repository to GitHub. Keep it private until you decide whether the evaluator needs public access.
2. Sign in to Render and connect the GitHub repository.
3. Choose New → Blueprint and select this repository.
4. Review the three resources: salespilot-db, salespilot-api and salespilot-web.
5. Add DEEPSEEK_API_KEY as a secret in Render. Do not commit it or put it in source code.
6. Deploy the Blueprint.

## Connect the two web services

After Render creates the services, copy their assigned URLs and set:

- Backend service FRONTEND_ORIGIN = the frontend URL, including https://
- Frontend service NEXT_PUBLIC_API_URL = the backend URL, including https://

Save the environment variables and redeploy both services. The backend health check is /health. Confirm /ready reports scheduler_running=true.

## Free-tier limitations

Render currently offers free web services and free Postgres for prototypes. Free web services spin down after 15 minutes of inactivity and can take about a minute to wake. Free Postgres is limited and expires 30 days after creation. Free services are not intended for production.

Because the daily report and follow-up scheduler run inside the backend process, a sleeping free web service does not execute scheduled jobs while asleep. The app generates the current daily report at startup after waking. For reliable scheduled execution at a fixed time, use an always-on paid web service or a separately scheduled worker/cron service.

Official references:
- Render Blueprint specification: https://render.com/docs/blueprint-spec
- Render free instance limitations: https://render.com/docs/free
- Render pricing: https://render.com/pricing

## Deployment status

The Blueprint and configuration are prepared locally. A public deployment is not complete until the repository is pushed to a Git provider, the Render account is connected, the secret and service URLs are configured, and health checks pass.
