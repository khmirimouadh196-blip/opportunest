# user.py – business rules of the User class hierarchy (Student, ClubMember, Admin) from the class diagram.

from utils.app_error import AppError

MAX_INTERESTS = 5                        # interests : String [0..5]


def parse_interests(text):               # "web, AI , robotics" → "web, AI, robotics" (checked)
    items = [s.strip() for s in str(text or "").split(",") if s.strip()]
    if len(items) > MAX_INTERESTS:
        raise AppError(400, f"You can give at most {MAX_INTERESTS} interests")
    return ", ".join(items) or None      # saved as one text, or NULL when empty


def is_profile_complete(user):           # derived attribute /isProfileComplete of Student
    return bool(user.get("full_name") and user.get("field") and user.get("level"))


def is_active(user):                     # derived attribute /isActive of User
    return user.get("account_status") == "ACTIVE"
