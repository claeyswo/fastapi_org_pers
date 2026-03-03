from datetime import datetime

from pydantic import BaseModel


class SystemFields(BaseModel):
    updated_at: datetime
    updated_by: str