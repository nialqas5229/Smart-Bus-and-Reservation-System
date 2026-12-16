# TODO
import bcrypt


def hash_password(plain_password: str) -> str:
    """
    Hash a plain-text password using bcrypt.

    - Generates a unique salt automatically on every call.
    - Work factor (rounds) is set to 12 for a good
      balance between security and performance.

    Args:
        plain_password: The raw password string entered by the user.

    Returns:
        A bcrypt hashed password string (UTF-8 decoded).
    """
    password_bytes = plain_password.encode("utf-8")
    salt           = bcrypt.gensalt(rounds=12)
    hashed_bytes   = bcrypt.hashpw(password_bytes, salt)
    return hashed_bytes.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain-text password against a stored bcrypt hash.

    Args:
        plain_password:  The raw password string entered by the user.
        hashed_password: The bcrypt hash retrieved from the database.

    Returns:
        True  – password matches the hash
        False – password does not match
    """
    try:
        password_bytes = plain_password.encode("utf-8")
        hashed_bytes   = hashed_password.encode("utf-8")
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    except Exception:
        return False