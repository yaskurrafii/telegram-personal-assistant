import logging

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from bot.services.formatter import markdown_to_telegram_html
from bot.services.gemini import chat, clear_conversation_history

logger = logging.getLogger(__name__)


async def _send_response(update: Update, text: str) -> None:
    """Convert markdown to Telegram HTML, fall back to plain text on failure."""
    html = markdown_to_telegram_html(text)
    try:
        await update.message.reply_text(html, parse_mode=ParseMode.HTML)
    except Exception:
        await update.message.reply_text(text)


async def chat_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    message_text = update.message.text

    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    try:
        response = await chat(user_id, message_text)
    except Exception as e:
        logger.error("Gemini API error: %s", e)
        await update.message.reply_text(
            "Sori, gue lagi error nih prosesnya. Coba lagi ya."
        )
        return

    await _send_response(update, response)


async def clear_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await clear_conversation_history(update.effective_user.id)
    await update.message.reply_text("Riwayat obrolan udah dihapus! Yuk mulai dari awal.")
