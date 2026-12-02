"""Pure booking logic: rooms, validation and price calculation.

Kept free of Telegram code so it is easy to test.
"""

import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta


@dataclass(frozen=True)
class Room:
    code: str
    name: str
    max_guests: int
    price_per_night: int  # UAH, breakfast included


ROOMS: dict[str, Room] = {
    "standard": Room("standard", "Standard", 2, 2800),
    "deluxe": Room("deluxe", "Deluxe", 3, 3900),
    "suite": Room("suite", "Suite", 4, 6200),
}

MAX_NIGHTS = 30
MAX_GUESTS = 4
MAX_DAYS_AHEAD = 365

PHONE_RE = re.compile(r"^\+?[0-9][0-9\s\-()]{8,18}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


class ValidationError(ValueError):
    """Raised with a text key from texts.py describing what was wrong."""

    def __init__(self, text_key: str):
        super().__init__(text_key)
        self.text_key = text_key


def parse_checkin(value: str, today: date | None = None) -> date:
    today = today or date.today()
    try:
        checkin = datetime.strptime(value.strip(), "%d.%m.%Y").date()
    except ValueError:
        raise ValidationError("bad_date")
    if checkin < today:
        raise ValidationError("past_date")
    if checkin > today + timedelta(days=MAX_DAYS_AHEAD):
        raise ValidationError("far_date")
    return checkin


def parse_int_in_range(value: str, low: int, high: int, error_key: str) -> int:
    try:
        number = int(value.strip())
    except ValueError:
        raise ValidationError(error_key)
    if not low <= number <= high:
        raise ValidationError(error_key)
    return number


def parse_nights(value: str) -> int:
    return parse_int_in_range(value, 1, MAX_NIGHTS, "bad_nights")


def parse_guests(value: str) -> int:
    return parse_int_in_range(value, 1, MAX_GUESTS, "bad_guests")


def parse_contact(value: str) -> str:
    value = value.strip()
    if EMAIL_RE.match(value):
        return value
    if PHONE_RE.match(value) and sum(ch.isdigit() for ch in value) >= 9:
        return value
    raise ValidationError("bad_contact")


def check_room_fits(room_code: str, guests: int) -> Room:
    room = ROOMS[room_code]
    if guests > room.max_guests:
        raise ValidationError("room_too_small")
    return room


def estimate_total(room_code: str, nights: int) -> int:
    return ROOMS[room_code].price_per_night * nights


def checkout_date(checkin: date, nights: int) -> date:
    return checkin + timedelta(days=nights)
