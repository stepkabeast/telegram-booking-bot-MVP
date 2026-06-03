from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class StaffBase(BaseModel):
    name: str
    specialization: Optional[str] = None
    is_active: bool = True


class StaffCreate(StaffBase):
    pass


class StaffUpdate(BaseModel):
    name: Optional[str] = None
    specialization: Optional[str] = None
    is_active: Optional[bool] = None


class StaffOut(StaffBase):
    id: int

    class Config:
        from_attributes = True
