from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler
from app.core.config import settings
from app.db.session import Base, engine
from app import models
from app.api.routes import router
from app.services.followup_scheduler import process_due_followups
from app.services.management_reports import generate_scheduled_daily_report

Base.metadata.create_all(bind=engine)
app = FastAPI(title="SalesPilot API", version="0.2.0", description="Autonomous AI sales agent API")
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_origin, "http://localhost:3000"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(router, prefix="/api")

scheduler = BackgroundScheduler(timezone="UTC")

@app.on_event("startup")
def start_scheduler():
    scheduler.add_job(process_due_followups, "interval", seconds=30, id="process_due_followups", replace_existing=True)
    scheduler.add_job(generate_scheduled_daily_report, "cron", hour=0, minute=5, id="daily_management_report", replace_existing=True)
    scheduler.start()
    try:
        generate_scheduled_daily_report()
    except Exception:
        pass

@app.on_event("shutdown")
def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)

@app.get("/health")
def health():
    return {"status": "ok", "service": "salespilot-api"}

@app.get("/ready")
def ready():
    return {"status": "ready", "scheduler_running": scheduler.running}
