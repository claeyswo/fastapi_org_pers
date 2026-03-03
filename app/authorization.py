from typing import List, Optional

from fastapi import Depends, HTTPException, status

from app.actions import ResourceAction
from app.auth import User, get_current_user
from app.dependencies import current_resource


def require(
    allowed_scopes: List[str],
    action: Optional[ResourceAction] = None,
):
    """
    Dependency factory for authorization.

    Usage:
        dependencies=[Depends(require(["personen:read"], ResourceAction.READ))]

    Steps:
        1. Authenticate the user
        2. Check if the user has at least one of the allowed scopes
        3. If an action is specified and a model is loaded in current_resource,
           call can_<action>(user) on the model
    """

    async def _authorize(user: User = Depends(get_current_user)) -> User:
        # Allow if user has no scopes at all (unauthenticated)
        if not user.username:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Niet geauthenticeerd",
            )

        # Scope-based check
        if allowed_scopes and not any(
            scope in user.scopes for scope in allowed_scopes
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Onvoldoende rechten",
            )

        # Model-level action check
        if action is not None:
            model = current_resource.get()
            if model is not None:
                action_method = getattr(model, f"can_{action.value}", None)
                if action_method is None:
                    raise HTTPException(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        detail=f"Autorisatie voor actie '{action.value}' niet geïmplementeerd op {type(model).__name__}",
                    )
                if not action_method(user):
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail=f"Geen toegang voor actie: {action.value}",
                    )

        return user

    return _authorize