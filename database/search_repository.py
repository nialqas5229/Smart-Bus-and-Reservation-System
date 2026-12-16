from database.connection import get_connection


def search_locations(keyword: str):
    """Search source and destination names by keyword."""
    sql = """
        SELECT DISTINCT location
        FROM (
            SELECT source AS location FROM route
            UNION
            SELECT destination AS location FROM route
        ) AS routes
        WHERE location ILIKE %s
        ORDER BY location
        LIMIT 20;
    """

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (f"%{keyword}%",))
            rows = cur.fetchall()
            return [row[0] for row in rows]
    finally:
        if conn:
            conn.close()


def get_route(source: str, destination: str):
    """Fetch route metadata for a source/destination pair."""
    sql = """
        SELECT route_id, source, destination, distance_km, estimated_time
        FROM route
        WHERE lower(source) = lower(%s)
          AND lower(destination) = lower(%s)
        LIMIT 1;
    """

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (source, destination))
            row = cur.fetchone()
            if row is None:
                return None
            columns = [desc[0] for desc in cur.description]
            return dict(zip(columns, row))
    finally:
        if conn:
            conn.close()


def search_available_buses(source: str, destination: str, travel_date: str):
    """Find available schedules for the requested route and date."""
    sql = """
        SELECT
            s.schedule_id,
            s.travel_date,
            s.departure_time,
            s.arrival_time,
            s.route_id,
            s.bus_id,
            b.bus_number,
            b.bus_type,
            b.total_seats,
            bo.operator_id,
            bo.operator_name,
            r.source,
            r.destination,
            r.distance_km,
            r.estimated_time
        FROM schedule s
        JOIN route r ON r.route_id = s.route_id
        JOIN bus b ON b.bus_id = s.bus_id
        JOIN bus_operator bo ON bo.operator_id = b.operator_id
        WHERE lower(r.source) = lower(%s)
          AND lower(r.destination) = lower(%s)
          AND s.travel_date = %s
        ORDER BY s.departure_time;
    """

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (source, destination, travel_date))
            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
            return [dict(zip(columns, row)) for row in rows]
    finally:
        if conn:
            conn.close()


def get_same_route_schedules_next_days(source: str, destination: str, start_date: str, days: int = 5, exclude_schedule_id: int = None):
    """Return schedules on the same route after start_date within the next N days."""
    sql = """
        SELECT
            s.schedule_id,
            s.travel_date,
            s.departure_time,
            s.arrival_time,
            s.route_id,
            s.bus_id,
            b.bus_number,
            b.bus_type,
            b.total_seats,
            bo.operator_id,
            bo.operator_name,
            r.source,
            r.destination,
            r.distance_km,
            r.estimated_time
        FROM schedule s
        JOIN route r ON r.route_id = s.route_id
        JOIN bus b ON b.bus_id = s.bus_id
        JOIN bus_operator bo ON bo.operator_id = b.operator_id
        WHERE lower(r.source) = lower(%s)
          AND lower(r.destination) = lower(%s)
          AND s.travel_date > %s::date
          AND s.travel_date <= (%s::date + (%s * INTERVAL '1 day'))
          AND (%s IS NULL OR s.schedule_id <> %s)
        ORDER BY s.travel_date, s.departure_time;
    """

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (source, destination, start_date, start_date, days, exclude_schedule_id, exclude_schedule_id))
            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
            return [dict(zip(columns, row)) for row in rows]
    finally:
        if conn:
            conn.close()


def get_popular_routes(limit: int = 5):
    """Fetch top routes based on available schedules."""
    sql = """
        SELECT
            r.source,
            r.destination,
            r.estimated_time,
            COUNT(s.schedule_id) AS schedule_count,
            (r.distance_km * 5) AS starting_fare
        FROM route r
        JOIN schedule s ON r.route_id = s.route_id
        GROUP BY r.route_id, r.source, r.destination, r.estimated_time, r.distance_km
        ORDER BY schedule_count DESC
        LIMIT %s;
    """
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, (limit,))
            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
            return [dict(zip(columns, row)) for row in rows]
    finally:
        if conn:
            conn.close()


def get_system_stats():
    """Fetch total counts for dashboard stats."""
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM bus;")
            total_buses = cur.fetchone()[0]
            
            cur.execute("SELECT COUNT(*) FROM route;")
            total_routes = cur.fetchone()[0]
            
            cur.execute("SELECT COUNT(*) FROM booking;")
            total_bookings = cur.fetchone()[0]
            
            cur.execute("SELECT COUNT(*) FROM users;")
            total_users = cur.fetchone()[0]
            
            return {
                "total_buses": total_buses,
                "total_routes": total_routes,
                "total_bookings": total_bookings,
                "total_users": total_users
            }
    except Exception:
        return {"total_buses": 0, "total_routes": 0, "total_bookings": 0, "total_users": 0}
    finally:
        if conn:
            conn.close()
