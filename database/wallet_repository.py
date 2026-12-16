"""
database/wallet_repository.py
─────────────────────────────
Handles all direct PostgreSQL database operations for the Wallet.
"""
from database.connection import get_connection

def get_wallet(userid: int):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM wallet WHERE userid = %s", (userid,))
            row = cur.fetchone()
            if row:
                cols = [desc[0] for desc in cur.description]
                return dict(zip(cols, row))
            return None
    finally:
        if conn: conn.close()

def create_wallet(userid: int):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO wallet (userid, balance) VALUES (%s, 0.00) RETURNING *", (userid,))
            row = cur.fetchone()
            cols = [desc[0] for desc in cur.description]
            conn.commit()
            return dict(zip(cols, row))
    finally:
        if conn: conn.close()

def add_transaction(userid: int, walletid: int, tx_type: str, amount: float, desc: str, balance_after: float, reference: str = None):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("UPDATE wallet SET balance = %s, updatedat = NOW() WHERE walletid = %s", (balance_after, walletid))
            cur.execute("""
                INSERT INTO wallet_transactions (walletid, userid, transaction_type, amount, description, reference, balance_after)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (walletid, userid, tx_type, amount, desc, reference, balance_after))
            conn.commit()
            return True
    except Exception as e:
        print(f"Wallet DB Error: {e}")
        if conn: conn.rollback()
        return False
    finally:
        if conn: conn.close()

def get_wallet_stats(userid: int):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT SUM(amount) FROM wallet_transactions WHERE userid = %s AND transaction_type = 'Credit'", (userid,))
            total_added = cur.fetchone()[0] or 0.00

            cur.execute("SELECT SUM(amount) FROM wallet_transactions WHERE userid = %s AND transaction_type = 'Debit'", (userid,))
            total_spent = cur.fetchone()[0] or 0.00

            cur.execute("SELECT * FROM wallet_transactions WHERE userid = %s ORDER BY createdat DESC LIMIT 1", (userid,))
            last_tx_row = cur.fetchone()
            last_tx = None
            if last_tx_row:
                cols = [desc[0] for desc in cur.description]
                last_tx = dict(zip(cols, last_tx_row))

            return {
                "total_added": float(total_added),
                "total_spent": float(total_spent),
                "last_transaction": last_tx
            }
    finally:
        if conn: conn.close()

def get_transaction_count(userid: int, tx_filter: str = "All"):
    """Gets the count of transactions based on the selected filter."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            sql = "SELECT COUNT(*) FROM wallet_transactions WHERE userid = %s"
            params = [userid]
            if tx_filter in ["Credit", "Debit"]:
                sql += " AND transaction_type = %s"
                params.append(tx_filter)
            
            cur.execute(sql, tuple(params))
            return cur.fetchone()[0] or 0
    finally:
        if conn: conn.close()

def get_transactions_paginated(userid: int, limit: int, offset: int, tx_filter: str = "All"):
    """Gets a specific page of transactions based on the selected filter."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            sql = "SELECT * FROM wallet_transactions WHERE userid = %s"
            params = [userid]
            
            if tx_filter in ["Credit", "Debit"]:
                sql += " AND transaction_type = %s"
                params.append(tx_filter)
                
            sql += " ORDER BY createdat DESC LIMIT %s OFFSET %s"
            params.extend([limit, offset])

            cur.execute(sql, tuple(params))
            rows = cur.fetchall()
            cols = [desc[0] for desc in cur.description]
            return [dict(zip(cols, row)) for row in rows]
    finally:
        if conn: conn.close()