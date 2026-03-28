from datetime import datetime, timezone

from bot.database import expenses_col


async def add_expense(
    user_id: int, amount: float, category: str, description: str
) -> str:
    doc = {
        "user_id": user_id,
        "amount": amount,
        "category": category.lower(),
        "description": description,
        "created_at": datetime.now(timezone.utc),
    }
    result = await expenses_col.insert_one(doc)
    return str(result.inserted_id)


async def get_recent_expenses(user_id: int, limit: int = 15) -> list[dict]:
    cursor = (
        expenses_col.find({"user_id": user_id})
        .sort("created_at", -1)
        .limit(limit)
    )
    return await cursor.to_list(length=limit)


async def get_monthly_summary(user_id: int, year: int, month: int) -> list[dict]:
    """Aggregate expenses by category for a given month."""
    start = datetime(year, month, 1, tzinfo=timezone.utc)
    if month == 12:
        end = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    else:
        end = datetime(year, month + 1, 1, tzinfo=timezone.utc)

    pipeline = [
        {
            "$match": {
                "user_id": user_id,
                "created_at": {"$gte": start, "$lt": end},
            }
        },
        {
            "$group": {
                "_id": "$category",
                "total": {"$sum": "$amount"},
                "count": {"$sum": 1},
            }
        },
        {"$sort": {"total": -1}},
    ]
    cursor = expenses_col.aggregate(pipeline)
    return await cursor.to_list(length=100)
