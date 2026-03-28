from datetime import datetime, timezone

from bson import ObjectId
from telegram import Update
from telegram.ext import ContextTypes

from bot.database import notes_col, todos_col


# ── Notes ──────────────────────────────────────────────────────────────


async def note_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text("Cara pake: `/note <teks>`", parse_mode="Markdown")
        return

    text = " ".join(context.args)
    doc = {
        "user_id": update.effective_user.id,
        "text": text,
        "created_at": datetime.now(timezone.utc),
    }
    result = await notes_col.insert_one(doc)
    await update.message.reply_text(
        f"Catatan udah disimpen! ID: `{result.inserted_id}`", parse_mode="Markdown"
    )


async def notes_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cursor = notes_col.find({"user_id": update.effective_user.id}).sort("created_at", -1)
    notes = await cursor.to_list(length=50)

    if not notes:
        await update.message.reply_text("Lu belum punya catatan nih.")
        return

    lines = ["*Catatan lu:*\n"]
    for n in notes:
        date_str = n["created_at"].strftime("%Y-%m-%d %H:%M")
        lines.append(f"• {n['text']}\n  _{date_str}_ — ID: `{n['_id']}`\n")

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def delnote_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text("Cara pake: `/delnote <id>`", parse_mode="Markdown")
        return

    try:
        result = await notes_col.delete_one(
            {"_id": ObjectId(context.args[0]), "user_id": update.effective_user.id}
        )
    except Exception:
        result = None

    if result and result.deleted_count:
        await update.message.reply_text("Catatan udah dihapus.")
    else:
        await update.message.reply_text("Catatan gak ketemu.")


# ── To-Do ──────────────────────────────────────────────────────────────


async def todo_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text("Cara pake: `/todo <teks>`", parse_mode="Markdown")
        return

    text = " ".join(context.args)
    doc = {
        "user_id": update.effective_user.id,
        "text": text,
        "done": False,
        "created_at": datetime.now(timezone.utc),
    }
    result = await todos_col.insert_one(doc)
    await update.message.reply_text(
        f"To-do udah ditambahin! ID: `{result.inserted_id}`", parse_mode="Markdown"
    )


async def todos_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cursor = todos_col.find({"user_id": update.effective_user.id}).sort("created_at", 1)
    items = await cursor.to_list(length=100)

    if not items:
        await update.message.reply_text("Daftar to-do lu masih kosong nih.")
        return

    lines = ["*Daftar to-do lu:*\n"]
    for item in items:
        check = "✅" if item["done"] else "⬜"
        lines.append(f"{check} {item['text']}  — ID: `{item['_id']}`")

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def done_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text("Cara pake: `/done <id>`", parse_mode="Markdown")
        return

    try:
        result = await todos_col.update_one(
            {"_id": ObjectId(context.args[0]), "user_id": update.effective_user.id},
            {"$set": {"done": True}},
        )
    except Exception:
        result = None

    if result and result.modified_count:
        await update.message.reply_text("Udah ditandain selesai! ✅")
    else:
        await update.message.reply_text("To-do gak ketemu atau udah selesai sebelumnya.")
