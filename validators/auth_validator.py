# TODO
import re


# ─────────────────────────────────────────────
#  Sign Up Validators  (run sequentially –
#  stop and return on the very first failure)
# ─────────────────────────────────────────────

def validate_full_name(name: str):
    """
    Full Name must be provided and contain letters and spaces only.

    Returns:
        (True,  None)          – valid
        (False, error_message) – invalid
    """
    name = name.strip()

    if not name:
        return False, "Full Name is required."

    if not re.fullmatch(r"[A-Za-z ]+", name):
        return False, "Full Name must contain letters only."

    return True, None


def validate_email(email: str):
    """
    Email must be provided and match a standard email format.

    Returns:
        (True,  None)          – valid
        (False, error_message) – invalid
    """
    email = email.strip()

    if not email:
        return False, "Email Address is required."

    pattern = r"^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$"
    if not re.fullmatch(pattern, email):
        return False, "Please enter a valid email address."

    return True, None


def validate_username(username: str):
    """
    Username must be:
        - At least 8 characters
        - Contain both letters and numbers

    Returns:
        (True,  None)          – valid
        (False, error_message) – invalid
    """
    username = username.strip()

    if not username:
        return False, "Username is required."

    if len(username) < 8:
        return False, "Username must be at least 8 characters and contain both letters and numbers."

    has_letter = bool(re.search(r"[A-Za-z]", username))
    has_digit  = bool(re.search(r"[0-9]",   username))

    if not (has_letter and has_digit):
        return False, "Username must be at least 8 characters and contain both letters and numbers."

    return True, None


def validate_password(password: str):
    """
    Password must be:
        - At least 8 characters
        - Contain at least one uppercase letter
        - Contain at least one lowercase letter
        - Contain at least one digit
        - Contain at least one special character

    Returns:
        (True,  None)          – valid
        (False, error_message) – invalid
    """
    if not password:
        return False, "Password is required."

    if len(password) < 8:
        return False, "Password must contain uppercase, lowercase, number and special character."

    has_upper   = bool(re.search(r"[A-Z]",            password))
    has_lower   = bool(re.search(r"[a-z]",            password))
    has_digit   = bool(re.search(r"[0-9]",            password))
    has_special = bool(re.search(r"[^A-Za-z0-9]",     password))

    if not (has_upper and has_lower and has_digit and has_special):
        return False, "Password must contain uppercase, lowercase, number and special character."

    return True, None


def validate_confirm_password(password: str, confirm_password: str):
    """
    Confirm Password must match Password exactly.

    Returns:
        (True,  None)          – valid
        (False, error_message) – invalid
    """
    if not confirm_password:
        return False, "Please confirm your password."

    if password != confirm_password:
        return False, "Passwords do not match."

    return True, None


def validate_terms(accepted: bool):
    """
    Terms & Conditions checkbox must be checked.

    Returns:
        (True,  None)          – valid
        (False, error_message) – invalid
    """
    if not accepted:
        return False, "Please accept Terms and Conditions."

    return True, None


def validate_signup_form(name: str, email: str, username: str,
                         password: str, confirm_password: str,
                         terms_accepted: bool):
    """
    Run all Sign Up validations sequentially.
    Stops and returns on the very first failure.

    Returns:
        (True,  None)          – all fields are valid
        (False, error_message) – first validation that failed
    """
    checks = [
        lambda: validate_full_name(name),
        lambda: validate_email(email),
        lambda: validate_username(username),
        lambda: validate_password(password),
        lambda: validate_confirm_password(password, confirm_password),
        lambda: validate_terms(terms_accepted),
    ]

    for check in checks:
        valid, message = check()
        if not valid:
            return False, message

    return True, None


# ─────────────────────────────────────────────
#  Login Validators
# ─────────────────────────────────────────────

def validate_login_form(username: str, password: str):
    """
    Ensure both username and password fields are filled in.
    Stops and returns on the very first failure.

    Returns:
        (True,  None)          – both fields provided
        (False, error_message) – first empty field found
    """
    if not username.strip():
        return False, "Username is required."

    if not password:
        return False, "Password is required."

    return True, None