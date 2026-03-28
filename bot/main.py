import logging

from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
)

from bot.config import settings
from bot.handlers.start import start_command, help_command
from bot.handlers.chat import chat_message, clear_command
from bot.handlers.reminders import remind_command, reminders_command, delreminder_command
from bot.handlers.notes import (
    note_command,
    notes_command,
    delnote_command,
    todo_command,
    todos_command,
    done_command,
)
from bot.handlers.expenses import expense_command, expenses_command, summary_command
from bot.services.reminder import restore_reminders

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def main() -> None:
    app = ApplicationBuilder().token(settings.telegram_bot_token).build()

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))

    app.add_handler(CommandHandler("clear", clear_command))

    app.add_handler(CommandHandler("remind", remind_command))
    app.add_handler(CommandHandler("reminders", reminders_command))
    app.add_handler(CommandHandler("delreminder", delreminder_command))

    app.add_handler(CommandHandler("note", note_command))
    app.add_handler(CommandHandler("notes", notes_command))
    app.add_handler(CommandHandler("delnote", delnote_command))
    app.add_handler(CommandHandler("todo", todo_command))
    app.add_handler(CommandHandler("todos", todos_command))
    app.add_handler(CommandHandler("done", done_command))

    app.add_handler(CommandHandler("expense", expense_command))
    app.add_handler(CommandHandler("expenses", expenses_command))
    app.add_handler(CommandHandler("summary", summary_command))

    # Plain text messages go to Gemini AI chat (must be last)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat_message))

    app.post_init = restore_reminders

    logger.info("Bot starting...")
    app.run_polling()


if __name__ == "__main__":
    main()
