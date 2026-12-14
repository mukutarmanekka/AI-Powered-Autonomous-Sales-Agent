from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.session import Base, engine
from app import models
from app.api.routes import router

Base.metadata.create_all(bind=engine)
app = FastAPI(title="SalesPilot API", version="0.1.0", description="Autonomous AI sales agent API")
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_origin, "http://localhost:3000"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(router, prefix="/api")

@app.get("/health")
def health():
    return {"status": "ok", "service": "salespilot-api"}
