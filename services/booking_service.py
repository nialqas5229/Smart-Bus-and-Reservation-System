"""Booking service layer for creating and retrieving bookings."""

from utils.session_manager import get_current_user
from database.booking_repository import (
    create_booking as repo_create_booking,
    create_booking_seat as repo_create_booking_seat,
    create_booking_history as repo_create_booking_history,
    get_bookings_by_user as repo_get_bookings_by_user,
    update_booking as repo_update_booking,
    get_booking as repo_get_booking,
    cancel_booking as repo_cancel_booking,
    modify_booking as repo_modify_booking,
    link_passenger_to_booking as repo_link_passenger_to_booking,
    clear_booking_passengers as repo_clear_booking_passengers,
    get_booking_passengers as repo_get_booking_passengers,
)
from database.notification_repository import create_notification
from database.wallet_repository import add_transaction, create_wallet, get_wallet


def create_booking_record(scheduleid: int, fare: float, finalamount: float, paymentstatus: str = 'Unpaid', bookingstatus: str = 'Pending', discountid: int = None):
    """Create a booking for the active user."""
    user = get_current_user()
    if not user or 'user_id' not in user:
        raise RuntimeError('User must be logged in to create a booking.')

    userid = user['user_id']
    booking_id = repo_create_booking(userid, scheduleid, fare, finalamount, bookingstatus, paymentstatus, discountid)
    create_notification(userid, booking_id, 'Your booking was created and is pending payment.', 'booking')
    return booking_id


def create_booking_notification(bookingid: int, message: str, notif_type: str = 'booking'):
    """Create a notification for the current user and booking."""
    user = get_current_user()
    if not user or 'user_id' not in user:
        return None
    return create_notification(user['user_id'], bookingid, message, notif_type)


def add_booking_seat(bookingid: int, seatid: int):
    """Associate a seat with a booking."""
    return repo_create_booking_seat(bookingid, seatid)

def clear_booking_passengers(bookingid: int):
    """Clear existing passenger links for a booking."""
    return repo_clear_booking_passengers(bookingid)

def get_booking_passengers(bookingid: int):
    """Fetch all passengers associated with a booking."""
    return repo_get_booking_passengers(bookingid)

def link_booking_passenger(bookingid: int, passengerid: int):
    """Associate a passenger securely with a booking."""
    return repo_link_passenger_to_booking(bookingid, passengerid)

def add_booking_history(bookingid: int, action: str, olddata: str = None, newdata: str = None):
    """Record the booking history change."""
    user = get_current_user()
    userid = user.get('user_id') if user else None
    return repo_create_booking_history(bookingid, userid, action, olddata, newdata)


def get_user_bookings():
    """Fetch current user's bookings."""
    user = get_current_user()
    if not user or 'user_id' not in user:
        return []

    return repo_get_bookings_by_user(user['user_id'])


def update_booking_status(bookingid: int, bookingstatus: str = None, paymentstatus: str = None):
    """Update booking status and/or payment status."""
    return repo_update_booking(bookingid, bookingstatus, paymentstatus)


def get_booking_details(bookingid: int):
    """Fetch a single booking's details."""
    return repo_get_booking(bookingid)


def cancel_booking_record(bookingid: int, reason: str = 'Cancelled by passenger'):
    """Cancel a booking for the current user."""
    user = get_current_user()
    if not user or 'user_id' not in user:
        raise RuntimeError('User must be logged in to cancel a booking.')

    quote = get_cancellation_quote(bookingid)
    result = repo_cancel_booking(bookingid, user['user_id'], reason, quote['refund_amount'])
    if result and quote['refund_amount'] > 0:
        _credit_wallet(user['user_id'], quote['refund_amount'], f"Refund for cancelled booking #{bookingid}", f"Cancellation {bookingid}")
    if result:
        create_notification(user['user_id'], bookingid, f'Your booking #{bookingid} has been successfully cancelled.', 'booking')
    return result


