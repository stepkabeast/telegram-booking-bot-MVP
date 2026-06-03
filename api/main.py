"""FastAPI application entry point."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.config import get_settings
from api.auth.router import router as auth_router
from api.routers.services import router as services_router
from api.routers.staff import router as staff_router
from api.routers.working_hours import router as wh_router
from api.routers.bookings import router as bookings_router
from api.routers.users import router as users_router
from api.routers.payments import router as payments_router
from api.routers.calendar import router as calendar_router

settings = get_settings()

app = FastAPI(title="Telegram Booking Bot API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"name": "telegram-booking-bot-api", "status": "ok"}


app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(services_router, prefix="/api/services", tags=["services"])
app.include_router(staff_router, prefix="/api/staff", tags=["staff"])
app.include_router(wh_router, prefix="/api/working-hours", tags=["working-hours"])
app.include_router(bookings_router, prefix="/api/bookings", tags=["bookings"])
app.include_router(users_router, prefix="/api/users", tags=["users"])
app.include_router(payments_router, prefix="/api/payments", tags=["payments"])
app.include_router(calendar_router, prefix="/api/calendar", tags=["calendar"])
