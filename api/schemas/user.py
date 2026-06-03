from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class UserOut(BaseModel):
    id: int
    telegram_id: int
    full_name: str
    phone: Optional[str]
    username: Optional[str]
    language: str
    created_at: datetime
    bookings_count: int = 0
    last_visit: Optional[datetime] = None

    class Config:
        from_attributes = True
