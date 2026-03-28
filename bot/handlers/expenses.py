from datetime import datetime, timezone

from telegram import Update
from telegram.ext import ContextTypes

from bot.services.expense import add_expense, get_recent_expenses, get_monthly_summary


async def expense_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args or len(context.args) < 3:
        await update.message.reply_text(
            "Cara pake: `/expense <nominal> <kategori> <keterangan>`\n"
            "Contoh: `/expense 45000 makan Makan siang di warteg`",
            parse_mode="Markdown",
        )
        return

    try:
        amount = float(context.args[0])
    except ValueError:
        await update.message.reply_text("Nominalnya harus angka ya, misal `45000`.", parse_mode="Markdown")
        return

    category = context.args[1]
    description = " ".join(context.args[2:])

    expense_id = await add_expense(
        update.effective_user.id, amount, category, description
    )
    await update.message.reply_text(
        f"Pengeluaran udah dicatat!\n"
        f"  Nominal: *{amount:.2f}*\n"
        f"  Kategori: {category}\n"
        f"  Keterangan: {description}\n"
        f"  ID: `{expense_id}`",
        parse_mode="Markdown",
    )


async def expenses_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    expenses = await get_recent_expenses(update.effective_user.id)
    if not expenses:
        await update.message.reply_text("Belum ada pengeluaran yang dicatat nih.")
        return

    lines = ["*Pengeluaran terakhir:*\n"]
    for e in expenses:
        date_str = e["created_at"].strftime("%Y-%m-%d")
        lines.append(
            f"• *{e['amount']:.2f}* [{e['category']}] {e['description']}  _{date_str}_"
        )

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def summary_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    now = datetime.now(timezone.utc)

    if context.args:
        try:
            parts = context.args[0].split("-")
            year, month = int(parts[0]), int(parts[1])
        except (ValueError, IndexError):
            await update.message.reply_text(
                "Cara pake: `/summary` atau `/summary 2026-03`", parse_mode="Markdown"
            )
            return
    else:
        year, month = now.year, now.month

    results = await get_monthly_summary(update.effective_user.id, year, month)
    if not results:
        await update.message.reply_text(f"Gak ada pengeluaran buat {year}-{month:02d}.")
        return

    grand_total = sum(r["total"] for r in results)
    lines = [f"*Rangkuman pengeluaran {year}-{month:02d}:*\n"]
    for r in results:
        lines.append(f"• {r['_id']}: *{r['total']:.2f}* ({r['count']} transaksi)")
    lines.append(f"\n*Total: {grand_total:.2f}*")

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")
