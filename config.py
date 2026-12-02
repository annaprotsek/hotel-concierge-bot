"""Settings loaded from environment variables (.env)."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent


@dataclass(frozen=True)
class Settings:
    telegram_token: str
    groq_api_key: str
    groq_model: str
    admin_chat_id: int | None
    db_path: Path
    knowledge_base_path: Path
    google_sheet_id: str | None
    google_credentials_file: str | None


def _optional_int(value: str | None) -> int | None:
    value = (value or "").strip()
    return int(value) if value else None


def load_settings() -> Settings:
    return Settings(
        telegram_token=os.getenv("TELEGRAM_BOT_TOKEN", ""),
        groq_api_key=os.getenv("GROQ_API_KEY", ""),
        groq_model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        admin_chat_id=_optional_int(os.getenv("ADMIN_CHAT_ID")),
        db_path=Path(os.getenv("DB_PATH", BASE_DIR / "bookings.db")),
        knowledge_base_path=Path(
            os.getenv("KNOWLEDGE_BASE", BASE_DIR / "knowledge_base.md")
        ),
        google_sheet_id=os.getenv("GOOGLE_SHEET_ID") or None,
        google_credentials_file=os.getenv("GOOGLE_CREDENTIALS_FILE") or None,
    )
