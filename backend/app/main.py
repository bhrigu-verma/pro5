"""ParikshaMitra – AI UPSC Tutor API entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .config import settings
from .db import Base, engine
from .routers import analytics, answers, auth, current_affairs, plans, quiz, revision, syllabus, teach
from .seed import seed_syllabus_if_empty

logging.basicConfig(level=logging.INFO if not settings.debug else logging.DEBUG)
logger = logging.getLogger(__name__)


# ── Lifecycle ─────────────────────────────────────────────────────────────────

def init_db() -> None:
    """Create tables and seed data. Called at startup and available for tests."""
    logger.info("Creating database tables…")
    Base.metadata.create_all(bind=engine)
    with Session(bind=engine) as db:
        seed_syllabus_if_empty(db)
    logger.info("✅ %s ready", settings.app_name)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


# ── Application ───────────────────────────────────────────────────────────────

app = FastAPI(
    title=settings.app_name,
    description=(
        "AI-powered personalised tutor for UPSC Civil Services aspirants. "
        "Features: adaptive study plans, topic explanations, MCQ quiz engine, "
        "answer evaluation, spaced repetition, current affairs briefs, analytics."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────

app.include_router(auth.router)
app.include_router(syllabus.router)
app.include_router(plans.router)
app.include_router(teach.router)
app.include_router(quiz.router)
app.include_router(current_affairs.router)
app.include_router(answers.router)
app.include_router(revision.router)
app.include_router(analytics.router)


# ── Root / Health ─────────────────────────────────────────────────────────────


@app.get("/", tags=["Health"])
def root():
    return {
        "app": settings.app_name,
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
