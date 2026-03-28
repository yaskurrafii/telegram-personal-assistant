from telegram import Update
from telegram.ext import ContextTypes

HELP_TEXT = (
    "Gue asisten pribadi lu! Ini yang bisa gue lakuin:\n\n"
    "*Chat AI*\n"
    "Tinggal kirim pesan apa aja, ntar gue bales pake AI.\n"
    "/clear — Reset riwayat obrolan\n\n"
    "*Pengingat*\n"
    "/remind <waktu> <pesan> — Pasang pengingat\n"
    "  Contoh: `/remind 30m Beli sayur`\n"
    "  `/remind 2026-03-29 14:00 Meeting tim`\n"
    "/reminders — Liat daftar pengingat aktif\n"
    "/delreminder <id> — Batalin pengingat\n\n"
    "*Catatan & To-Do*\n"
    "/note <teks> — Simpen catatan\n"
    "/notes — Liat semua catatan\n"
    "/delnote <id> — Hapus catatan\n"
    "/todo <teks> — Tambahin to-do\n"
    "/todos — Liat semua to-do\n"
    "/done <id> — Tandain to-do udah selesai\n\n"
    "*Catatan Pengeluaran*\n"
    "/expense <nominal> <kategori> <keterangan> — Catat pengeluaran\n"
    "  Contoh: `/expense 45000 makan Makan siang di warteg`\n"
    "/expenses — Liat pengeluaran terakhir\n"
    "/summary — Rangkuman pengeluaran bulan ini\n"
    "/summary <bulan> — Rangkuman bulan tertentu (misal `/summary 2026-03`)\n"
)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        f"Yo {update.effective_user.first_name}! 👋\n\n{HELP_TEXT}",
        parse_mode="Markdown",
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(HELP_TEXT, parse_mode="Markdown")
