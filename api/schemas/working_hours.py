from __future__ import annotations

from datetime import time
from typing import Optional

from pydantic import BaseModel, Field


class WorkingHoursIn(BaseModel):
    staff_id: Optional[int] = None
    day_of_week: int = Field(ge=0, le=6)
    start_time: time
    end_time: time
    is_day_off: bool = False


class WorkingHoursOut(WorkingHoursIn):
    id: int

    class Config:
        from_attributes = True


class WorkingHoursBulkUpdate(BaseModel):
    items: list[WorkingHoursIn]
