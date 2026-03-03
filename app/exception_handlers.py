from fastapi import Request
from fastapi.responses import JSONResponse
from starlette import status

from app.service.errors import ConflictError, ReferencedNotFoundError


async def conflict_error_handler(request: Request, exc: ConflictError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": exc.detail},
    )


async def referenced_not_found_handler(request: Request, exc: ReferencedNotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": exc.detail},
    )