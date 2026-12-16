from utils.session_manager import get_current_user
from database.user_repository import get_user_by_id, update_user_profile, find_user_by_email, find_user_by_username
from utils.password_hasher import hash_password
from database.notification_repository import create_notification
def get_profile() -> dict:
    """
    Fetches the latest profile data directly from the PostgreSQL database.
    """
    session_user = get_current_user()
    
    user_id = session_user.get("user_id")
    
    if not user_id:
        return {}

    db_user = get_user_by_id(user_id)
    
    if db_user:
        # Date format handling
        dob_val = db_user.get("dob")
        dob_str = dob_val.strftime("%d %b %Y") if hasattr(dob_val, 'strftime') else "15 Mar 2002"
        
        created_val = db_user.get("createdat")
        member_since = created_val.strftime("%B %Y") if hasattr(created_val, 'strftime') else "May 2025"

        return {
            "userid":        db_user.get("userid"),
            "full_name":     db_user.get("name") or "",
            "email":         db_user.get("email") or "",
            "username":      db_user.get("username") or "",
            "phone":         db_user.get("phone") or "",
            "date_of_birth": dob_str,
            "gender":        db_user.get("gender") or "Male",
            "address":       db_user.get("address") or "",
            "status":        db_user.get("status") or "Active",
            "member_since":  member_since
        }
    
    print(f"DEBUG: User not found in database for ID: {user_id}")
    return {}

from datetime import datetime

def update_profile(profile_data: dict) -> tuple[bool, str]:

    print("UPDATE PROFILE CALLED")

    session_user = get_current_user()

    print("SESSION =", session_user)

    if not session_user:
        print("No session found")
        return False, "Session expired."

    if "user_id" not in session_user:
        print("user_id missing from session")
        return False, "User ID missing from session."

    existing_email = find_user_by_email(profile_data["email"])
    if existing_email and existing_email["userid"] != session_user["user_id"]:
        return False, "Email address is already in use."
        
    existing_username = find_user_by_username(profile_data["username"])
    if existing_username and existing_username["userid"] != session_user["user_id"]:
        return False, "Username is already in use."

    try:
        dob_obj = datetime.strptime(
            profile_data["date_of_birth"],
            "%d %b %Y"
        )

        formatted_dob = dob_obj.strftime("%Y-%m-%d")

    except Exception as e:
        print("Date Error:", e)
        return False, "Invalid Date of Birth format."

    success = update_user_profile(
        userid=session_user["user_id"],
        name=profile_data["full_name"],
        email=profile_data["email"],
        username=profile_data["username"],
        phone=profile_data["phone"],
        dob=formatted_dob,
        gender=profile_data["gender"],
        address=profile_data["address"],
        hashed_password=None
    )
    if success:
        session_user["name"] = profile_data["full_name"]
        session_user["email"] = profile_data["email"]
        session_user["username"] = profile_data["username"]
        create_notification(session_user["user_id"], None, 'Your profile information was updated successfully.', 'account')
        return True, "Profile updated successfully."
        
    return False, "Database error occurred."


def update_password(new_password: str) -> tuple[bool, str]:

    print("UPDATE PASSWORD CALLED")

    session_user = get_current_user()

    print("SESSION =", session_user)

    if not session_user:
        print("No session found")
        return False, "Session expired."

    if "user_id" not in session_user:
        print("user_id missing from session")
        return False, "User ID missing from session."

    hashed_pw = hash_password(new_password)

    current_data = get_user_by_id(
        session_user["user_id"]
    )

    if not current_data:
        print("User not found in database")
        return False, "User not found in database."

    success = update_user_profile(
        userid=session_user["user_id"],
        name=current_data["name"],
        email=current_data["email"],
        username=current_data["username"],
        phone=current_data["phone"],
        dob=current_data["dob"],
        gender=current_data["gender"],
        address=current_data["address"],
        hashed_password=hashed_pw
    )
    
    if success:
        create_notification(session_user["user_id"], None, 'Your account password was changed successfully.', 'account')
        return True, "Password updated successfully."
        
    return False, "Database error occurred."