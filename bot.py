"""Riverside Hotel AI concierge — Telegram bot.

Guests can ask questions (answered by an LLM from the hotel's knowledge base)
and send a booking request through a short step-by-step form.
Run:  python bot.py
"""

import asyncio
import logging
from datetime import date
from html import escape

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ChatAction, ParseMode
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    BufferedInputFile,
    CallbackQuery,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

import booking_rules as rules
from concierge_ai import Concierge
from config import load_settings
from sheets import make_exporter
from storage import Booking, BookingStorage
from texts import all_variants, lang_of, t

log = logging.getLogger("concierge")
router = Router()

settings = load_settings()
storage = BookingStorage(settings.db_path)
sheets = make_exporter(settings.google_sheet_id, settings.google_credentials_file)
concierge: Concierge | None = None  # created in main(), needs the API key


class BookingForm(StatesGroup):
    name = State()
    checkin = State()
    nights = State()
    guests = State()
    room = State()
    contact = State()
    confirm = State()


# ---------- keyboards ----------

def main_menu(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "btn_book"))],
            [KeyboardButton(text=t(lang, "btn_ask")), KeyboardButton(text=t(lang, "btn_contacts"))],
        ],
        resize_keyboard=True,
    )


def share_phone_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t(lang, "btn_share_phone"), request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def rooms_keyboard():
    builder = InlineKeyboardBuilder()
    for room in rules.ROOMS.values():
        builder.button(
            text=f"{room.name} · {room.price_per_night} UAH · up to {room.max_guests}",
            callback_data=f"room:{room.code}",
        )
    builder.adjust(1)
    return builder.as_markup()


def confirm_keyboard(lang: str):
    builder = InlineKeyboardBuilder()
    builder.button(text=t(lang, "btn_confirm"), callback_data="booking:confirm")
    builder.button(text=t(lang, "btn_cancel"), callback_data="booking:cancel")
    return builder.as_markup()


# ---------- helpers ----------

def user_lang(message_or_call) -> str:
    return lang_of(message_or_call.from_user.language_code)


def summary_text(lang: str, data: dict) -> str:
    checkin = date.fromisoformat(data["checkin"])
    checkout = rules.checkout_date(checkin, data["nights"])
    return t(
        lang,
        "summary",
        name=escape(data["name"]),
        checkin=checkin.strftime("%d.%m.%Y"),
        checkout=checkout.strftime("%d.%m.%Y"),
        nights=data["nights"],
        guests=data["guests"],
        room=rules.ROOMS[data["room"]].name,
        total=f"{rules.estimate_total(data['room'], data['nights']):,}".replace(",", " "),
        contact=escape(data["contact"]),
    )


def is_admin(message: Message) -> bool:
    return settings.admin_chat_id is not None and message.chat.id == settings.admin_chat_id


# ---------- commands and menu ----------

@router.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()
    lang = user_lang(message)
    await message.answer(
        t(lang, "start", name=escape(message.from_user.first_name or "")),
        reply_markup=main_menu(lang),
    )


@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext):
    lang = user_lang(message)
    if await state.get_state() is None:
        await message.answer(t(lang, "nothing_to_cancel"), reply_markup=main_menu(lang))
        return
    await state.clear()
    await message.answer(t(lang, "cancelled"), reply_markup=main_menu(lang))


@router.message(Command("myid"))
async def my_id(message: Message):
    """Helps the hotel owner find the chat id to put into ADMIN_CHAT_ID."""
    await message.answer(f"Chat ID: <code>{message.chat.id}</code>")


@router.message(Command("bookings"))
async def list_bookings(message: Message):
    lang = user_lang(message)
    if not is_admin(message):
        await message.answer(t(lang, "admin_only"))
        return
    rows = storage.latest(10)
    if not rows:
        await message.answer(t(lang, "no_bookings"))
        return
    lines = [
        f"#{r['id']} · {escape(r['full_name'])} · {r['checkin']} · {r['nights']}n · "
        f"{r['room']} · {escape(r['contact'])}"
        for r in rows
    ]
    await message.answer("\n".join(lines))


@router.message(Command("export"))
async def export_bookings(message: Message):
    if not is_admin(message):
        await message.answer(t(user_lang(message), "admin_only"))
        return
    await message.answer_document(
        BufferedInputFile(storage.export_csv(), filename="bookings.csv")
    )


@router.message(StateFilter(None), F.text.in_(all_variants("btn_contacts")))
async def contacts(message: Message):
    lang = user_lang(message)
    await message.answer(t(lang, "contacts"), reply_markup=main_menu(lang))


@router.message(StateFilter(None), F.text.in_(all_variants("btn_ask")))
async def ask(message: Message):
    await message.answer(t(user_lang(message), "ask_prompt"))


# ---------- booking form ----------

@router.message(StateFilter(None), F.text.in_(all_variants("btn_book")))
@router.message(StateFilter(None), Command("book"))
async def booking_start(message: Message, state: FSMContext):
    lang = user_lang(message)
    await state.set_state(BookingForm.name)
    await state.update_data(lang=lang)
    await message.answer(t(lang, "book_name"))


@router.message(BookingForm.name, F.text)
async def booking_name(message: Message, state: FSMContext):
    lang = (await state.get_data())["lang"]
    await state.update_data(name=message.text.strip()[:100])
    await state.set_state(BookingForm.checkin)
    await message.answer(t(lang, "book_checkin"))


