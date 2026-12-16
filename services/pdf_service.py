from services.booking_service import get_booking_details
from utils.pdf_generator import format_generated_date, generate_ticket_pdf
from database.notification_repository import create_notification
from utils.session_manager import get_current_user


def _value(booking, key):
    value = booking.get(key)
    return value if value not in (None, "") else "N/A"


def generate_ticket_pdf_for_booking(booking_id, path):
    """Load booking data and generate a ticket PDF."""
    booking = get_booking_details(booking_id)
    if not booking:
        raise ValueError("Booking not found.")

    lines = [
        "SMART BUS TICKET",
        "",
        f"Booking ID: #{_value(booking, 'booking_id')}",
        f"Booking Status: {_value(booking, 'bookingstatus')}",
        f"Passenger Names: {_value(booking, 'passenger_names')}",
        f"CNIC: {_value(booking, 'passenger_cnics')}",
        f"Route: {_value(booking, 'source')} to {_value(booking, 'destination')}",
        f"Source: {_value(booking, 'source')}",
        f"Destination: {_value(booking, 'destination')}",
        f"Operator: {_value(booking, 'operator_name')}",
        f"Bus Number: {_value(booking, 'bus_number')}",
        f"Seat Numbers: {_value(booking, 'seat_numbers')}",
        f"Travel Date: {_value(booking, 'travel_date')}",
        f"Departure Time: {_value(booking, 'departure_time')}",
        f"Arrival Time: {_value(booking, 'arrival_time')}",
        f"Booking Amount: PKR {float(booking.get('finalamount') or 0):,.2f}",
        f"Payment Status: {_value(booking, 'paymentstatus')}",
        f"Generated Date: {format_generated_date()}",
    ]
    generate_ticket_pdf(path, lines)
    user = get_current_user()
    if user and 'user_id' in user:
        create_notification(user['user_id'], booking_id, f'Ticket PDF for booking #{booking_id} downloaded.', 'pdf')
    return path
