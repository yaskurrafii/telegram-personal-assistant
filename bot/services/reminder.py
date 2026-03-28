import logging
import re
from datetime import datetime, timedelta, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from bson import ObjectId
from dateutil import parser as dateutil_parser
from telegram.ext import Application

from bot.database import reminders_col

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()
scheduler.start()

DURATION_PATTERN = re.compile(
    r"^(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$"
)


def parse_time(time_str: str) -> datetime | None:
    """Parse a duration like '30m', '2h30m' or an absolute datetime string."""
    match = DURATION_PATTERN.match(time_str)
    if match and any(match.groups()):
        days = int(match.group(1) or 0)
        hours = int(match.group(2) or 0)
        minutes = int(match.group(3) or 0)
        seconds = int(match.group(4) or 0)
        return datetime.now(timezone.utc) + timedelta(
            days=days, hours=hours, minutes=minutes, seconds=seconds
        )

    try:
        dt = dateutil_parser.parse(time_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except (ValueError, OverflowError):
        return None


async def _send_reminder(bot, chat_id: int, reminder_id: str, message: str) -> None:
    await bot.send_message(chat_id=chat_id, text=f"⏰ Woy jangan lupa: {message}")
    await reminders_col.delete_one({"_id": ObjectId(reminder_id)})


async def schedule_reminder(
    bot, chat_id: int, user_id: int, trigger_time: datetime, message: str
) -> str:
    doc = {
        "user_id": user_id,
        "chat_id": chat_id,
        "message": message,
        "trigger_time": trigger_time,
        "created_at": datetime.now(timezone.utc),
    }
    result = await reminders_col.insert_one(doc)
    reminder_id = str(result.inserted_id)

    scheduler.add_job(
        _send_reminder,
        trigger="date",
        run_date=trigger_time,
        args=[bot, chat_id, reminder_id, message],
        id=reminder_id,
        replace_existing=True,
    )
    return reminder_id


async def delete_reminder(reminder_id: str, user_id: int) -> bool:
    result = await reminders_col.delete_one(
        {"_id": ObjectId(reminder_id), "user_id": user_id}
    )
    if result.deleted_count:
        try:
            scheduler.remove_job(reminder_id)
        except Exception:
            pass
        return True
    return False


async def get_user_reminders(user_id: int) -> list[dict]:
    cursor = reminders_col.find({"user_id": user_id}).sort("trigger_time", 1)
    return await cursor.to_list(length=50)


async def restore_reminders(application: Application) -> None:
    """Reload pending reminders from MongoDB after bot restart."""
    now = datetime.now(timezone.utc)
    cursor = reminders_col.find({"trigger_time": {"$gt": now}})
    count = 0
    async for doc in cursor:
        reminder_id = str(doc["_id"])
        scheduler.add_job(
            _send_reminder,
            trigger="date",
            run_date=doc["trigger_time"],
            args=[application.bot, doc["chat_id"], reminder_id, doc["message"]],
            id=reminder_id,
            replace_existing=True,
        )
        count += 1

    expired = await reminders_col.delete_many({"trigger_time": {"$lte": now}})
    logger.info(
        "Restored %d reminders, cleaned up %d expired",
        count,
        expired.deleted_count,
    )
