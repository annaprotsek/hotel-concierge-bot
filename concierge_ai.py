"""AI answers grounded in the hotel's knowledge base (via the Groq API)."""

from collections import defaultdict, deque
from pathlib import Path

from groq import AsyncGroq

HISTORY_TURNS = 6  # messages kept per guest, so follow-up questions make sense

SYSTEM_PROMPT = """You are the friendly virtual concierge of a hotel.
Answer guests' questions using ONLY the hotel information below.

Rules:
- Reply in the same language the guest writes in (Ukrainian, English or any other).
- Be short and warm: 1-4 sentences, plain text, no Markdown tables.
- If the answer is not in the hotel information, say you are not sure and that
  reception (24/7, +380 44 000 00 00) will help. Never invent prices, times or services.
- If the guest wants to book a room, give a short answer and suggest the
  "Book a room" button in the menu.
- Do not discuss topics unrelated to the hotel and the guest's stay.

<hotel_information>
{knowledge_base}
</hotel_information>"""


def build_system_prompt(knowledge_base: str) -> str:
    return SYSTEM_PROMPT.format(knowledge_base=knowledge_base.strip())


class Concierge:
    def __init__(self, api_key: str, model: str, knowledge_base_path: Path):
        self.client = AsyncGroq(api_key=api_key)
        self.model = model
        self.system_prompt = build_system_prompt(
            Path(knowledge_base_path).read_text(encoding="utf-8")
        )
        self.history: dict[int, deque] = defaultdict(
            lambda: deque(maxlen=HISTORY_TURNS)
        )

    def build_messages(self, user_id: int, question: str) -> list[dict]:
        return [
            {"role": "system", "content": self.system_prompt},
            *self.history[user_id],
            {"role": "user", "content": question},
        ]

    async def answer(self, user_id: int, question: str) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=self.build_messages(user_id, question),
            temperature=0.3,
            max_tokens=400,
        )
        reply = (response.choices[0].message.content or "").strip()
        self.history[user_id].append({"role": "user", "content": question})
        self.history[user_id].append({"role": "assistant", "content": reply})
        return reply
