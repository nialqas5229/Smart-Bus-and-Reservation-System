from database.connection import get_connection


def create_notification(userid: int, bookingid: int, message: str, notif_type: str, status: str = 'Unread'):
    """Create a notification tied to a booking."""
    sql = """
        INSERT INTO notification (userid, bookingid, message, type, status)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING notification_id;
    """

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (userid, bookingid, message, notif_type, status))
            notification_id = cur.fetchone()[0]
        conn.commit()
        return notification_id
    except Exception:
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()

def cleanup_old_notifications(userid: int):
    sql = "DELETE FROM notification WHERE userid = %s AND createdat < NOW() - INTERVAL '30 days';"
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (userid,))
        conn.commit()
    except Exception:
        if conn: conn.rollback()
    finally:
        if conn: conn.close()

def fetch_user_notifications(userid: int, limit: int = 50, offset: int = 0, category: str = 'all'):
    """Fetch notifications with pagination and category filtering."""
    cleanup_old_notifications(userid)
    
    category_filters = {
        'unread': "AND status = 'Unread'",
        'booking': "AND type = 'booking'",
        'payment': "AND type IN ('payment', 'wallet')",
        'system': "AND type IN ('system', 'account', 'pdf', 'alert')"
    }
    filter_sql = category_filters.get(category, "")

    sql = f"""
        SELECT notification_id, userid, bookingid, message, type, status, createdat
        FROM notification
        WHERE userid = %s {filter_sql}
        ORDER BY createdat DESC
        LIMIT %s OFFSET %s;
    """
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (userid, limit, offset))
            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
            return [dict(zip(columns, row)) for row in rows]
    finally:
        if conn:
            conn.close()

def get_notification_counts(userid: int):
    """Fetch counts for notification badges directly from the database."""
    sql = """
        SELECT
            COUNT(*) as all,
            COUNT(*) FILTER (WHERE status = 'Unread') as unread,
            COUNT(*) FILTER (WHERE type = 'booking') as booking,
            COUNT(*) FILTER (WHERE type IN ('payment', 'wallet')) as payment,
            COUNT(*) FILTER (WHERE type IN ('system', 'account', 'pdf', 'alert')) as system
        FROM notification
        WHERE userid = %s;
    """
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (userid,))
            row = cur.fetchone()
            if row:
                cols = [desc[0] for desc in cur.description]
                return dict(zip(cols, row))
            return {"all": 0, "unread": 0, "booking": 0, "payment": 0, "system": 0}
    finally:
        if conn:
            conn.close()

def get_unread_notification_count(userid: int):
    """Fetch the exact count of unread notifications."""
    sql = """
        SELECT COUNT(*)
        FROM notification
        WHERE userid = %s
        AND status = 'Unread';
    """
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (userid,))
            row = cur.fetchone()
            return row[0] if row else 0
    finally:
        if conn:
            conn.close()

def mark_notification_read(notification_id: int, userid: int):
    """Mark a specific notification as read."""
    sql = "UPDATE notification SET status = 'Read' WHERE notification_id = %s AND userid = %s;"
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (notification_id, userid))
        conn.commit()
        return True
    except Exception:
        if conn: conn.rollback()
        raise
    finally:
        if conn: conn.close()

def mark_all_notifications_read(userid: int):
    """Mark all unread notifications as read for a user."""
    sql = "UPDATE notification SET status = 'Read' WHERE userid = %s AND status = 'Unread';"
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (userid,))
        conn.commit()
        return True
    except Exception:
        if conn: conn.rollback()
        raise
    finally:
        if conn: conn.close()

def delete_notification(notification_id: int, userid: int):
    """Delete a specific notification."""
    sql = "DELETE FROM notification WHERE notification_id = %s AND userid = %s;"
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (notification_id, userid))
        conn.commit()
        return True
    except Exception:
        if conn: conn.rollback()
        raise
    finally:
        if conn: conn.close()

def clear_all_notifications(userid: int):
    """Clear all notifications for a user."""
    sql = "DELETE FROM notification WHERE userid = %s;"
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (userid,))
        conn.commit()
        return True
    except Exception:
        if conn: conn.rollback()
        raise
    finally:
        if conn: conn.close()