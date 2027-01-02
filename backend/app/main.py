"""DocFlow AI — Backend API."""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import dokumente, prozesse, health
from app.services.speicher import initialize_storage

app = FastAPI(
    title="DocFlow AI API",
    description="KI-gestützte Dokumentenverarbeitung und Prozessanalyse",
    version="0.1.0",
)

@app.on_event("startup")
def startup() -> None:
    initialize_storage()


def _cors_origins() -> list[str]:
    configured = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000")
    return [origin.strip() for origin in configured.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins(),
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type"],
)

app.include_router(health.router)
app.include_router(dokumente.router, prefix="/dokumente")
app.include_router(prozesse.router, prefix="/prozesse")

