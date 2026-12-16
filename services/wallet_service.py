"""
services/wallet_service.py
──────────────────────────
Service layer for Wallet operations.
"""

from utils.session_manager import get_current_user
from database.wallet_repository import (
    get_wallet, 
    create_wallet, 
    add_transaction, 
    get_wallet_stats, 
    get_transaction_count,
    get_transactions_paginated
)
from database.notification_repository import create_notification

def add_funds(amount: float) -> bool:
    user = get_current_user()
    if not user or "user_id" not in user:
        return False
        
    userid = user["user_id"]
    
    wallet = get_wallet(userid)
    if not wallet:
        wallet = create_wallet(userid)
        
    new_balance = float(wallet['balance']) + amount
    
    success = add_transaction(
        userid=userid, walletid=wallet['walletid'], tx_type='Credit',
        amount=amount, desc="Funds Added", balance_after=new_balance, reference="Deposit"
    )
    if success:
        create_notification(userid, None, f'PKR {amount:,.2f} added to your wallet successfully.', 'wallet')
    return success

def get_wallet_summary(page: int = 1, limit: int = 5, filter_option: str = "All Transactions") -> dict:
    user = get_current_user()
    if not user or "user_id" not in user:
        return {}
        
    userid = user["user_id"]
    
    wallet = get_wallet(userid)
    if not wallet:
        wallet = create_wallet(userid)
        
    stats = get_wallet_stats(userid)
    
    # UI string to Database String
    db_filter = "All"
    if filter_option == "Credit Only": db_filter = "Credit"
    elif filter_option == "Debit Only": db_filter = "Debit"
    
    offset = (page - 1) * limit
    total_filtered_count = get_transaction_count(userid, db_filter)
    transactions = get_transactions_paginated(userid, limit, offset, db_filter)
    
    return {
        "balance": float(wallet['balance']),
        "total_added": stats["total_added"],
        "total_spent": stats["total_spent"],
        "total_count": total_filtered_count,
        "last_transaction": stats["last_transaction"],
        "transactions": transactions
    }