@router.message(BookingForm.checkin, F.text)
async def booking_checkin(message: Message, state: FSMContext):
    lang = (await state.get_data())["lang"]
    try:
        checkin = rules.parse_checkin(message.text)
    except rules.ValidationError as error:
        await message.answer(t(lang, error.text_key))
        return
    await state.update_data(checkin=checkin.isoformat())
    await state.set_state(BookingForm.nights)
    await message.answer(t(lang, "book_nights"))


@router.message(BookingForm.nights, F.text)
async def booking_nights(message: Message, state: FSMContext):
    lang = (await state.get_data())["lang"]
    try:
        nights = rules.parse_nights(message.text)
    except rules.ValidationError as error:
        await message.answer(t(lang, error.text_key))
        return
    await state.update_data(nights=nights)
    await state.set_state(BookingForm.guests)
    await message.answer(t(lang, "book_guests"))


@router.message(BookingForm.guests, F.text)
async def booking_guests(message: Message, state: FSMContext):
    lang = (await state.get_data())["lang"]
    try:
        guests = rules.parse_guests(message.text)
    except rules.ValidationError as error:
        await message.answer(t(lang, error.text_key))
        return
    await state.update_data(guests=guests)
    await state.set_state(BookingForm.room)
    await message.answer(t(lang, "book_room"), reply_markup=rooms_keyboard())


@router.callback_query(BookingForm.room, F.data.startswith("room:"))
async def booking_room(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data["lang"]
    room_code = call.data.split(":", 1)[1]
    try:
        room = rules.check_room_fits(room_code, data["guests"])
    except (rules.ValidationError, KeyError):
        max_guests = rules.ROOMS.get(room_code, rules.ROOMS["standard"]).max_guests
        await call.answer(t(lang, "room_too_small", max=max_guests), show_alert=True)
        return
    await state.update_data(room=room.code)
    await state.set_state(BookingForm.contact)
    await call.message.edit_reply_markup(reply_markup=None)
    await call.message.answer(t(lang, "book_contact"), reply_markup=share_phone_keyboard(lang))
    await call.answer()


@router.message(BookingForm.contact, F.contact)
async def booking_contact_shared(message: Message, state: FSMContext):
    await _save_contact(message, state, message.contact.phone_number)


@router.message(BookingForm.contact, F.text)
async def booking_contact_typed(message: Message, state: FSMContext):
    lang = (await state.get_data())["lang"]
    try:
        contact = rules.parse_contact(message.text)
    except rules.ValidationError as error:
        await message.answer(t(lang, error.text_key))
        return
    await _save_contact(message, state, contact)


async def _save_contact(message: Message, state: FSMContext, contact: str):
    await state.update_data(contact=contact)
    data = await state.get_data()
    lang = data["lang"]
    await state.set_state(BookingForm.confirm)
    await message.answer(t(lang, "almost_done"), reply_markup=main_menu(lang))
    await message.answer(
        f"{t(lang, 'summary_title')}\n\n{summary_text(lang, data)}",
        reply_markup=confirm_keyboard(lang),
    )


@router.callback_query(BookingForm.confirm, F.data == "booking:confirm")
async def booking_confirm(call: CallbackQuery, state: FSMContext, bot: Bot):
    data = await state.get_data()
    lang = data["lang"]
    booking = storage.add(
        Booking(
            telegram_user_id=call.from_user.id,
            telegram_username=call.from_user.username or "",
            full_name=data["name"],
            checkin=data["checkin"],
            nights=data["nights"],
            guests=data["guests"],
            room=rules.ROOMS[data["room"]].name,
            contact=data["contact"],
            estimated_total=rules.estimate_total(data["room"], data["nights"]),
            language=lang,
        )
    )
    await state.clear()
    await call.message.edit_reply_markup(reply_markup=None)
    await call.message.answer(t(lang, "confirmed", id=booking.id), reply_markup=main_menu(lang))
    await call.answer()

    if sheets:
        try:
            await asyncio.to_thread(sheets.append, booking)
        except Exception:
            log.exception("Could not copy booking #%s to Google Sheets", booking.id)

    if settings.admin_chat_id:
        user = f"@{call.from_user.username}" if call.from_user.username else str(call.from_user.id)
        await bot.send_message(
            settings.admin_chat_id,
            t("en", "admin_new", id=booking.id, summary=summary_text("en", data), user=user),
        )


@router.callback_query(BookingForm.confirm, F.data == "booking:cancel")
async def booking_cancel(call: CallbackQuery, state: FSMContext):
    lang = (await state.get_data())["lang"]
    await state.clear()
    await call.message.edit_reply_markup(reply_markup=None)
    await call.message.answer(t(lang, "cancelled"), reply_markup=main_menu(lang))
    await call.answer()


# ---------- free questions → AI ----------

@router.message(StateFilter(None), F.text)
async def ai_answer(message: Message, bot: Bot):
    lang = user_lang(message)
    await bot.send_chat_action(message.chat.id, ChatAction.TYPING)
    try:
        reply = await concierge.answer(message.from_user.id, message.text[:1000])
    except Exception:
        log.exception("AI request failed")
        reply = t(lang, "ai_error")
    await message.answer(escape(reply), reply_markup=main_menu(lang))


async def main() -> None:
    global concierge
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if not settings.telegram_token or not settings.groq_api_key:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN and GROQ_API_KEY in the .env file (see .env.example).")
    concierge = Concierge(settings.groq_api_key, settings.groq_model, settings.knowledge_base_path)
    bot = Bot(settings.telegram_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_router(router)
    log.info("Bot started. Google Sheets: %s", "on" if sheets else "off")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
