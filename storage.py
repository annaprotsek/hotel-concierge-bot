"""Booking storage in SQLite, with CSV export for hotel staff."""

import csv
import io
import sqlite3
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path


@dataclass
class Booking:
    telegram_user_id: int
    telegram_username: str
    full_name: str
    checkin: str  # ISO date, e.g. 2026-12-24
    nights: int
    guests: int
    room: str
    contact: str
    estimated_total: int
    language: str
    id: int | None = None
    created_at: str | None = None
    status: str = "new"


COLUMNS = [
    "id", "created_at", "status", "full_name", "checkin", "nights", "guests",
    "room", "estimated_total", "contact", "telegram_username",
    "telegram_user_id", "language",
]


class BookingStorage:
    def __init__(self, db_path: Path | str):
        self.db_path = str(db_path)
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS bookings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'new',
                    full_name TEXT NOT NULL,
                    checkin TEXT NOT NULL,
                    nights INTEGER NOT NULL CHECK (nights > 0),
                    guests INTEGER NOT NULL CHECK (guests > 0),
                    room TEXT NOT NULL,
                    estimated_total INTEGER NOT NULL,
                    contact TEXT NOT NULL,
                    telegram_username TEXT,
                    telegram_user_id INTEGER NOT NULL,
                    language TEXT
                )
                """
            )

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def add(self, booking: Booking) -> Booking:
        booking.created_at = datetime.now().isoformat(timespec="seconds")
        data = asdict(booking)
        data.pop("id")
        with self._connect() as conn:
            cursor = conn.execute(
                f"INSERT INTO bookings ({', '.join(data)}) "
                f"VALUES ({', '.join('?' for _ in data)})",
                list(data.values()),
            )
            booking.id = cursor.lastrowid
        return booking

    def latest(self, limit: int = 10) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM bookings ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(row) for row in rows]

    def export_csv(self) -> bytes:
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT {', '.join(COLUMNS)} FROM bookings ORDER BY id"
            ).fetchall()
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(COLUMNS)
        writer.writerows([tuple(row) for row in rows])
        # utf-8-sig so Excel opens Cyrillic names correctly
        return buffer.getvalue().encode("utf-8-sig")
