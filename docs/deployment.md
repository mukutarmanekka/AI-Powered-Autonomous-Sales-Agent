# Deployment Guide (Render)

The repository is configured for a single Render Blueprint containing the Next.js frontend, FastAPI backend, and managed PostgreSQL database.

## 1. Create the Blueprint

1. Sign in to Render and connect GitHub.
2. Choose **New → Blueprint**.
3. Select `mukutarmanekka/AI-Powered-Autonomous-Sales-Agent` and branch `main`.
4. Render reads the root `render.yaml`. Review the resources: `salespilot-db`, `salespilot-api`, and `salespilot-web`.
5. Review the instance plans and any charges before applying. The checked-in Blueprint currently requests free plans.
6. When prompted for environment variables, provide:
   - `DEEPSEEK_API_KEY`: your DeepSeek API key (secret).
   - `FRONTEND_ORIGIN`: set after the frontend service has been created, to the exact frontend origin including `https://`.
   - `NEXT_PUBLIC_API_URL`: set to the backend origin including `https://`, without a trailing slash. This variable must be available during the frontend build.
7. Deploy the Blueprint.

## 2. Connect the service URLs

Render assigns a public URL to each web service.

1. Open `salespilot-api` and copy its `onrender.com` URL.
2. Open `salespilot-web`, add/update `NEXT_PUBLIC_API_URL` with the API URL (for example, `https://salespilot-api.onrender.com`), then trigger a new deploy so Next.js bakes the correct public API URL into the browser bundle.
3. Copy the frontend URL (for example, `https://salespilot-web.onrender.com`).
4. In `salespilot-api`, set `FRONTEND_ORIGIN` to that exact frontend origin, without a trailing slash, and save/redeploy the backend.

## 3. Verify the deployment

- Open `https://<api-host>/health`; expect `{"status":"ok","service":"salespilot-api"}`.
- Open `https://<api-host>/ready`; expect `scheduler_running: true`.
- Open `https://<web-host>`; create a synthetic lead, start a chat, inspect product plans, and verify analytics and audit events.
- Check Render logs for startup errors on both web services.

## Free-plan limitations

The current Blueprint uses free plans for the demo. Render free web services spin down after 15 minutes without inbound traffic and take about a minute to wake. Their local filesystems are ephemeral. Free Render Postgres is limited to 1 GB and expires 30 days after creation; it has no backups. The in-process APScheduler cannot execute jobs while the API service is asleep. This setup is suitable for a short assignment demonstration, not a durable production deployment.

For dependable scheduled follow-ups and daily reports, keep the API on an always-on paid instance and use a database plan with backups and a retention period that meets your needs. The scheduler is in-process; do not scale the API horizontally without moving scheduled execution to a single worker.

## Secrets and safety

- Never commit `DEEPSEEK_API_KEY` or place it in a `NEXT_PUBLIC_*` variable.
- `NEXT_PUBLIC_API_URL` is intentionally public; it is the API's base URL, not a credential.
- The application uses synthetic leads in the demo and only consent-gated in-app follow-ups. It does not send external email or SMS.

Deployment is complete only after both web services build, both health checks pass, and the public frontend successfully calls the backend.
