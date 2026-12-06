"""FastAPI application factory."""

from fastapi import FastAPI

from voiceguard.api.routes import build_router
from voiceguard.engine.audit_engine import AuditEngine


def create_app(engine: AuditEngine | None = None) -> FastAPI:
    app = FastAPI(
        title="VoiceGuard",
        description="AI Voice Agent Safety & Invariant Verification Engine",
        version="1.0.0",
    )
    audit_engine = engine or AuditEngine()
    app.include_router(build_router(audit_engine))
    return app
