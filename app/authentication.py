from typing import Annotated, Optional, List

from fastapi import Header
from pydantic import BaseModel

from app.dependencies import current_user


class User(BaseModel):
    username: str
    scopes: List[str] = []


async def get_current_user(
    x_user_role: Annotated[str | None, Header()] = None,
) -> User:
    """Resolve the current user from the X-User-Role header.

    This is the demo/POC implementation. Replace with real JWT/OIDC in production.
    """
    scopes: list[str] = []
    username = ""

    if x_user_role == "aangemeld":
        scopes = ["me"]
        username = "demo_user"
    elif x_user_role == "admin":
        scopes = [
            "me",
            "personen:read",
            "personen:read-basic",
            "personen:write",
            "personen:edit",
            "organisaties:read",
            "organisaties:write",
            "organisaties:edit",
        ]
        username = "demo_user"
    elif x_user_role == "basic":
        scopes = ["me", "personen:read-basic"]
        username = "demo_user"

    user = User(username=username, scopes=scopes)
    current_user.set(user)
    return user