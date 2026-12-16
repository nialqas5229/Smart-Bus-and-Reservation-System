# TODO
from database.connection import test_connection
from database.user_repository import find_user_by_username, find_user_by_email, create_user
from utils.password_hasher import hash_password, verify_password
from utils.session_manager import create_session
from database.notification_repository import create_notification


def login_user(username: str, password: str):

    # Step 1 – test connection
    connected, error = test_connection()
    if not connected:
        return False, f"Database connection failed:\n{error}"

    # Step 2 – find user
    try:
        user = find_user_by_username(username)
    except Exception as e:
        return False, f"Database error:\n{e}"

    if user is None:
        return False, "Invalid username or password."

    # Step 3 – verify password
    if not verify_password(password, user["password"]):
        return False, "Invalid username or password."

    # Step 4 – create session
    create_session(user)

    return True, "Login Successful"


def register_user(name: str, email: str, username: str, password: str):
    # Step 1 – test connection
    connected, error = test_connection()
    if not connected:
        return False, f"Database connection failed:\n{error}"

    try:
        # Step 2 – duplicate username check
        existing_username = find_user_by_username(username)
        if existing_username is not None:
            return False, "Username already exists. Please choose a different username."

        # Step 3 – duplicate email check
        existing_email = find_user_by_email(email)
        if existing_email is not None:
            return False, "Email address is already registered. Please use a different email."

        # Step 4 – hash password
        hashed = hash_password(password)

        # Step 5 – insert user
        new_id = create_user(name, email, username, hashed)
        create_notification(new_id, None, 'Welcome to Smart Bus Reservation System!', 'account')

    except Exception as e:
        return False, f"Database error:\n{e}"

    return True, "Account created successfully!"