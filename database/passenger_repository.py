from database.connection import get_connection

def _ensure_passenger_schema():
    """Ensures dynamic columns and mapping table exist without dropping existing data."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("ALTER TABLE passenger ADD COLUMN IF NOT EXISTS name VARCHAR(100);")
            cur.execute("ALTER TABLE passenger ADD COLUMN IF NOT EXISTS phone VARCHAR(25);")
            cur.execute("""
                CREATE TABLE IF NOT EXISTS booking_passenger (
                    bookingid BIGINT REFERENCES booking(booking_id) ON DELETE CASCADE,
                    passengerid BIGINT REFERENCES passenger(passenger_id) ON DELETE CASCADE,
                    PRIMARY KEY (bookingid, passengerid)
                );
            """)
        conn.commit()
    except Exception:
        if conn: conn.rollback()
    finally:
        if conn: conn.close()

def create_passenger(userid: int, cnic: str, gender: str, email: str, phone: str = None, dateofbirth: str = None, address: str = None, name: str = None):
    """Upserts a passenger record preventing duplicate CNICs per user."""
    _ensure_passenger_schema()
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT passenger_id FROM passenger WHERE cnic = %s AND userid = %s LIMIT 1", (cnic, userid))
            row = cur.fetchone()
            if row:
                pid = row[0]
                cur.execute(
                    "UPDATE passenger SET gender=%s, email=%s, name=%s, phone=%s WHERE passenger_id=%s",
                    (gender, email, name, phone, pid)
                )
                conn.commit()
                return pid
            else:
                cur.execute("""
                    INSERT INTO passenger (userid, cnic, gender, email, dateofbirth, address, name, phone)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING passenger_id;
                """, (userid, cnic, gender, email, dateofbirth, address, name, phone))
                pid = cur.fetchone()[0]
                conn.commit()
                return pid
    except Exception:
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()
