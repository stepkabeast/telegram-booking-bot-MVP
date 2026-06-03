from __future__ import annotations

from datetime import date, datetime, time
from typing import Optional

from pydantic import BaseModel


class BookingOut(BaseModel):
    id: int
    user_id: int
    service_id: int
    staff_id: Optional[int]
    date: date
    start_time: time
    end_time: time
    status: str
    payment_status: str
    payment_id: Optional[str]
    reminder_sent: bool
    notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class BookingDetail(BookingOut):
    user_full_name: Optional[str] = None
    user_phone: Optional[str] = None
    user_telegram_username: Optional[str] = None
    service_name: Optional[str] = None
    staff_name: Optional[str] = None


class BookingStatusUpdate(BaseModel):
    status: str  # confirmed | cancelled | completed | no_show


class BookingStats(BaseModel):
    total_bookings: int
    confirmed_bookings: int
    cancelled_bookings: int
    revenue: float
    cancellation_rate: float
    popular_services: list[dict]
    bookings_per_day: list[dict]
