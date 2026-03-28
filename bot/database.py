import motor.motor_asyncio

from bot.config import settings

client = motor.motor_asyncio.AsyncIOMotorClient(settings.mongodb_uri)
db = client[settings.mongodb_db_name]

conversations_col = db["conversations"]
reminders_col = db["reminders"]
notes_col = db["notes"]
todos_col = db["todos"]
expenses_col = db["expenses"]
