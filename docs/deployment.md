# Deployment Guide (Vercel + Render)

The production topology uses Vercel for the Next.js frontend and Render for the persistent FastAPI backend and PostgreSQL database. The backend runs APScheduler, so it must run as a persistent web service rather than a serverless function.

## 1. Deploy the backend and database on Render

1. Sign in to Render and connect the GitHub repository.
2. Choose **New → Blueprint** and select this repository.
3. Render reads the root `render.yaml` and provisions `salespilot-db` and `salespilot-api`.
4. Set `DEEPSEEK_API_KEY` as a secret environment variable on `salespilot-api`. Keep it out of Git.
5. Set `FRONTEND_ORIGIN` temporarily to the Vercel deployment origin after the frontend is deployed.
6. Deploy and verify `https://<backend-host>/health` and `https://<backend-host>/ready`. The latter should report `scheduler_running: true`.

## 2. Deploy the frontend on Vercel

1. Sign in to Vercel and import `mukutarmanekka/AI-Powered-Autonomous-Sales-Agent`.
2. Set the project **Root Directory** to `frontend`.
3. Keep the framework preset as **Next.js** and use the detected build settings.
4. Add the environment variable `NEXT_PUBLIC_API_URL` with the Render backend origin, including `https://` and excluding a trailing slash.
5. Deploy the project.

## 3. Connect CORS

1. Copy the production Vercel domain (for example, `https://<project>.vercel.app`).
2. Set Render's `FRONTEND_ORIGIN` to that exact origin, including `https://` and excluding a trailing slash.
3. Save and redeploy the backend.
4. Test lead creation, chat, product retrieval, analytics, and follow-up flows from the public frontend.

## Important operational notes

- The browser-visible `NEXT_PUBLIC_API_URL` is public by design; never put secrets in `NEXT_PUBLIC_*` variables.
- `DEEPSEEK_API_KEY` belongs only in Render's backend environment.
- The backend scheduler runs inside the FastAPI process. A sleeping free Render instance cannot execute jobs while asleep. Render free web services may spin down after inactivity; free PostgreSQL has a limited lifetime. Use an always-on backend and durable database for dependable scheduled follow-ups and reporting.
- The application does not send email or SMS. Follow-ups are in-app and consent-gated.
- The app uses a single backend process for its in-process scheduler. Do not scale the backend to multiple instances without moving scheduled work to a dedicated singleton worker.
- This guide describes configuration; deployment is complete only after both providers build successfully and the public end-to-end checks pass.

## Local verification

Run the backend tests from `backend` with `pytest -q`; build the frontend from `frontend` with `npm run build`.
