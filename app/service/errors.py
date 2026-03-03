from sqlalchemy.exc import IntegrityError


class ConflictError(Exception):
    """A uniqueness or FK constraint was violated."""

    def __init__(self, detail: str):
        self.detail = detail
        super().__init__(detail)


class ReferencedNotFoundError(Exception):
    """A foreign key reference points to a non-existent row."""

    def __init__(self, detail: str):
        self.detail = detail
        super().__init__(detail)


def handle_integrity_error(exc: IntegrityError) -> Exception:
    """Translate a SQLAlchemy IntegrityError into a domain exception.

    SQLite and PostgreSQL report constraint violations differently.
    This function normalises both into clean domain exceptions.
    """
    msg = str(exc.orig).lower()

    # ── Uniqueness violations ────────────────────────────────────────
    # SQLite:     "UNIQUE constraint failed: persoon.voornaam"
    # PostgreSQL: 'duplicate key value violates unique constraint "persoon_voornaam_key"'
    if "unique" in msg or "duplicate key" in msg:
        return ConflictError(_extract_conflict_detail(msg))

    # ── FK violations ────────────────────────────────────────────────
    # SQLite:     "FOREIGN KEY constraint failed"
    # PostgreSQL: 'insert or update on table ... violates foreign key constraint'
    if "foreign key" in msg:
        return ReferencedNotFoundError(_extract_fk_detail(msg))

    # ── Fallback ─────────────────────────────────────────────────────
    return exc


def _extract_conflict_detail(msg: str) -> str:
    # SQLite: "unique constraint failed: persoon.voornaam"
    if "failed:" in msg:
        field = msg.split("failed:")[-1].strip()
        return f"Waarde bestaat reeds: {field}"
    # PostgreSQL: extract constraint name
    if "unique constraint" in msg:
        return "Waarde bestaat reeds (unieke constraint geschonden)"
    return "Waarde bestaat reeds"


def _extract_fk_detail(msg: str) -> str:
    return "Verwijzing naar onbestaande resource"