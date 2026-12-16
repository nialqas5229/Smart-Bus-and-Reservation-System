# TODO
from datetime import datetime
# ─────────────────────────────────────────────
#  In-memory session store
#  (lives only for the duration of the process)
# ─────────────────────────────────────────────
_session: dict | None = None


def create_session(user: dict) -> None:
    """
    Store the authenticated user's data in the session.

    Args:
        user: A user record dict returned by user_repository
              (keys: userid, usertypeid, name, email,
                     username, status, createdat)
    """
    global _session
    _session = {
        "user_id":     user.get("userid"),
        "usertypeid":  user.get("usertypeid"),
        "name":        user.get("name"),
        "email":       user.get("email"),
        "username":    user.get("username"),
        "status":      user.get("status"),
        "login_time":  datetime.now(),
    }


def get_session() -> dict | None:
    """
    Return the current session dict, or None if no user is logged in.
    """
    return _session


def is_logged_in() -> bool:
    """
    Return True if an active session exists, False otherwise.
    """
    return _session is not None


def clear_session() -> None:
    """
    Destroy the current session (logout).
    """
    global _session
    _session = None


def get_current_user() -> dict | None:
    """
    Convenience helper — returns the session dict if logged in,
    otherwise None.
    """
    return _session if is_logged_in() else None