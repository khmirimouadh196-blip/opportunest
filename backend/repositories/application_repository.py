# application_repository.py – persistence layer: applications (association class Student – Opportunity) and notes.

from db.database import Database


class ApplicationRepository:
    def __init__(self):
        self.db = Database.get_instance()

    def find_by_student(self, student_id):  # Track applications: all applications of one student
        return self.db.query(
            """SELECT a.id, a.status, a.message, a.applied_at, a.updated_at, a.opportunity_id,
                      o.title, o.organization, o.type, o.deadline, o.link, o.status AS listing_status
               FROM applications a JOIN opportunities o ON o.id = a.opportunity_id
               WHERE a.student_id = %s ORDER BY a.updated_at DESC, a.id DESC""", (student_id,))

    def find_by_opportunity(self, opportunity_id):  # View applicants (+ their profile and CV)
        return self.db.query(
            """SELECT a.id, a.status, a.message, a.applied_at, a.updated_at,
                      u.id AS student_id, u.full_name, u.email, u.field, u.level, u.interests,
                      c.file_name AS cv_file_name
               FROM applications a
               JOIN users u ON u.id = a.student_id
               LEFT JOIN cvs c ON c.student_id = a.student_id
               WHERE a.opportunity_id = %s ORDER BY a.applied_at ASC, a.id ASC""", (opportunity_id,))

    def find_by_id(self, application_id):  # one application + what the rules and observers need
        rows = self.db.query(
            """SELECT a.*, o.title, o.created_by AS owner_id, u.email, u.full_name
               FROM applications a
               JOIN opportunities o ON o.id = a.opportunity_id
               JOIN users u ON u.id = a.student_id
               WHERE a.id = %s""", (application_id,))
        return rows[0] if rows else None

    def find_one(self, student_id, opportunity_id):  # has this student already applied?
        rows = self.db.query("SELECT * FROM applications WHERE student_id = %s AND opportunity_id = %s",
                             (student_id, opportunity_id))
        return rows[0] if rows else None

    def insert(self, student_id, opportunity_id, message):  # Apply to opportunity (status APPLIED by default)
        return self.db.execute(
            "INSERT INTO applications (student_id, opportunity_id, message) VALUES (%s, %s, %s)",
            (student_id, opportunity_id, message))

    def update_status(self, application_id, status):  # Update application status (club member)
        self.db.execute("UPDATE applications SET status = %s WHERE id = %s", (status, application_id))

    # ---------- Notes (composition: Application 1 ◆— 0..* Note) ----------
    def add_note(self, application_id, text):
        return self.db.execute("INSERT INTO notes (application_id, text) VALUES (%s, %s)", (application_id, text))

    def find_notes(self, application_ids):  # the notes of several applications at once
        if not application_ids:          # "IN ()" is not valid SQL, so stop here
            return []
        return self.db.query("SELECT * FROM notes WHERE application_id IN %s ORDER BY created_at ASC, id ASC",
                             (tuple(application_ids),))
