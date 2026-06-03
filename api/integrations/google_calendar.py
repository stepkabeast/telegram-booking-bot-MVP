"""Google Calendar v3 integration stub.

A real implementation:
1. Builds an OAuth2 consent URL with scope ``https://www.googleapis.com/auth/calendar``.
2. Stores refresh_token in the ``settings`` table.
3. Uses google-api-python-client to insert / delete events on booking events.
"""
from __future__ import annotations

import logging
from urllib.parse import urlencode

from api.config import get_settings

log = logging.getLogger(__name__)


def build_auth_url() -> str:
    settings = get_settings()
    params = {
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": "https://www.googleapis.com/auth/calendar",
        "access_type": "offline",
        "prompt": "consent",
    }
    return f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}"


async def create_event(booking) -> str | None:
    """Insert event into Google Calendar. Returns Google event id."""
    log.info("[stub] would create google calendar event for booking %s", getattr(booking, "id", None))
    return None


async def delete_event(event_id: str) -> None:
    log.info("[stub] would delete google calendar event %s", event_id)


async def sync_confirmed_bookings() -> int:
    """Push all confirmed bookings without a google_calendar_event_id."""
    log.info("[stub] would sync confirmed bookings to Google Calendar")
    return 0
