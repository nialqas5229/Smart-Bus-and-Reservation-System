"""Service layer for passenger data management."""

from utils.session_manager import get_current_user
from database.passenger_repository import create_passenger


def create_passenger_record(cnic: str, gender: str, email: str, phone: str = None, dateofbirth: str = None, address: str = None, name: str = None):
    """Create a passenger record for the currently logged-in user."""
    user = get_current_user()
    if not user or "user_id" not in user:
        raise RuntimeError("No authenticated user found for passenger creation.")

    userid = user["user_id"]
    return create_passenger(userid, cnic, gender, email, phone, dateofbirth, address, name)
