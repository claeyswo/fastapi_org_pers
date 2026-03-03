from contextvars import ContextVar
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from app.auth import User


current_user: ContextVar[Optional["User"]] = ContextVar(
    "current_user", default=None
)

current_resource: ContextVar[Optional[object]] = ContextVar(
    "current_resource", default=None
)