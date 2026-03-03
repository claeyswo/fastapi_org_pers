from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import get_settings
from app.core.health import check_db_async
from app.core.logging import configure_logging, get_logger
from app.crud.errors import ConflictError, ReferencedNotFoundError
from app.exception_handlers import conflict_error_handler, referenced_not_found_handler
from app.infrastructure.database.sqlalchemy import dispose_engine
from app.responses import GENERIC_RESPONSES
from app.routers import health, personen, organisaties

settings = get_settings()
LOG = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging(debug=settings.DEBUG)
    LOG.info("Starting up %s", settings.PROJECT_NAME)
    db_ok = await check_db_async()
    LOG.info("DB check: %s", "ok" if db_ok else "FAILED")
    yield
    LOG.info("Shutting down")
    await dispose_engine()


app = FastAPI(
    title=settings.PROJECT_NAME,
    debug=settings.DEBUG,
    lifespan=lifespan,
    responses={
        401: GENERIC_RESPONSES[401],
        403: GENERIC_RESPONSES[403],
    },
)

# ── Exception handlers ───────────────────────────────────────────────
app.add_exception_handler(ConflictError, conflict_error_handler)
app.add_exception_handler(ReferencedNotFoundError, referenced_not_found_handler)

# ── Middleware ────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.DEBUG else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static files ─────────────────────────────────────────────────────
project_root = Path(__file__).resolve().parents[1]
frontend_path = project_root.joinpath(settings.FRONTEND_DIR)
if frontend_path.exists():
    app.mount(
        "/frontend",
        StaticFiles(directory=str(frontend_path), html=True),
        name="frontend",
    )

# ── Routers ──────────────────────────────────────────────────────────
app.include_router(health.router)
app.include_router(personen.router)
app.include_router(organisaties.router)


@app.get("/")
async def root():
    return {
        "message": f"Welcome to {settings.PROJECT_NAME}",
        "docs": "/docs",
    }