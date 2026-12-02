"""User-facing texts in Ukrainian and English.

The language is picked from the user's Telegram app language:
Ukrainian for "uk", English for everything else.
"""

TEXTS = {
    "en": {
        "start": (
            "Hello, {name}! 👋 I'm the virtual concierge of Riverside Boutique Hotel.\n\n"
            "Ask me anything about the hotel — check-in, rooms, breakfast, parking — "
            "or book a room right here."
        ),
        "btn_ask": "❓ Ask a question",
        "btn_book": "🛏 Book a room",
        "btn_contacts": "📞 Contacts",
        "ask_prompt": "Sure! Type your question and I'll answer.",
        "contacts": (
            "📍 12 Naberezhna St., Kyiv\n"
            "📞 +380 44 000 00 00\n"
            "✉️ hello@riverside-hotel.example\n"
            "Reception is open 24/7."
        ),
        "thinking": "One moment…",
        "ai_error": (
            "Sorry, I can't answer right now. Please try again in a minute "
            "or contact reception: +380 44 000 00 00."
        ),
        "book_name": "Let's book a room! What is your full name?\n\n(Send /cancel to stop at any time.)",
        "book_checkin": "Check-in date? Please use the format DD.MM.YYYY, for example 24.12.2026.",
        "bad_date": "I couldn't read that date. Please use DD.MM.YYYY, for example 24.12.2026.",
        "past_date": "That date is in the past. Please choose a future date.",
        "far_date": "We accept bookings up to one year ahead. Please choose an earlier date.",
        "book_nights": "How many nights? (1–30)",
        "bad_nights": "Please send a number from 1 to 30.",
        "book_guests": "How many guests? (1–4)",
        "bad_guests": "Please send a number from 1 to 4.",
        "book_room": "Which room would you like?",
        "room_too_small": "This room fits up to {max} guests. Please choose another room.",
        "book_contact": (
            "How can we contact you? Send a phone number or email, "
            "or tap the button below to share your phone."
        ),
        "btn_share_phone": "📱 Share my phone",
        "bad_contact": "Please send a valid phone number (e.g. +380501234567) or email.",
        "summary_title": "Please check your booking request:",
        "almost_done": "Almost done!",
        "summary": (
            "👤 {name}\n"
            "📅 {checkin} — {checkout} ({nights} night(s))\n"
            "👥 Guests: {guests}\n"
            "🛏 Room: {room}\n"
            "💰 Estimated total: {total} UAH\n"
            "📞 {contact}"
        ),
        "btn_confirm": "✅ Confirm",
        "btn_cancel": "✖️ Cancel",
        "confirmed": (
            "Thank you! Your request #{id} has been sent to reception. "
            "We will contact you within 30 minutes to confirm availability."
        ),
        "cancelled": "Booking cancelled. Anything else I can help with?",
        "nothing_to_cancel": "There is nothing to cancel.",
        "admin_new": "🆕 New booking request #{id}\n\n{summary}\n\nTelegram: {user}",
        "admin_only": "This command is for hotel staff only.",
        "no_bookings": "No booking requests yet.",
    },
    "uk": {
        "start": (
            "Вітаю, {name}! 👋 Я віртуальний консьєрж Riverside Boutique Hotel.\n\n"
            "Запитайте мене про готель — заселення, номери, сніданок, парковку — "
            "або забронюйте номер просто тут."
        ),
        "btn_ask": "❓ Поставити питання",
        "btn_book": "🛏 Забронювати номер",
        "btn_contacts": "📞 Контакти",
        "ask_prompt": "Звісно! Напишіть своє питання, і я відповім.",
        "contacts": (
            "📍 вул. Набережна, 12, Київ\n"
            "📞 +380 44 000 00 00\n"
            "✉️ hello@riverside-hotel.example\n"
            "Рецепція працює цілодобово."
        ),
        "thinking": "Хвилинку…",
        "ai_error": (
            "Вибачте, зараз не можу відповісти. Спробуйте за хвилину "
            "або зателефонуйте на рецепцію: +380 44 000 00 00."
        ),
        "book_name": "Бронюємо номер! Як вас звати (ім'я та прізвище)?\n\n(Надішліть /cancel, щоб скасувати.)",
        "book_checkin": "Дата заїзду? Формат ДД.ММ.РРРР, наприклад 24.12.2026.",
        "bad_date": "Не вдалося розпізнати дату. Формат ДД.ММ.РРРР, наприклад 24.12.2026.",
        "past_date": "Ця дата вже минула. Оберіть дату в майбутньому.",
        "far_date": "Ми приймаємо бронювання не більше ніж на рік уперед. Оберіть ближчу дату.",
        "book_nights": "Скільки ночей? (1–30)",
        "bad_nights": "Надішліть число від 1 до 30.",
        "book_guests": "Скільки гостей? (1–4)",
        "bad_guests": "Надішліть число від 1 до 4.",
        "book_room": "Який номер бажаєте?",
        "room_too_small": "Цей номер розрахований максимум на {max} гостей. Оберіть інший.",
        "book_contact": (
            "Як з вами зв'язатися? Надішліть телефон або email "
            "чи натисніть кнопку нижче, щоб поділитися номером."
        ),
        "btn_share_phone": "📱 Поділитися номером",
        "bad_contact": "Надішліть коректний телефон (наприклад +380501234567) або email.",
        "summary_title": "Перевірте заявку на бронювання:",
        "almost_done": "Майже готово!",
        "summary": (
            "👤 {name}\n"
            "📅 {checkin} — {checkout} (ночей: {nights})\n"
            "👥 Гостей: {guests}\n"
            "🛏 Номер: {room}\n"
            "💰 Орієнтовна сума: {total} грн\n"
            "📞 {contact}"
        ),
        "btn_confirm": "✅ Підтвердити",
        "btn_cancel": "✖️ Скасувати",
        "confirmed": (
            "Дякуємо! Заявку №{id} передано на рецепцію. "
            "Ми зв'яжемося з вами протягом 30 хвилин, щоб підтвердити наявність номера."
        ),
        "cancelled": "Бронювання скасовано. Чим ще можу допомогти?",
        "nothing_to_cancel": "Немає чого скасовувати.",
        "admin_new": "🆕 Нова заявка №{id}\n\n{summary}\n\nTelegram: {user}",
        "admin_only": "Ця команда лише для персоналу готелю.",
        "no_bookings": "Заявок поки немає.",
    },
}


def lang_of(language_code: str | None) -> str:
    """Pick 'uk' for Ukrainian Telegram users, 'en' for everyone else."""
    return "uk" if (language_code or "").lower().startswith("uk") else "en"


def t(lang: str, key: str, **kwargs) -> str:
    text = TEXTS.get(lang, TEXTS["en"]).get(key) or TEXTS["en"][key]
    return text.format(**kwargs) if kwargs else text


def all_variants(key: str) -> set[str]:
    """Every translation of a button label, used to match button presses."""
    return {texts[key] for texts in TEXTS.values()}
