from pydantic import BaseModel


class ErrorResponse(BaseModel):
    detail: str


GENERIC_RESPONSES = {
    401: {
        "description": "Niet geauthenticeerd",
        "model": ErrorResponse,
        "content": {
            "application/json": {
                "example": {"detail": "Niet geauthenticeerd"},
            },
        },
    },
    403: {
        "description": "Geen toegang",
        "model": ErrorResponse,
        "content": {
            "application/json": {
                "example": {"detail": "Onvoldoende rechten"},
            },
        },
    },
    404: {
        "description": "Niet gevonden",
        "model": ErrorResponse,
        "content": {
            "application/json": {
                "example": {"detail": "Resource niet gevonden"},
            },
        },
    },
}