from datetime import datetime
from utils.session_manager import get_current_user
from database.notification_repository import (
    fetch_user_notifications,
    get_notification_counts,
    mark_all_notifications_read as repo_mark_all_read,
    mark_notification_read as repo_mark_read,
    delete_notification as repo_delete_notification,
    clear_all_notifications as repo_clear_notifications
)

def _map_db_to_ui(notif: dict):
    """Maps a raw DB notification row to the UI dictionary format."""
    ntype = str(notif.get('type', 'system')).lower()
    created_at = notif.get('createdat') or datetime.now()

    category_map = {
        'booking': 'booking', 'payment': 'payment', 'wallet': 'payment',
        'system': 'system', 'account': 'system', 'pdf': 'system', 'alert': 'system'
    }
    icon_map = {
        'booking': '🎫', 'payment': '💳', 'wallet': '👛', 'system': 'ℹ',
        'account': '👤', 'pdf': '📄', 'alert': '⚠️'
    }
    color_map = {
        'booking': '#1A6FDB', 'payment': '#1DB954', 'wallet': '#7B2FBE',
        'system': '#AABBCC', 'account': '#F5A623', 'pdf': '#E05555', 'alert': '#E05555'
    }
    bg_map = {
        'booking': '#0A1628', 'payment': '#0A2010', 'wallet': '#1A0A2E',
        'system': '#0D1F3C', 'account': '#2A1A00', 'pdf': '#1A0A0A', 'alert': '#1A0A0A'
    }

    group = "Today" if created_at.date() == datetime.today().date() else "Earlier"
    time_str = created_at.strftime("%I:%M %p") if group == "Today" else created_at.strftime("%d %b %Y, %I:%M %p")

    title = "Notification"
    if ntype == 'booking': title = "Booking Update"
    elif ntype in ('payment', 'wallet'): title = "Payment & Wallet"
    elif ntype == 'account': title = "Account Alert"
    elif ntype == 'alert': title = "Travel Reminder"
    elif ntype == 'pdf': title = "Ticket Service"
    else: title = "System Announcement"

    return {
        "id": notif.get("notification_id"),
        "category": category_map.get(ntype, "system"),
        "icon": icon_map.get(ntype, "ℹ"),
        "icon_color": color_map.get(ntype, "#FFFFFF"),
        "icon_bg": bg_map.get(ntype, "#0D1F3C"),
        "title": title,
        "message": notif.get("message"),
        "time": time_str,
        "time_sort": created_at,
        "group": group,
        "is_read": str(notif.get("status", "Unread")).lower() == "read"
    }

def get_notifications_by_category(category: str, page: int = 1, limit: int = 10) -> list[dict]:
    """
    Return notifications filtered by category.
    category: 'all' | 'unread' | 'booking' | 'payment' | 'system'
    """
    user = get_current_user()
    if not user or 'user_id' not in user:
        return []
    
    offset = (page - 1) * limit
    raw = fetch_user_notifications(user['user_id'], limit, offset, category)
    return [_map_db_to_ui(n) for n in raw]


def get_counts() -> dict:
    """
    Return badge counts for each tab.
    Returns: { 'all': int, 'unread': int, 'booking': int,
                'payment': int, 'system': int }
    """
    user = get_current_user()
    if not user or 'user_id' not in user:
        return {"all": 0, "unread": 0, "booking": 0, "payment": 0, "system": 0}
    return get_notification_counts(user['user_id'])

def get_unread_count() -> int:
    """Return just the unread count for the notification badge."""
    user = get_current_user()
    if not user or 'user_id' not in user:
        return 0
    from database.notification_repository import get_unread_notification_count
    return get_unread_notification_count(user['user_id'])


def mark_all_as_read() -> None:
    user = get_current_user()
    if user and 'user_id' in user:
        repo_mark_all_read(user['user_id'])


def mark_as_read(notif_id: int) -> None:
    user = get_current_user()
    if user and 'user_id' in user:
        repo_mark_read(notif_id, user['user_id'])

def delete_notification(notif_id: int) -> None:
    user = get_current_user()
    if user and 'user_id' in user:
        repo_delete_notification(notif_id, user['user_id'])

def clear_all_notifications() -> None:
    user = get_current_user()
    if user and 'user_id' in user:
        repo_clear_notifications(user['user_id'])