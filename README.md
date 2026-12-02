# Hotel AI Concierge — Telegram Bot

A Telegram bot that works as a **24/7 virtual concierge for a hotel**. Guests ask questions in any language and get instant answers from the hotel's own information, and they can send a **booking request** through a short guided form. Every request is saved to a database, can be exported to Excel/CSV, optionally copied to **Google Sheets**, and is sent to the staff chat right away.

> Portfolio project. The hotel ("Riverside Boutique Hotel") and all its data are fictional — replace `knowledge_base.md` with any real business's information and the bot works for it.

## What it does

**For guests**
- Answers questions about check-in, rooms, prices, breakfast, parking, pets, cancellation and more — using only the hotel's knowledge base, so it does not invent facts
- Replies in the guest's language (Ukrainian / English interface, AI answers in any language)
- Remembers the last few messages, so follow-up questions work ("and for a child?")
- Booking form: name → check-in date → nights → guests → room → phone or email → confirmation
- Validates every step: date format, no past dates, nights 1–30, room capacity, phone/email format
- Shows an estimated total before confirming
- `/book` — start a booking request, `/cancel` — cancel the form at any step

**For hotel staff**
- Instant notification in the staff chat for each new booking request
- `/bookings` — last 10 requests, `/export` — all requests as a CSV file (opens in Excel)
- Optional automatic copy of every request to a Google Sheet

## Tech stack

| Part | Technology |
|---|---|
| Bot framework | Python, aiogram 3 (async, finite-state machine for the form) |
| AI | Groq API (`openai/gpt-oss-120b`), knowledge-base grounded prompt |
| Storage | SQLite + CSV export |
| Integrations | Google Sheets (gspread, optional) |
| Tests | pytest — 34 tests for validation, storage and prompt building |

## Project structure

```
bot.py              Telegram handlers, booking form, admin commands
concierge_ai.py     AI answers grounded in the knowledge base, short chat memory
booking_rules.py    Rooms, validation, price calculation (pure logic, fully tested)
storage.py          SQLite storage and CSV export
sheets.py           Optional Google Sheets export
texts.py            Ukrainian and English interface texts
knowledge_base.md   Hotel information the AI answers from
tests/              pytest test suite
```

## Run it

1. Create a bot with [@BotFather](https://t.me/BotFather) and copy the token.
2. Get a free API key at [console.groq.com/keys](https://console.groq.com/keys).
3. Install and configure:

Windows (PowerShell):

```powershell
git clone https://github.com/annaprotsek/hotel-concierge-bot.git
cd hotel-concierge-bot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

macOS / Linux:

```bash
git clone https://github.com/annaprotsek/hotel-concierge-bot.git
cd hotel-concierge-bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

4. Put `TELEGRAM_BOT_TOKEN` and `GROQ_API_KEY` into `.env`.
5. Start: `python bot.py`, then open your bot in Telegram and send `/start`.
6. Staff notifications: send `/myid` to the bot, put that number into `ADMIN_CHAT_ID` in `.env`, restart.

Run the tests (pytest is already in `requirements.txt`):

```bash
python -m pytest
```

### Optional: Google Sheets

Create a Google Cloud service account, download its JSON key, share your sheet with the service account's email, then set `GOOGLE_SHEET_ID` and `GOOGLE_CREDENTIALS_FILE` in `.env`. New requests will be added as rows.

## Adapting it for another business

Replace `knowledge_base.md` with the business's information, adjust rooms and prices in `booking_rules.py` and texts in `texts.py`. The same structure fits restaurants (table reservations), clinics (appointment requests), salons, rentals and tours.

## Author

Anna Protsyk — AI chatbot & automation developer. Available for freelance work on [Upwork](https://www.upwork.com/freelancers/~0189956dd201136748).
