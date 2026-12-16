"""Payment service layer for wallet and cash checkout."""

from utils.session_manager import get_current_user
from database.wallet_repository import get_wallet
from database.payment_repository import create_payment, get_payment_method_by_name, process_wallet_payment_transaction
from database.booking_repository import create_booking_history
from database.notification_repository import create_notification


def get_wallet_balance():
    """Return the current wallet balance for the logged-in user."""
    user = get_current_user()
    if not user or 'user_id' not in user:
        return 0.0

    wallet = get_wallet(user['user_id'])
    return float(wallet['balance']) if wallet else 0.0


def process_wallet_payment(bookingid: int, amount: float, transactionid: str = None):
    """Deduct from wallet and create a payment record."""
    user = get_current_user()
    if not user or 'user_id' not in user:
        raise RuntimeError('User must be logged in for wallet payment.')

    userid = user['user_id']
    payment_method = get_payment_method_by_name('Wallet')
    payment_method_id = payment_method['payment_method_id'] if payment_method else 1

    try:
        payment_id = process_wallet_payment_transaction(userid, bookingid, amount, payment_method_id, transactionid)
    except ValueError as e:
        if str(e) == "Insufficient wallet balance.":
            create_notification(userid, bookingid, 'Payment failed due to insufficient wallet balance.', 'payment')
        raise

    create_notification(userid, bookingid, f'PKR {amount:,.2f} deducted from wallet.', 'wallet')
    create_notification(
        userid=userid,
        bookingid=bookingid,
        message=f'Your payment of PKR {amount:.2f} was completed from wallet.',
        notif_type='payment',
    )

    return payment_id


def process_cash_payment(bookingid: int, amount: float):
    """Create a cash payment record and notification."""
    user = get_current_user()
    if not user or 'user_id' not in user:
        raise RuntimeError('User must be logged in for cash payment.')

    userid = user['user_id']
    payment_method = get_payment_method_by_name('Cash')
    payment_id = create_payment(
        bookingid=bookingid,
        payment_method_id=payment_method['payment_method_id'] if payment_method else 2,
        amount=amount,
        payment_type='Cash',
        paymentstatus='Pending',
        transactionid=None,
    )

    create_booking_history(bookingid, userid, 'Cash Payment', None, f'Cash payment pending for PKR {amount:.2f}')
    create_notification(
        userid=userid,
        bookingid=bookingid,
        message=f'Your booking was created and will be paid in cash at boarding.',
        notif_type='payment',
    )

    return payment_id
