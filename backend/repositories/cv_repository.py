# cv_repository.py – persistence layer: the CV of a student (0..1 per student).

from db.database import Database


class CvRepository:
    def __init__(self):
        self.db = Database.get_instance()

    def find_by_student(self, student_id):  # the CV of one student, or None
        rows = self.db.query("SELECT * FROM cvs WHERE student_id = %s", (student_id,))
        return rows[0] if rows else None

    def save(self, student_id, file_name, path):  # uploads the first CV, or replaces the old one (replace())
        self.db.execute(
            """INSERT INTO cvs (student_id, file_name, path) VALUES (%s, %s, %s)
               ON DUPLICATE KEY UPDATE file_name = VALUES(file_name), path = VALUES(path),
                                       uploaded_at = CURRENT_TIMESTAMP""",
            (student_id, file_name, path))  # student_id is UNIQUE, so a second upload updates the same row
