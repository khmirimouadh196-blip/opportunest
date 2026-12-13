# auth_service.py – business layer: Register, Request club account, Log in, Manage profile.

import re

from models.user import is_profile_complete, parse_interests
from utils import jwt_util
from utils.app_error import AppError
from utils.password import check_password, hash_password


def _clean(value):                       # text without spaces at the ends ('' if missing)
    return str(value or "").strip()


class AuthService:
    def __init__(self, user_repository, cv_repository):  # receives the repositories (dependency injection)
        self.users = user_repository
        self.cvs = cv_repository

    def register(self, data):
        """Register (Student) and Request club account (ClubMember).
        Nobody can register as ADMIN: admin accounts are created by the setup script."""
        full_name = _clean(data.get("fullName"))
        email = _clean(data.get("email")).lower()  # "A@b.tn" = "a@b.tn"
        password = data.get("password") or ""
        is_club = data.get("role") == "CLUB_MEMBER"  # anything else becomes STUDENT

        if not full_name or not email or not password:
            raise AppError(400, "Name, email and password are required")
        if not re.fullmatch(r"\S+@\S+\.\S+", email):
            raise AppError(400, "Email is not valid")
        if len(password) < 6:
            raise AppError(400, "Password must have at least 6 characters")
        if self.users.find_by_email(email):
            raise AppError(400, "This email is already used")

        club_name = _clean(data.get("clubName"))
        if is_club and not club_name:
            raise AppError(400, "The club name is required to request a club account")

        user_id = self.users.create({
            "full_name": full_name, "email": email,
            "password_hash": hash_password(password),  # the HASH, never the password itself
            "role": "CLUB_MEMBER" if is_club else "STUDENT",
            "account_status": "PENDING_VERIFICATION" if is_club else "ACTIVE",  # a club waits for "Verify club account"
            "field": None if is_club else (_clean(data.get("field")) or None),
            "level": None if is_club else (_clean(data.get("level")) or None),
            "interests": None if is_club else parse_interests(data.get("interests")),  # at most 5 interests
            "club_name": club_name if is_club else None,
            "proof_document": (_clean(data.get("proofDocument")) or None) if is_club else None,
        })
        if is_club:                      # no session yet: the admin must verify the club first
            return {"pending": True,
                    "message": "Your club account request was sent. You can log in after an admin verifies it."}
        return self._session({"id": user_id, "full_name": full_name, "email": email, "role": "STUDENT"})

    def login(self, email, password):    # checks email + password + account status
        user = self.users.find_by_email(_clean(email).lower())
        if not user or not check_password(password or "", user["password_hash"]):
            raise AppError(401, "Invalid email or password")  # same message: attackers cannot guess which one was wrong
        if user["account_status"] == "PENDING_VERIFICATION":
            raise AppError(403, "Your club account is waiting for verification by an admin")
        if user["account_status"] == "BLOCKED":
            raise AppError(403, "Your account is blocked. Contact the administration.")
        return self._session(user)

    def get_profile(self, user_id):      # reads the profile of the logged-in user
        user = self.users.find_by_id(user_id)
        if not user:
            raise AppError(404, "User not found")
        if user["role"] == "STUDENT":    # Student: completeness + CV
            user["is_profile_complete"] = is_profile_complete(user)
            cv = self.cvs.find_by_student(user_id)
            user["cv"] = {"fileName": cv["file_name"], "uploadedAt": cv["uploaded_at"]} if cv else None
        return user

    def update_profile(self, user_id, data):  # Manage profile
        user = self.get_profile(user_id)
        full_name = _clean(data.get("fullName"))
        if not full_name:
            raise AppError(400, "Name is required")
        is_student = user["role"] == "STUDENT"
        self.users.update_profile(user_id, {
            "full_name": full_name,
            "field": (_clean(data.get("field")) or None) if is_student else None,
            "level": (_clean(data.get("level")) or None) if is_student else None,
            "interests": parse_interests(data.get("interests")) if is_student else None,
            "club_name": None if is_student else (_clean(data.get("clubName")) or user["club_name"]),
        })
        return self.get_profile(user_id)

    def _session(self, user):            # private ("_"): builds the answer sent after login/register
        token = jwt_util.sign({"id": user["id"], "role": user["role"], "name": user["full_name"]})
        return {"token": token, "user": {"id": user["id"], "fullName": user["full_name"],
                                         "email": user["email"], "role": user["role"]}}
