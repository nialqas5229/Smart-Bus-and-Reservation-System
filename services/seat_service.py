"""Service wrapper for seat-related repository calls."""

from database.seat_repository import get_bus_seats as repo_get_bus_seats


def get_bus_seats(schedule_id: int, exclude_bookingid: int = None):
    """Return seat layout/availability for a schedule id."""
    if schedule_id is None:
        return []
    return repo_get_bus_seats(schedule_id, exclude_bookingid)
