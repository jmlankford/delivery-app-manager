"""
FastAPI application factory.

Lifecycle:
  startup → start WebSocket Redis subscriber task
  shutdown → gracefully close WS manager

Routes:
  GET  /health              — health check (Phase 0)
  WS   /ws                 — live order + alert feed
  POST /webhooks/square    — Square events
  POST /webhooks/doordash  — DoorDash events (Phase 3)
  POST /webhooks/grubhub   — Grubhub events (Phase 3)
  POST /webhooks/ubereats  — Uber Eats events (Phase 3)
  GET  /api/v1/orders      — order list + summary
  GET  /api/v1/alerts      — alerts list
  PATCH /api/v1/alerts/{id}/acknowledge
  GET  /api/v1/platform-status
  GET  /api/v1/hours
  POST /api/v1/hours/master-toggle
  GET  /api/v1/catalog/items
  GET  /api/v1/eighty-six
  POST /api/v1/images/upload
"""
import logging

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.ws.manager import manager
from app.ws.router import router as ws_router
from app.api.webhooks.square import router as square_webhook_router
from app.api.webhooks.doordash import router as doordash_webhook_router
from app.api.webhooks.grubhub import router as grubhub_webhook_router
from app.api.webhooks.ubereats import router as ubereats_webhook_router
from app.api.v1.orders import router as orders_router
from app.api.v1.alerts import router as alerts_router
from app.api.v1.platform_status import router as platform_status_router
from app.api.v1.hours import router as hours_router
from app.api.v1.catalog import router as catalog_router
from app.api.v1.eighty_six import router as eighty_six_router
from app.api.v1.images import router as images_router

structlog.configure(
    processors=[
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    logger_factory=structlog.stdlib.LoggerFactory(),
)

logging.basicConfig(level=logging.INFO)
logger = structlog.get_logger(__name__)

settings = get_settings()

app = FastAPI(
    title="Delivery App Manager",
    version="0.1.0",
    description="Unified restaurant delivery platform management dashboard",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup() -> None:
    logger.info("Starting Delivery App Manager")
    await manager.startup()


@app.on_event("shutdown")
async def shutdown() -> None:
    logger.info("Shutting down Delivery App Manager")
    await manager.shutdown()


# Health check
@app.get("/health", tags=["system"])
async def health() -> dict:
    return {"status": "ok", "version": "0.1.0"}


# WebSocket
app.include_router(ws_router)

# Webhooks (public — called by delivery platforms)
app.include_router(square_webhook_router)
app.include_router(doordash_webhook_router)
app.include_router(grubhub_webhook_router)
app.include_router(ubereats_webhook_router)

# REST API v1
API_PREFIX = "/api/v1"
app.include_router(orders_router, prefix=API_PREFIX)
app.include_router(alerts_router, prefix=API_PREFIX)
app.include_router(platform_status_router, prefix=API_PREFIX)
app.include_router(hours_router, prefix=API_PREFIX)
app.include_router(catalog_router, prefix=API_PREFIX)
app.include_router(eighty_six_router, prefix=API_PREFIX)
app.include_router(images_router, prefix=API_PREFIX)
