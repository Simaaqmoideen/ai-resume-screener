"""
FastAPI Application Entry Point — AI/NLP Microservice.

Initializes the FastAPI application, configures CORS middleware,
registers API routers, and provides startup/shutdown lifecycle hooks.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import logger, settings
from app.api.v1.endpoints import router as v1_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan context manager.

    Handles startup initialization and graceful shutdown.
    """
    # ── Startup ──────────────────────────────────────────────────────
    logger.info("=" * 60)
    logger.info(f"  {settings.APP_TITLE} v{settings.APP_VERSION}")
    logger.info(f"  Log Level: {settings.LOG_LEVEL}")
    logger.info(f"  Max File Size: {settings.MAX_FILE_SIZE_MB} MB")
    logger.info(f"  Max Files: {settings.MAX_FILES}")
    logger.info(f"  SpaCy Model: {settings.SPACY_MODEL}")
    logger.info(
        f"  Scoring Weights: tech={settings.WEIGHT_TECHNICAL_SKILLS:.0%}, "
        f"context={settings.WEIGHT_CONTEXTUAL_SIMILARITY:.0%}, "
        f"exp={settings.WEIGHT_EXPERIENCE_RELEVANCE:.0%}"
    )
    logger.info("=" * 60)

    # Pre-warm the NLP pipeline (it's lazily initialized on import,
    # but we verify it's ready here)
    from app.services.nlp_pipeline import nlp_pipeline
    if nlp_pipeline.is_model_loaded:
        logger.info("NLP pipeline is warmed up and ready.")
    else:
        logger.error("NLP pipeline failed to initialize!")

    yield

    # ── Shutdown ─────────────────────────────────────────────────────
    logger.info("AI/NLP Microservice shutting down gracefully.")


# ═══════════════════════════════════════════════════════════════════════
# Application Factory
# ═══════════════════════════════════════════════════════════════════════

app = FastAPI(
    title=settings.APP_TITLE,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# ── CORS Middleware ──────────────────────────────────────────────────
# Allow the Node.js backend and React frontend to call this service
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register API Routers ────────────────────────────────────────────
app.include_router(
    v1_router,
    prefix="/api/v1",
    tags=["Resume Ranking"],
)


# ── Root Endpoint ────────────────────────────────────────────────────
@app.get("/", tags=["Root"])
async def root() -> dict:
    """Root endpoint returning service information."""
    return {
        "service": settings.APP_TITLE,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/api/v1/health",
    }
