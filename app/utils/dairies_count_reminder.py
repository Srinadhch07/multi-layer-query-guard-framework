from bson import ObjectId
from app.config.config import dairy_entries_collection, users_collection
from app.utils.dynamic_sender import push_and_store_notification


async def notify_when_30_unused_diaries(user: dict):
    if not user:
        return

    user_id = str(user["_id"])
    print(f"[NOTIFICATION FOR 30  DAIRIES]: Entred into method")
    # Count diaries not yet used in a book
    unused_count = await dairy_entries_collection.count_documents({
        "user_id": user_id,
        "book_generated": False
    })

    # Only notify when exactly 30
    if unused_count < 30:
        print(f"[NOTIFICATION FOR 30  DAIRIES]: NO 30 unused dairies")
        return

    # Prevent duplicate notification
    last_notified = user.get("unused_30_book_notified", False)
    if last_notified:
        return

    # ✅ Send notification
    print(f"[NOTIFICATION FOR 30  DAIRIES]: Sending notification for 30 Unused dairies.")
    await push_and_store_notification(
        user=user,
        user_id=user_id,
        title="You can create a book 📚",
        message="You have 30 new journals ready. Convert them into a beautiful book now!",
        screen="(journals)/createBook",
        icon="book-open"
    )

    await users_collection.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"unused_30_book_notified": True}}
    )
