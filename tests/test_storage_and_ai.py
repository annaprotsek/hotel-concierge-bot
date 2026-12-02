from pathlib import Path

from concierge_ai import Concierge, build_system_prompt
from storage import Booking, BookingStorage
from texts import TEXTS, all_variants, lang_of, t

KB_PATH = Path(__file__).parent.parent / "knowledge_base.md"


def make_booking(**overrides) -> Booking:
    data = dict(
        telegram_user_id=42,
        telegram_username="guest",
        full_name="Олена Коваль",
        checkin="2026-12-24",
        nights=2,
        guests=2,
        room="Deluxe",
        contact="+380501234567",
        estimated_total=7800,
        language="uk",
    )
    data.update(overrides)
    return Booking(**data)


def test_storage_add_and_latest(tmp_path):
    storage = BookingStorage(tmp_path / "test.db")
    first = storage.add(make_booking())
    second = storage.add(make_booking(full_name="John Smith", language="en"))
    assert (first.id, second.id) == (1, 2)
    latest = storage.latest()
    assert [row["full_name"] for row in latest] == ["John Smith", "Олена Коваль"]
    assert latest[0]["status"] == "new"


def test_export_csv_opens_in_excel(tmp_path):
    storage = BookingStorage(tmp_path / "test.db")
    storage.add(make_booking())
    csv_bytes = storage.export_csv()
    assert csv_bytes.startswith(b"\xef\xbb\xbf")  # BOM for Excel
    text = csv_bytes.decode("utf-8-sig")
    assert text.splitlines()[0].startswith("id,created_at,status,full_name")
    assert "Олена Коваль" in text


def test_system_prompt_contains_knowledge_base():
    prompt = build_system_prompt(KB_PATH.read_text(encoding="utf-8"))
    assert "Check-in: from 14:00" in prompt
    assert "Never invent prices" in prompt


def test_history_is_limited_and_included():
    concierge = Concierge("test-key", "test-model", KB_PATH)
    for i in range(10):
        concierge.history[1].append({"role": "user", "content": f"q{i}"})
    messages = concierge.build_messages(1, "Is breakfast included?")
    assert messages[0]["role"] == "system"
    assert messages[-1]["content"] == "Is breakfast included?"
    assert len(messages) == 1 + 6 + 1  # system + last 6 history messages + question


def test_texts_have_same_keys_in_every_language():
    assert set(TEXTS["en"]) == set(TEXTS["uk"])


def test_language_detection_and_buttons():
    assert lang_of("uk") == "uk"
    assert lang_of("en-US") == "en"
    assert lang_of(None) == "en"
    assert all_variants("btn_book") == {"🛏 Book a room", "🛏 Забронювати номер"}
    assert "Riverside" in t("uk", "start", name="Аня")
