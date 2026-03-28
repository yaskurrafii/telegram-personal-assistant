import google.generativeai as genai

from bot.config import settings
from bot.database import conversations_col

genai.configure(api_key=settings.gemini_api_key)

SYSTEM_PROMPT = (
    "Kamu adalah asisten pribadi yang santai dan ramah di chat Telegram. "
    "Selalu jawab pake bahasa Indonesia gaul/slang yang natural, kayak ngobrol "
    "sama temen deket. Pake 'gue', 'lu', 'gak', 'udah', 'banget', 'sih', "
    "'dong', 'nih', 'wkwk', dll sesuai konteks. Jangan terlalu kaku atau formal. "
    "Tetap informatif dan helpful tapi dengan gaya santai. "
    "Pake markdown formatting kalo perlu biar rapi. "
    "Kalo user minta set reminder, catat note, atau log pengeluaran, kasih tau "
    "mereka bisa pake command bot yang udah tersedia."
)

MAX_HISTORY_MESSAGES = 20

model = genai.GenerativeModel(
    model_name="gemini-3-flash-preview",
    system_instruction=SYSTEM_PROMPT,
)


async def get_conversation_history(user_id: int) -> list[dict]:
    doc = await conversations_col.find_one({"user_id": user_id})
    if doc and "history" in doc:
        return doc["history"][-MAX_HISTORY_MESSAGES:]
    return []


async def save_conversation_history(user_id: int, history: list[dict]) -> None:
    trimmed = history[-MAX_HISTORY_MESSAGES:]
    await conversations_col.update_one(
        {"user_id": user_id},
        {"$set": {"history": trimmed}},
        upsert=True,
    )


async def clear_conversation_history(user_id: int) -> None:
    await conversations_col.delete_one({"user_id": user_id})


async def chat(user_id: int, message: str) -> str:
    history = await get_conversation_history(user_id)

    gemini_history = []
    for entry in history:
        gemini_history.append({"role": entry["role"], "parts": [entry["text"]]})

    chat_session = model.start_chat(history=gemini_history)
    response = await chat_session.send_message_async(message)

    history.append({"role": "user", "text": message})
    history.append({"role": "model", "text": response.text})
    await save_conversation_history(user_id, history)

    return response.text
