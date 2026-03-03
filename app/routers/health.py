from time import time

from fastapi import APIRouter, Response, status

from app.core.config import get_settings
from app.core.health import check_db_async

router = APIRouter(tags=["health"])
_start_time = time()
settings = get_settings()


@router.get("/live")
async def live():
    return {"status": "alive"}


@router.get("/ready")
async def ready(response: Response):
    db_ok = await check_db_async()
    if not db_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "unready", "checks": {"db": db_ok}}
    return {"status": "ready", "checks": {"db": db_ok}}


@router.get("/health")
async def health(response: Response):
    db_ok = await check_db_async()
    overall = "ok" if db_ok else "unhealthy"
    if not db_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {
        "status": overall,
        "version": settings.APP_VERSION,
        "uptime_seconds": int(time() - _start_time),
        "checks": {"db": db_ok},
    }


@router.get("/health/db")
async def health_db(response: Response):
    db_ok = await check_db_async()
    if not db_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {"component": "db", "ok": db_ok}


@router.get("/version")
async def version():
    return {
        "version": settings.APP_VERSION,
        "branch": settings.GIT_BRANCH,
        "commit": settings.GIT_COMMIT,
    }