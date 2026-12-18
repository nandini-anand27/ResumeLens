"""
ResumeLens – FastAPI application entry point.

Startup sequence
----------------
1. Load settings from .env
2. Initialise SQLite database (create tables if missing)
3. Register routers
4. Configure CORS, rate limiting, global exception handlers
"""
from __future__ import annotations

import logging
import asyncio
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.config import get_settings
from app.database import init_db
from app.routers import analyze, extract, health, history, suggest, debug

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s – %(message)s",
)
logger = logging.getLogger(__name__)
settings = get_settings()


# ── Rate limiter ──────────────────────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address, default_limits=["60/minute"])


# ── Lifespan ──────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run startup tasks before yielding, then cleanup on shutdown."""
    logger.info("Starting ResumeLens API …")
    await init_db()
    logger.info("Database initialised.")

    if settings.warmup_on_start:
        # Warm up the embedding model in a worker thread so the event
        # loop stays responsive while MiniLM loads from local cache.
        async def _warmup():
            try:
                from app.services.matcher import _get_embedding_model
                await asyncio.to_thread(_get_embedding_model)
                logger.info("Embedding model warmed up.")
            except Exception as exc:  # non-fatal: first request retries
                logger.warning("Embedding warm-up failed: %s", exc)

        asyncio.create_task(_warmup())

    yield
    logger.info("ResumeLens API shutting down.")


# ── App factory ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="ResumeLens API",
    description=(
        "Resume & Job Description Matcher – scores resume alignment, "
        "highlights keyword gaps, and generates AI-powered suggestions."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request timing middleware ─────────────────────────────────────────────────
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed = (time.perf_counter() - start) * 1000
    response.headers["X-Process-Time-Ms"] = f"{elapsed:.1f}"
    return response


# ── Global exception handler ──────────────────────────────────────────────────
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception on %s %s", request.method, request.url)
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again."},
    )


# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(health.router)
app.include_router(extract.router)
app.include_router(analyze.router)
app.include_router(suggest.router)
app.include_router(history.router)
app.include_router(debug.router)


@app.get("/", include_in_schema=False)
async def root():
    return {"message": "ResumeLens API – visit /docs for the interactive API reference."}
