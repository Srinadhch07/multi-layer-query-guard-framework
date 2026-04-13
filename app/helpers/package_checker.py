from app.database.subscription_crud import get_package_by_name
from datetime import datetime, timedelta, timezone
from app.database.crud import update_user
from app.helpers.timezone_utils import now_ist, now_utc, parse_datetime, ist_to_utc




async def check_and_apply_default_package(user: dict):


    try:
        # print(f"[PACKAGE UPDATE]:Checking package for user {user.get("full_name",{})}({user.get("_id", {})})")
        subscription = user.get("subscription")
        if not subscription:
            return user

        expires_raw = subscription.get("expires_at")

        # No expiry → skip
        if expires_raw is None:
            return user

        # ------------- PARSE expires_at WITH YOUR FUNCTIONS -------------
        if isinstance(expires_raw, dict) and "$date" in expires_raw:
            raw = expires_raw["$date"]
            expires_at = parse_datetime(raw)
        else:
            expires_at = parse_datetime(expires_raw)

        # Convert to UTC-aware datetime
        expires_at = ist_to_utc(expires_at)

        now = now_utc()  # always aware

        # ------------- COMPARE DATETIMES SAFELY -------------
        if expires_at > now:
            return user  # still active

        print(f"[PACKAGE UPDATE]: Updating package for user {user.get("full_name",{})}({user.get("_id", {})})")
        # ------------- FETCH DEFAULT PACKAGE -------------
        package = await get_package_by_name("Default")
        if not package:
            return user  # fallback if missing

        activated_at = now_utc()

        new_subscription = {
            "package_id": package["_id"],
            "package_name": package["package_name"],
            "price": package.get("price", 0),
            "activated_at": activated_at,
            "expires_at": None,
            "status": "Active",
            "is_active": package.get("is_active", True)
        }

        update_data = {
            "category": None,
            "remaining_books": package.get("book_count", 0),
            "subscription_type": package["package_name"],
            "subscription": new_subscription,
            "updated_at": activated_at
        }

       
        await update_user(user.get("_id",{}), update_data)
        # Update local copy
        user.update(update_data)
        return user

    except Exception as e:
        print("Error in check_and_apply_default_package():", e)
        return user
