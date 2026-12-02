from datetime import date

import pytest

import booking_rules as rules

TODAY = date(2026, 12, 2)


def test_parse_checkin_valid():
    assert rules.parse_checkin("24.12.2026", today=TODAY) == date(2026, 12, 24)


def test_parse_checkin_today_is_allowed():
    assert rules.parse_checkin("02.12.2026", today=TODAY) == TODAY


@pytest.mark.parametrize(
    "value, key",
    [
        ("2026-12-24", "bad_date"),
        ("31.02.2027", "bad_date"),
        ("hello", "bad_date"),
        ("01.12.2026", "past_date"),
        ("03.12.2027", "far_date"),
    ],
)
def test_parse_checkin_errors(value, key):
    with pytest.raises(rules.ValidationError) as error:
        rules.parse_checkin(value, today=TODAY)
    assert error.value.text_key == key


@pytest.mark.parametrize("value, expected", [("1", 1), (" 30 ", 30), ("7", 7)])
def test_parse_nights_valid(value, expected):
    assert rules.parse_nights(value) == expected


@pytest.mark.parametrize("value", ["0", "31", "-2", "two", ""])
def test_parse_nights_invalid(value):
    with pytest.raises(rules.ValidationError):
        rules.parse_nights(value)


@pytest.mark.parametrize("value", ["0", "5", "x"])
def test_parse_guests_invalid(value):
    with pytest.raises(rules.ValidationError):
        rules.parse_guests(value)


@pytest.mark.parametrize(
    "value", ["+380501234567", "050 123 45 67", "+1 (555) 123-4567", "anna@example.com"]
)
def test_parse_contact_valid(value):
    assert rules.parse_contact(value) == value.strip()


@pytest.mark.parametrize("value", ["123", "call me", "anna@", "+38050"])
def test_parse_contact_invalid(value):
    with pytest.raises(rules.ValidationError):
        rules.parse_contact(value)


def test_room_capacity():
    assert rules.check_room_fits("suite", 4).code == "suite"
    with pytest.raises(rules.ValidationError):
        rules.check_room_fits("standard", 3)


def test_estimate_total_and_checkout():
    assert rules.estimate_total("deluxe", 3) == 3 * 3900
    assert rules.checkout_date(date(2026, 12, 30), 3) == date(2027, 1, 2)
