from datetime import datetime
from zoneinfo import ZoneInfo


def get_system_fields() -> dict:
    """Return system field values for the current request."""
    from app.dependencies import current_user

    user = current_user.get()
    return {
        "updated_at": datetime.now(ZoneInfo("Europe/Brussels")),
        "updated_by": user.username if user and user.username else "ongekend",
    }


def apply_system_fields(orm_object) -> None:
    """Set system fields on an existing ORM object."""
    fields = get_system_fields()
    orm_object.updated_at = fields["updated_at"]
    orm_object.updated_by = fields["updated_by"]