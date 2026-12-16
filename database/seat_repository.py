from database.connection import get_connection


def get_bus_seats(schedule_id: int, exclude_bookingid: int = None):
    """Return seat layout and availability for the selected schedule."""
    sql = """
        SELECT
            st.seat_id,
            st.seat_number,
            st.seat_type,
            CASE
                WHEN EXISTS (
                    SELECT 1
                    FROM booking_seat bs
                    JOIN booking bk ON bk.booking_id = bs.bookingid
                    WHERE bs.seatid = st.seat_id
                      AND bk.scheduleid = %s
                      AND UPPER(bk.bookingstatus) IN ('CONFIRMED', 'MODIFIED', 'COMPLETED')
                      AND (%s IS NULL OR bk.booking_id <> %s)
                ) THEN 'Booked'
                WHEN EXISTS (
                    SELECT 1
                    FROM booking_seat bs
                    JOIN booking bk ON bk.booking_id = bs.bookingid
                    WHERE bs.seatid = st.seat_id
                      AND bk.scheduleid = %s
                      AND UPPER(bk.bookingstatus) = 'PENDING'
                      AND (%s IS NULL OR bk.booking_id <> %s)
                ) OR EXISTS (
                    SELECT 1
                    FROM reservation r
                    WHERE r.seatid = st.seat_id
                      AND r.scheduleid = %s
                      AND r.status <> 'Cancelled'
                ) THEN 'Pending'
                ELSE 'Available'
            END AS status
        FROM seat st
        JOIN schedule s ON s.bus_id = st.bus_id
        WHERE s.schedule_id = %s
        ORDER BY st.seat_number;
    """

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (
                schedule_id, exclude_bookingid, exclude_bookingid,
                schedule_id, exclude_bookingid, exclude_bookingid,
                schedule_id, schedule_id
            ))
            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
            return [dict(zip(columns, row)) for row in rows]
    finally:
        if conn:
            conn.close()
