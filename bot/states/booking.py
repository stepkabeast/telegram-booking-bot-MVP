"""FSM states for the booking flow."""
from aiogram.fsm.state import State, StatesGroup


class BookingFlow(StatesGroup):
    choosing_service = State()
    choosing_staff = State()
    choosing_date = State()
    choosing_time = State()
    confirming = State()


class Onboarding(StatesGroup):
    choosing_language = State()
    asking_phone = State()
