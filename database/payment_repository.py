from database.connection import get_connection


def get_payment_method_by_name(method_name: str):
    """Return payment method metadata by name."""
    sql = """
        SELECT payment_method_id, method_name
        FROM payment_method
        WHERE lower(method_name) = lower(%s)
        LIMIT 1;
    """

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (method_name,))
            row = cur.fetchone()
            if row is None:
                return None
            columns = [desc[0] for desc in cur.description]
            return dict(zip(columns, row))
    finally:
        if conn:
            conn.close()


def create_payment(bookingid: int, payment_method_id: int, amount: float, payment_type: str, paymentstatus: str = 'Pending', transactionid: str = None):
    """Create a payment record for the booking."""
    sql = """
        INSERT INTO payment (bookingid, paymentmethodid, amount, payment_type, paymentstatus, transactionid)
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING payment_id;
    """

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (bookingid, payment_method_id, amount, payment_type, paymentstatus, transactionid))
            payment_id = cur.fetchone()[0]
        conn.commit()
        return payment_id
    except Exception:
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()

def process_wallet_payment_transaction(userid: int, bookingid: int, amount: float, payment_method_id: int, transactionid: str = None):
    """
    Atomically checks if booking is paid, deducts wallet, creates payment, 
    and updates booking status.
    """
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT paymentstatus FROM booking WHERE booking_id = %s FOR UPDATE;", (bookingid,))
            booking_row = cur.fetchone()
            if not booking_row:
                raise ValueError("Booking not found.")
            if str(booking_row[0]).upper() == 'PAID':
                raise ValueError("Booking is already paid.")

            cur.execute("SELECT walletid, balance FROM wallet WHERE userid = %s FOR UPDATE;", (userid,))
            wallet_row = cur.fetchone()
            if not wallet_row:
                raise ValueError("Wallet account not found.")
            
            walletid, current_balance = wallet_row[0], float(wallet_row[1])
            if amount > current_balance:
                raise ValueError("Insufficient wallet balance.")
            
            new_balance = current_balance - amount
            
            cur.execute("UPDATE wallet SET balance = %s, updatedat = NOW() WHERE walletid = %s;", (new_balance, walletid))
            cur.execute("""
                INSERT INTO wallet_transactions (walletid, userid, transaction_type, amount, description, reference, balance_after)
                VALUES (%s, %s, %s, %s, %s, %s, %s);
            """, (walletid, userid, 'Debit', amount, 'Booking payment', transactionid, new_balance))
            
            cur.execute("""
                INSERT INTO payment (bookingid, paymentmethodid, amount, payment_type, paymentstatus, transactionid)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING payment_id;
            """, (bookingid, payment_method_id, amount, 'Wallet', 'Completed', transactionid))
            payment_id = cur.fetchone()[0]
            
            cur.execute("""
                UPDATE booking SET bookingstatus = 'CONFIRMED', paymentstatus = 'Paid' WHERE booking_id = %s;
            """, (bookingid,))
            
            cur.execute("""
                INSERT INTO booking_history (bookingid, userid, action, olddata, newdata)
                VALUES (%s, %s, 'Payment Processed', 'Unpaid', %s);
            """, (bookingid, userid, f'Paid {amount:.2f} via wallet'))
            
        conn.commit()
        return payment_id
    except Exception:
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()