def get_cancellation_quote(bookingid: int):
    """Return booking amount, fee and refund amount for cancellation."""
    booking = repo_get_booking(bookingid)
    if not booking:
        raise ValueError('Booking not found.')

    amount = float(booking.get('finalamount') or 0)
    paymentstatus = str(booking.get('paymentstatus') or '').upper()
    fee = round(amount * 0.10, 2) if paymentstatus == 'PAID' else 0.0
    refund = max(amount - fee, 0.0) if paymentstatus == 'PAID' else 0.0
    return {
        'booking_amount': amount,
        'cancellation_fee': fee,
        'refund_amount': refund,
    }


def get_modification_quote(bookingid: int, selected_seat_ids: list[int], fare_per_seat: float):
    """Calculate old/new fare values for modification."""
    booking = repo_get_booking(bookingid)
    if not booking:
        raise ValueError('Booking not found.')

    old_total = float(booking.get('finalamount') or 0)
    new_total = len(selected_seat_ids or []) * float(fare_per_seat or 0)
    difference = round(new_total - old_total, 2)
    return {
        'old_total': old_total,
        'new_total': new_total,
        'difference': difference,
        'additional_payment': max(difference, 0.0),
        'refund_amount': abs(difference) if difference < 0 else 0.0,
    }


def apply_booking_modification(bookingid: int, new_scheduleid: int, selected_seat_ids: list[int], new_passenger_ids: list[int], fare_per_seat: float):
    """Apply a booking modification and credit refund when applicable."""
    user = get_current_user()
    if not user or 'user_id' not in user:
        raise RuntimeError('User must be logged in to modify a booking.')

    quote = get_modification_quote(bookingid, selected_seat_ids, fare_per_seat)
    if quote['additional_payment'] > 0:
        raise ValueError('Additional payment is required before applying this modification.')

    result = repo_modify_booking(
        bookingid,
        user['user_id'],
        new_scheduleid,
        selected_seat_ids,
        new_passenger_ids,
        quote['new_total'],
        quote['difference'],
        0.0
    )
    if result and quote['refund_amount'] > 0:
        _credit_wallet(user['user_id'], quote['refund_amount'], f"Refund for modified booking #{bookingid}", f"Modification {bookingid}")
    if result:
        create_notification(user['user_id'], bookingid, f'Your booking #{bookingid} has been successfully modified.', 'booking')
    return quote


def apply_paid_booking_modification(bookingid: int, new_scheduleid: int, selected_seat_ids: list[int], new_passenger_ids: list[int], fare_per_seat: float):
    """Apply a modification after any additional payment has succeeded."""
    user = get_current_user()
    if not user or 'user_id' not in user:
        raise RuntimeError('User must be logged in to modify a booking.')

    quote = get_modification_quote(bookingid, selected_seat_ids, fare_per_seat)
    repo_modify_booking(
        bookingid,
        user['user_id'],
        new_scheduleid,
        selected_seat_ids,
        new_passenger_ids,
        quote['new_total'],
        quote['difference'],
        quote['additional_payment']
    )

    if quote['additional_payment'] > 0:
        create_notification(user['user_id'], bookingid, f"PKR {quote['additional_payment']:,.2f} deducted from wallet for modification.", 'wallet')

    create_notification(user['user_id'], bookingid, f'Your booking #{bookingid} has been successfully modified.', 'booking')
    return quote


def _credit_wallet(userid: int, amount: float, desc: str, reference: str):
    wallet = get_wallet(userid)
    if not wallet:
        wallet = create_wallet(userid)
    new_balance = float(wallet['balance']) + float(amount)
    ok = add_transaction(
        userid=userid,
        walletid=wallet['walletid'],
        tx_type='Credit',
        amount=amount,
        desc=desc,
        balance_after=new_balance,
        reference=reference,
    )
    if not ok:
        raise RuntimeError('Unable to credit wallet refund.')
    create_notification(userid, None, f'Refund of PKR {amount:,.2f} credited to your wallet.', 'wallet')
    return True
