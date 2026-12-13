# listing_report_repository.py – persistence layer: reports about outdated or suspicious listings.

from db.database import Database


class ListingReportRepository:
    def __init__(self):
        self.db = Database.get_instance()

    def find_open(self):                 # the reports an admin still has to handle
        return self.db.query(
            """SELECT r.*, o.title, o.organization, o.status AS listing_status, u.full_name AS reporter_name
               FROM listing_reports r
               JOIN opportunities o ON o.id = r.opportunity_id
               LEFT JOIN users u ON u.id = r.student_id
               WHERE r.status = 'OPEN' ORDER BY r.created_at ASC, r.id ASC""")

    def find_by_id(self, report_id):
        rows = self.db.query("SELECT * FROM listing_reports WHERE id = %s", (report_id,))
        return rows[0] if rows else None

    def create(self, opportunity_id, student_id, reason):  # used by "Report listing" (planned in the use case diagram)
        return self.db.execute(
            "INSERT INTO listing_reports (opportunity_id, student_id, reason) VALUES (%s, %s, %s)",
            (opportunity_id, student_id, reason))

    def mark_handled(self, report_id, status, admin_id):  # DISMISSED or LISTING_REJECTED
        self.db.execute(
            "UPDATE listing_reports SET status = %s, handled_by = %s, handled_at = CURRENT_TIMESTAMP WHERE id = %s",
            (status, admin_id, report_id))
