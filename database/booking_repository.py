from database.connection import get_connection

def _ensure_booking_passenger_table():
    """Ensures the passenger junction table exists before querying."""
    sql = """
        CREATE TABLE IF NOT EXISTS booking_passenger (
            bookingid BIGINT REFERENCES booking(booking_id) ON DELETE CASCADE,
            passengerid BIGINT REFERENCES passenger(passenger_id) ON DELETE CASCADE,
            PRIMARY KEY (bookingid, passengerid)
        );
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
        conn.commit()
    except Exception as e:
        print(f"Error ensuring booking_passenger table: {e}")
        if conn: conn.rollback()
    finally:
        if conn: conn.close()

def create_booking(userid: int, scheduleid: int, fare: float, finalamount: float, bookingstatus: str = 'Pending', paymentstatus: str = 'Unpaid', discountid: int = None):
    """Create a booking record and return the booking id."""
    sql = """
        INSERT INTO booking (userid, scheduleid, discountid, fare, finalamount, bookingstatus, paymentstatus)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING booking_id;
    """

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (userid, scheduleid, discountid, fare, finalamount, bookingstatus, paymentstatus))
            booking_id = cur.fetchone()[0]
        conn.commit()
        return booking_id
    except Exception:
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()


def create_booking_seat(bookingid: int, seatid: int):
    """Associate a seat with a booking."""
    sql = """
        INSERT INTO booking_seat (bookingid, seatid)
        VALUES (%s, %s)
        RETURNING booking_seat_id;
    """

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (bookingid, seatid))
            booking_seat_id = cur.fetchone()[0]
        conn.commit()
        return booking_seat_id
    except Exception:
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()

def clear_booking_passengers(bookingid: int):
    """Deletes old passenger mappings for a booking before inserting new ones."""
    sql = "DELETE FROM booking_passenger WHERE bookingid = %s;"
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (bookingid,))
        conn.commit()
    except Exception:
        if conn: conn.rollback()
        raise
    finally:
        if conn: conn.close()

def link_passenger_to_booking(bookingid: int, passengerid: int):
    """Associate a passenger with a booking in the junction table."""
    _ensure_booking_passenger_table()
    sql = "INSERT INTO booking_passenger (bookingid, passengerid) VALUES (%s, %s) ON CONFLICT DO NOTHING;"
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (bookingid, passengerid))
        conn.commit()
    except Exception:
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()

def create_booking_history(bookingid: int, userid: int, action: str, olddata: str = None, newdata: str = None):
    """Record a booking history event."""
    sql = """
        INSERT INTO booking_history (bookingid, userid, action, olddata, newdata)
        VALUES (%s, %s, %s, %s, %s);
    """
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (bookingid, userid, action, olddata, newdata))
        conn.commit()
        return True
    except Exception:
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()


def get_bookings_by_user(userid: int):
    """Fetch bookings for a user including route and bus details."""
    sql = """
        SELECT
            b.booking_id,
            b.bookingdate,
            b.bookingstatus,
            b.paymentstatus,
            b.fare,
            b.finalamount,
            s.schedule_id,
            s.travel_date,
            s.departure_time,
            s.arrival_time,
            bo.operator_name,
            bus.bus_number,
            bus.bus_type,
            r.source,
            r.destination,
            COALESCE(string_agg(st.seat_number, ', ' ORDER BY st.seat_number), '') AS seat_numbers
        FROM booking b
        JOIN schedule s ON s.schedule_id = b.scheduleid
        JOIN bus ON bus.bus_id = s.bus_id
        JOIN bus_operator bo ON bo.operator_id = bus.operator_id
        JOIN route r ON r.route_id = s.route_id
        LEFT JOIN booking_seat bs ON bs.bookingid = b.booking_id
        LEFT JOIN seat st ON st.seat_id = bs.seatid
        WHERE b.userid = %s
        GROUP BY b.booking_id, s.schedule_id, bo.operator_name, bus.bus_number, bus.bus_type, r.source, r.destination
        ORDER BY b.bookingdate DESC;
    """

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (userid,))
            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
            return [dict(zip(columns, row)) for row in rows]
    finally:
        if conn:
            conn.close()

def get_booking_passengers(bookingid: int):
    """Fetch passengers linked to a specific booking."""
    sql = """
        SELECT p.* FROM passenger p
        JOIN booking_passenger bp ON p.passenger_id = bp.passengerid
        WHERE bp.bookingid = %s
    """
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (bookingid,))
            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
            return [dict(zip(columns, row)) for row in rows]
    finally:
        if conn: conn.close()

def update_booking(bookingid: int, bookingstatus: str = None, paymentstatus: str = None):
    """Update booking status and/or payment status."""
    updates = []
    params = []

    if bookingstatus is not None:
        updates.append("bookingstatus = %s")
        params.append(bookingstatus)
    if paymentstatus is not None:
        updates.append("paymentstatus = %s")
        params.append(paymentstatus)

    if not updates:
        return False

    params.append(bookingid)
    sql = f"UPDATE booking SET {', '.join(updates)} WHERE booking_id = %s;"

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, tuple(params))
        conn.commit()
        return True
    except Exception:
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()


def get_booking(bookingid: int):
    """Fetch a single booking by ID with route and bus details."""
    _ensure_booking_passenger_table()
    sql = """
        SELECT
            b.booking_id,
            b.userid,
            b.bookingdate,
            b.bookingstatus,
            b.paymentstatus,
            b.fare,
            b.finalamount,
            s.schedule_id,
            s.travel_date,
            s.departure_time,
            s.arrival_time,
            bo.operator_name,
            bus.bus_number,
            bus.bus_type,
            r.source,
            r.destination,
            COALESCE((SELECT string_agg(st.seat_number, ', ' ORDER BY st.seat_number)
                      FROM booking_seat bs JOIN seat st ON st.seat_id = bs.seatid WHERE bs.bookingid = b.booking_id), '') AS seat_numbers,
            COALESCE((SELECT string_agg(st.seat_id::text, ', ' ORDER BY st.seat_number)
                      FROM booking_seat bs JOIN seat st ON st.seat_id = bs.seatid WHERE bs.bookingid = b.booking_id), '') AS seat_ids,
            COALESCE((SELECT string_agg(COALESCE(NULLIF(p.name, ''), 'N/A'), ', ' ORDER BY p.passenger_id)
                      FROM booking_passenger bp JOIN passenger p ON p.passenger_id = bp.passengerid WHERE bp.bookingid = b.booking_id), '') AS passenger_names,
            COALESCE((SELECT string_agg(COALESCE(NULLIF(p.cnic, ''), 'N/A'), ', ' ORDER BY p.passenger_id)
                      FROM booking_passenger bp JOIN passenger p ON p.passenger_id = bp.passengerid WHERE bp.bookingid = b.booking_id), '') AS passenger_cnics,
            COALESCE((SELECT string_agg(COALESCE(NULLIF(p.phone, ''), 'N/A'), ', ' ORDER BY p.passenger_id)
                      FROM booking_passenger bp JOIN passenger p ON p.passenger_id = bp.passengerid WHERE bp.bookingid = b.booking_id), '') AS passenger_phones
        FROM booking b
        JOIN schedule s ON s.schedule_id = b.scheduleid
        JOIN bus ON bus.bus_id = s.bus_id
        JOIN bus_operator bo ON bo.operator_id = bus.operator_id
        JOIN route r ON r.route_id = s.route_id
        JOIN users u ON u.userid = b.userid
        WHERE b.booking_id = %s
        LIMIT 1;
    """

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (bookingid,))
            row = cur.fetchone()
            if row:
                columns = [desc[0] for desc in cur.description]
                return dict(zip(columns, row))
            return None
    finally:
        if conn:
            conn.close()


def cancel_booking(bookingid: int, userid: int, reason: str = 'Cancelled by passenger', refundamount: float = 0):
    """Cancel a booking and create all audit records in one transaction."""
    sql = """
        SELECT bookingstatus, paymentstatus, finalamount
        FROM booking
        WHERE booking_id = %s AND userid = %s
        FOR UPDATE;
    """

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (bookingid, userid))
            row = cur.fetchone()
            if not row:
                raise ValueError('Booking not found.')

            old_status, paymentstatus, finalamount = row
            if str(old_status).upper() in ('CANCELLED', 'EXPIRED'):
                return False

            cur.execute(
                "UPDATE booking SET bookingstatus = 'CANCELLED' WHERE booking_id = %s;",
                (bookingid,)
            )
            cur.execute(
                """
                    UPDATE reservation r
                    SET status = 'Cancelled'
                    FROM booking_seat bs
                    JOIN booking b ON b.booking_id = bs.bookingid
                    WHERE r.seatid = bs.seatid
                      AND r.scheduleid = b.scheduleid
                      AND bs.bookingid = %s;
                """,
                (bookingid,)
            )
            cur.execute(
                """
                    INSERT INTO cancellation (bookingid, cancelledby, reason, refundamount, status)
                    VALUES (%s, %s, %s, %s, 'Completed');
                """,
                (bookingid, userid, reason, refundamount)
            )
            cur.execute(
                """
                    INSERT INTO booking_history (bookingid, userid, action, olddata, newdata)
                    VALUES (%s, %s, 'Booking Cancelled', %s, 'CANCELLED');
                """,
                (bookingid, userid, str(old_status))
            )
        conn.commit()
        return True
    except Exception:
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()


def modify_booking(bookingid: int, userid: int, new_scheduleid: int, new_seat_ids: list[int], new_passenger_ids: list[int], new_total: float, fare_difference: float, additional_payment: float = 0.0):
    """Move an existing booking to a new schedule/seat set."""
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(
                """
                    SELECT scheduleid, bookingstatus, paymentstatus, finalamount
                    FROM booking
                    WHERE booking_id = %s AND userid = %s
                    FOR UPDATE;
                """,
                (bookingid, userid)
            )
            row = cur.fetchone()
            if not row:
                raise ValueError('Booking not found.')

            old_scheduleid, old_status, paymentstatus, old_total = row
            if str(old_status).upper() in ('CANCELLED', 'EXPIRED'):
                raise ValueError('This booking cannot be modified.')

            cur.execute(
                "SELECT seatid FROM booking_seat WHERE bookingid = %s ORDER BY booking_seat_id;",
                (bookingid,)
            )
            old_seat_ids = [r[0] for r in cur.fetchall()]

            if old_scheduleid == new_scheduleid and float(old_total) == float(new_total) and set(old_seat_ids) == set(new_seat_ids):
                raise ValueError("Modification already applied.")

            if additional_payment > 0:
                cur.execute("SELECT walletid, balance FROM wallet WHERE userid = %s FOR UPDATE;", (userid,))
                w_row = cur.fetchone()
                if not w_row:
                    raise ValueError("Wallet account not found.")
                walletid, current_balance = w_row[0], float(w_row[1])
                if additional_payment > current_balance:
                    raise ValueError("Insufficient wallet balance.")
                
                new_balance = current_balance - additional_payment
                cur.execute("UPDATE wallet SET balance = %s, updatedat = NOW() WHERE walletid = %s;", (new_balance, walletid))
                cur.execute("""
                    INSERT INTO wallet_transactions (walletid, userid, transaction_type, amount, description, balance_after)
                    VALUES (%s, %s, 'Debit', %s, 'Modification additional payment', %s);
                """, (walletid, userid, additional_payment, new_balance))
                
                cur.execute("SELECT payment_method_id FROM payment_method WHERE lower(method_name) = 'wallet' LIMIT 1;")
                pm_row = cur.fetchone()
                pm_id = pm_row[0] if pm_row else 1
                
                cur.execute("""
                    INSERT INTO payment (bookingid, paymentmethodid, amount, payment_type, paymentstatus)
                    VALUES (%s, %s, %s, 'Wallet', 'Completed');
                """, (bookingid, pm_id, additional_payment))

            cur.execute("DELETE FROM booking_seat WHERE bookingid = %s;", (bookingid,))
            for seat_id in new_seat_ids:
                cur.execute(
                    "INSERT INTO booking_seat (bookingid, seatid) VALUES (%s, %s);",
                    (bookingid, seat_id)
                )

            cur.execute("DELETE FROM booking_passenger WHERE bookingid = %s;", (bookingid,))
            for pid in new_passenger_ids:
                cur.execute(
                    "INSERT INTO booking_passenger (bookingid, passengerid) VALUES (%s, %s);",
                    (bookingid, pid)
                )

            cur.execute(
                """
                    UPDATE booking
                    SET scheduleid = %s,
                        fare = %s,
                        finalamount = %s,
                        bookingstatus = 'MODIFIED',
                        paymentstatus = %s
                    WHERE booking_id = %s;
                """,
                (new_scheduleid, new_total, new_total, paymentstatus, bookingid)
            )

            max_rows = max(len(old_seat_ids), len(new_seat_ids), 1)
            for index in range(max_rows):
                old_seat_id = old_seat_ids[index] if index < len(old_seat_ids) else None
                new_seat_id = new_seat_ids[index] if index < len(new_seat_ids) else None
                row_diff = fare_difference if index == 0 else 0
                cur.execute(
                    """
                        INSERT INTO modification
                            (bookingid, oldscheduleid, newscheduleid, oldseatid, newseatid, faredifference, modifiedby)
                        VALUES (%s, %s, %s, %s, %s, %s, %s);
                    """,
                    (bookingid, old_scheduleid, new_scheduleid, old_seat_id, new_seat_id, row_diff, userid)
                )

            cur.execute(
                """
                    INSERT INTO booking_history (bookingid, userid, action, olddata, newdata)
                    VALUES (%s, %s, 'Booking Modified', %s, %s);
                """,
                (
                    bookingid,
                    userid,
                    f'schedule={old_scheduleid}; seats={old_seat_ids}; total={old_total}',
                    f'schedule={new_scheduleid}; seats={new_seat_ids}; total={new_total}',
                )
            )

        conn.commit()
        return True
    except Exception:
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()


def get_analyzer_bookings(cnic: str):
    """Fetch lightweight booking data for the Passenger Availability Analyzer."""
    sql = """
        SELECT DISTINCT b.booking_id, b.bookingstatus, b.bookingdate,
               s.schedule_id, s.travel_date, s.departure_time, s.arrival_time,
               r.source, r.destination,
               c.cancellationdate
        FROM booking b
        JOIN booking_passenger bp ON b.booking_id = bp.bookingid
        JOIN passenger p ON bp.passengerid = p.passenger_id
        JOIN schedule s ON s.schedule_id = b.scheduleid
        JOIN route r ON r.route_id = s.route_id
        LEFT JOIN cancellation c ON c.bookingid = b.booking_id
        WHERE p.cnic = %s
    """
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (cnic,))
            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
            return [dict(zip(columns, row)) for row in rows]
    finally:
        if conn:
            conn.close()

def get_recent_modification_count(userid: int, days: int = 3):
    """Count how many times the user modified bookings in the last X days."""
    sql = "SELECT COUNT(*) FROM modification WHERE modifiedby = %s AND modificationdate >= CURRENT_DATE - %s::integer"
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (userid, days))
            row = cur.fetchone()
            return row[0] if row else 0
    finally:
        if conn:
            conn.close()

def get_seats_booked_on_date(cnic: str, travel_date):
    """Count how many bookings the passenger has active for a specific travel date."""
    sql = """
        SELECT COUNT(DISTINCT b.booking_id) FROM booking b
        JOIN booking_passenger bp ON b.booking_id = bp.bookingid
        JOIN passenger p ON bp.passengerid = p.passenger_id
        JOIN schedule s ON s.schedule_id = b.scheduleid
        WHERE p.cnic = %s AND s.travel_date = %s
          AND UPPER(b.bookingstatus) NOT IN ('CANCELLED', 'EXPIRED')
    """
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (cnic, travel_date))
            row = cur.fetchone()
            return row[0] if row else 0
    finally:
        if conn:
            conn.close()
