from typing import Any

from app.dependencies import current_user
from app.enums import ZichtbaarheidEnum


def _persoon_request_discriminator_key(data: Any) -> str:
    """Pick the right create/update schema based on user scopes."""
    user = current_user.get()
    if user and "personen:write" in user.scopes:
        return "admin"
    return "basic"


def _persoon_response_discriminator_key(data: Any) -> str:
    """Pick the right response schema based on zichtbaarheid + user scopes."""
    user = current_user.get()

    if isinstance(data, dict):
        zichtbaarheid = data.get("zichtbaarheid", ZichtbaarheidEnum.publiek)
    else:
        zichtbaarheid = getattr(data, "zichtbaarheid", ZichtbaarheidEnum.publiek)

    # Publiek → always full
    if zichtbaarheid == ZichtbaarheidEnum.publiek:
        return "full"

    # Privaat + user has personen:read scope → full
    if user and "personen:read" in user.scopes:
        return "full"

    # Privaat + user has personen:read-basic scope → full (can view basic info)
    if user and "personen:read-basic" in user.scopes:
        return "full"

    # Otherwise → anoniem
    return "anoniem"