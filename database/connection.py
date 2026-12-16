# TODO
import psycopg2
from psycopg2 import OperationalError
# ─────────────────────────────────────────────
#  Database Configuration  (replace with your
#  actual PostgreSQL credentials before running)
# ─────────────────────────────────────────────
DB_CONFIG = {
    "host":     "localhost",
    "port":     5432,
    "database": "Bus_reservation_system",
    "user":     "postgres",
    "password": "nialqas@102",
}


def get_connection():

    connection = psycopg2.connect(**DB_CONFIG)
    return connection


def test_connection():
    """
    Test whether the database is reachable.

    Returns:
        (True,  None)          – connection succeeded
        (False, error_message) – connection failed
    """
    try:
        conn = get_connection()
        conn.close()
        return True, None
    except OperationalError as e:
        return False, str(e)