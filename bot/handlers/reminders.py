from datetime import timezone

from telegram import Update
from telegram.ext import ContextTypes

from bot.services.reminder import (
    parse_time,
    schedule_reminder,
    get_user_reminders,
    delete_reminder,
)


async def remind_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args or len(context.args) < 2:
        await update.message.reply_text(
            "Cara pake: `/remind <waktu> <pesan>`\n"
            "Contoh:\n"
            "  `/remind 30m Beli sayur`\n"
            "  `/remind 2h Cek oven`\n"
            "  `/remind 2026-03-29T14:00 Meeting tim`",
            parse_mode="Markdown",
        )
        return

    time_str = context.args[0]

    # Support two-part datetime like "2026-03-29 14:00"
    message_start = 1
    if len(context.args) >= 3:
        combined = f"{context.args[0]} {context.args[1]}"
        test_time = parse_time(combined)
        if test_time and ":" in context.args[1]:
            time_str = combined
            message_start = 2

    trigger_time = parse_time(time_str)
    if not trigger_time:
        await update.message.reply_text(
            "Gue gak ngerti waktunya nih. Pake format kayak `30m`, `2h`, "
            "`1d12h`, atau `2026-03-29T14:00` ya.",
            parse_mode="Markdown",
        )
        return

    message = " ".join(context.args[message_start:])
    if not message:
        await update.message.reply_text("Kasih pesan pengingatnya dong.")
        return

    reminder_id = await schedule_reminder(
        context.bot,
        update.effective_chat.id,
        update.effective_user.id,
        trigger_time,
        message,
    )

    local_str = trigger_time.strftime("%Y-%m-%d %H:%M UTC")
    await update.message.reply_text(
        f"Pengingat udah dipasang buat *{local_str}*\n"
        f"Pesan: {message}\n"
        f"ID: `{reminder_id}`",
        parse_mode="Markdown",
    )


async def reminders_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    reminders = await get_user_reminders(update.effective_user.id)
    if not reminders:
        await update.message.reply_text("Lu belum punya pengingat aktif.")
        return

    lines = ["*Pengingat lu:*\n"]
    for r in reminders:
        t = r["trigger_time"]
        if t.tzinfo is None:
            t = t.replace(tzinfo=timezone.utc)
        time_str = t.strftime("%Y-%m-%d %H:%M UTC")
        lines.append(f"• {r['message']}\n  _{time_str}_ — ID: `{r['_id']}`\n")

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def delreminder_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text("Cara pake: `/delreminder <id>`", parse_mode="Markdown")
        return

    reminder_id = context.args[0]
    try:
        deleted = await delete_reminder(reminder_id, update.effective_user.id)
    except Exception:
        deleted = False

    if deleted:
        await update.message.reply_text("Pengingat udah dihapus.")
    else:
        await update.message.reply_text("Pengingat gak ketemu atau udah lewat.")
