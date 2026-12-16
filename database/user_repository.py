# TODO
from database.connection import get_connection


def find_user_by_username(username: str):
    sql = """
        SELECT userid, usertypeid, name, email,
               username, password, status, createdat
        FROM   users
        WHERE  username = %s
        LIMIT  1;
    """
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (username,))
            row = cur.fetchone()
            if row is None:
                return None
            columns = [desc[0] for desc in cur.description]
            return dict(zip(columns, row))
    finally:
        if conn:
            conn.close()


def find_user_by_email(email: str):
    sql = """
        SELECT userid, usertypeid, name, email,
               username, password, status, createdat
        FROM   users
        WHERE  email = %s
        LIMIT  1;
    """
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (email,))
            row = cur.fetchone()
            if row is None:
                return None
            columns = [desc[0] for desc in cur.description]
            return dict(zip(columns, row))
    finally:
        if conn:
            conn.close()


def create_user(name: str, email: str, username: str, hashed_password: str):

    sql = """
        INSERT INTO users (usertypeid, name, email, username, password, status, createdat)
        VALUES (%s, %s, %s, %s, %s, %s, NOW())
        RETURNING userid;
    """
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (3, name, email, username, hashed_password, "Active"))
            new_id = cur.fetchone()[0]
        conn.commit()
        return new_id
    except Exception:
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()

def get_user_by_id(userid: int):
    """
    Fetches all user data including the newly added profile fields.
    """
    sql = """
        SELECT userid, usertypeid, name, email, username, password, 
               status, createdat, phone, dob, gender, address
        FROM users
        WHERE userid = %s
        LIMIT 1;
    """
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (userid,))
            row = cur.fetchone()
            if row is None:
                return None
            columns = [desc[0] for desc in cur.description]
            return dict(zip(columns, row))
    finally:
        if conn:
            conn.close()

def update_user_profile(userid: int, name: str, email: str, username: str, 
                        phone: str, dob: str, gender: str, address: str, 
                        hashed_password: str = None) -> bool:
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            if hashed_password:
                sql = """
                    UPDATE users 
                    SET name = %s, email = %s, username = %s, 
                        phone = %s, dob = %s, gender = %s, address = %s, password = %s
                    WHERE userid = %s;
                """
                params = (name, email, username, phone, dob, gender, address, hashed_password, userid)
            else:
                sql = """
                    UPDATE users 
                    SET name = %s, email = %s, username = %s, 
                        phone = %s, dob = %s, gender = %s, address = %s
                    WHERE userid = %s;
                """
                params = (name, email, username, phone, dob, gender, address, userid)
            
            # Debugging ke liye query print karwayein
            print(f"DEBUG: SQL: {cur.mogrify(sql, params)}") 
            
            cur.execute(sql, params)
            conn.commit()
            return True
    except Exception as e:
        print(f"PostgreSQL Update Error: {e}") # 👈 Ye print check karo!
        if conn: conn.rollback()
        return False
    finally:
        if conn: conn.close()