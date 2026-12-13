# bookmark_repository.py – persistence layer: bookmarks (association class Student – Opportunity).

from db.database import Database


class BookmarkRepository:
    def __init__(self):
        self.db = Database.get_instance()

    def find_by_student(self, student_id):  # View saved opportunities, closest deadline first
        return self.db.query(
            """SELECT b.id AS bookmark_id, b.saved_at, o.*
               FROM bookmarks b JOIN opportunities o ON o.id = b.opportunity_id
               WHERE b.student_id = %s ORDER BY o.deadline ASC""", (student_id,))

    def insert(self, student_id, opportunity_id):  # IGNORE = no error if it is already bookmarked (UNIQUE pair)
        return self.db.execute(
            "INSERT IGNORE INTO bookmarks (student_id, opportunity_id) VALUES (%s, %s)", (student_id, opportunity_id))

    def delete(self, student_id, opportunity_id):  # removes a bookmark of this student only
        self.db.execute("DELETE FROM bookmarks WHERE student_id = %s AND opportunity_id = %s",
                        (student_id, opportunity_id))
