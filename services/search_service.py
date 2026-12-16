"""Search service layer for location and schedule discovery."""

from database.search_repository import (
    search_locations as repo_search_locations,
    get_route as repo_get_route,
    search_available_buses as repo_search_available_buses,
    get_same_route_schedules_next_days as repo_get_same_route_schedules_next_days,
    get_popular_routes as repo_get_popular_routes,
    get_system_stats as repo_get_system_stats,
)


def search_locations(keyword: str):
    """Search for matching route locations."""
    if not keyword or not keyword.strip():
        return []
    return repo_search_locations(keyword.strip())


def get_route(source: str, destination: str):
    """Retrieve route metadata for the requested journey."""
    return repo_get_route(source.strip(), destination.strip())


def search_available_buses(source: str, destination: str, travel_date: str):
    """Return available buses for the selected source, destination and date."""
    if not source or not destination or not travel_date:
        return []
    return repo_search_available_buses(source.strip(), destination.strip(), travel_date)


def get_modification_schedules(source: str, destination: str, start_date: str, exclude_schedule_id: int = None):
    """Return same-route schedules for the next 5 days after start_date."""
    if not source or not destination or not start_date:
        return []
    return repo_get_same_route_schedules_next_days(
        source.strip(),
        destination.strip(),
        start_date,
        days=5,
        exclude_schedule_id=exclude_schedule_id,
    )


def get_popular_routes(limit: int = 5):
    """Return the most popular routes based on schedule count."""
    return repo_get_popular_routes(limit)


def get_system_stats():
    """Return system-wide statistics for the dashboard."""
    return repo_get_system_stats()
