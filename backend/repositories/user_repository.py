# user_repository.py – persistence layer: all the SQL about users (Student, ClubMember, Admin).

from db.database import Database

PUBLIC_COLUMNS = """id, full_name, email, role, account_status, field, level, interests,
  club_name, proof_document, verified_at, verified_by, created_at"""  # every column EXCEPT the password hash


class UserRepository:
    def __init__(self):
        self.db = Database.get_instance()  # gets THE single database object

    def find_by_email(self, email):      # used by login and register (includes the hash, never sent to the browser)
        rows = self.db.query("SELECT * FROM users WHERE email = %s", (email,))
        return rows[0] if rows else None

    def find_by_id(self, user_id):       # used to show the profile (never returns the hash)
        rows = self.db.query(f"SELECT {PUBLIC_COLUMNS} FROM users WHERE id = %s", (user_id,))
        return rows[0] if rows else None

    def create(self, user):              # inserts a new user and returns its id
        return self.db.execute(
            """INSERT INTO users (full_name, email, password_hash, role, account_status, field, level, interests,
                                  club_name, proof_document)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (user["full_name"], user["email"], user["password_hash"], user["role"], user["account_status"],
             user["field"], user["level"], user["interests"], user["club_name"], user["proof_document"]))

    def update_profile(self, user_id, data):  # saves the profile form (Manage profile)
        self.db.execute(
            "UPDATE users SET full_name = %s, field = %s, level = %s, interests = %s, club_name = %s WHERE id = %s",
            (data["full_name"], data["field"], data["level"], data["interests"], data["club_name"], user_id))

    def find_pending_club_accounts(self):  # club account requests waiting for an admin
        return self.db.query(
            f"SELECT {PUBLIC_COLUMNS} FROM users WHERE role = 'CLUB_MEMBER' "
            "AND account_status = 'PENDING_VERIFICATION' ORDER BY created_at")

    def verify_club_account(self, user_id, admin_id):  # Verify club account: ACTIVE + the "verifies" association
        self.db.execute(
            "UPDATE users SET account_status = 'ACTIVE', verified_at = CURRENT_TIMESTAMP, verified_by = %s WHERE id = %s",
            (admin_id, user_id))
