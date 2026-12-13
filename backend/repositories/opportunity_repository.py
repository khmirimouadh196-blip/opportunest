# opportunity_repository.py – persistence layer: all the SQL about opportunities.

from db.database import Database

# o.* + the derived attributes of the class diagram (/isExpired, /daysLeft, /applicantCount)
COLUMNS = """o.*,
  (o.deadline < CURDATE()) AS is_expired,
  DATEDIFF(o.deadline, CURDATE()) AS days_left,
  (SELECT COUNT(*) FROM applications a WHERE a.opportunity_id = o.id AND a.status <> 'WITHDRAWN') AS applicant_count"""

ROW_COLUMNS = ["type", "title", "description", "organization", "field", "location", "deadline", "link",
               "duration_months", "paid", "event_date", "max_team_size", "country", "amount"]  # columns written from to_row()


class OpportunityRepository:
    def __init__(self):
        self.db = Database.get_instance()

    def find_visible(self, filters):     # Browse / Filter: only listings visible to students
        sql = f"SELECT {COLUMNS} FROM opportunities o WHERE o.status = 'VALIDATED' AND o.deadline >= CURDATE()"
        params = []
        if filters.get("type"):
            sql += " AND o.type = %s"; params.append(filters["type"])
        if filters.get("field"):
            sql += " AND o.field LIKE %s"; params.append(f"%{filters['field']}%")  # field contains the text
        if filters.get("location"):
            sql += " AND o.location LIKE %s"; params.append(f"%{filters['location']}%")
        if filters.get("deadline"):
            sql += " AND o.deadline <= %s"; params.append(filters["deadline"])  # deadline before the chosen date
        if filters.get("q"):              # keyword search in 3 columns
            sql += " AND (o.title LIKE %s OR o.organization LIKE %s OR o.description LIKE %s)"
            params += [f"%{filters['q']}%"] * 3
        sql += " ORDER BY o.deadline ASC"  # closest deadline first
        return self.db.query(sql, params)

    def find_by_id(self, opportunity_id):  # one opportunity + its owner's name and email (for notifications)
        rows = self.db.query(
            f"""SELECT {COLUMNS}, u.full_name AS owner_name, u.email AS owner_email
                FROM opportunities o LEFT JOIN users u ON u.id = o.created_by WHERE o.id = %s""", (opportunity_id,))
        return rows[0] if rows else None

    def find_by_owner(self, user_id):    # View my listings (+ the comment of the last review)
        return self.db.query(
            f"""SELECT {COLUMNS},
                  (SELECT r.comment FROM review_decisions r WHERE r.opportunity_id = o.id
                   ORDER BY r.decided_at DESC, r.id DESC LIMIT 1) AS last_review_comment
                FROM opportunities o WHERE o.created_by = %s ORDER BY o.created_at DESC, o.id DESC""", (user_id,))

    def find_by_status(self, status):    # e.g. all PENDING listings for the admin
        return self.db.query(
            f"""SELECT {COLUMNS}, u.full_name AS owner_name, u.club_name AS owner_club
                FROM opportunities o LEFT JOIN users u ON u.id = o.created_by
                WHERE o.status = %s ORDER BY o.created_at ASC, o.id ASC""", (status,))

    def insert(self, row, status, user_id):  # row = opportunity.to_row(), built by a factory
        values = [row[c] for c in ROW_COLUMNS] + [status, user_id]
        columns = ", ".join(ROW_COLUMNS + ["status", "created_by"])
        placeholders = ", ".join(["%s"] * len(values))
        return self.db.execute(f"INSERT INTO opportunities ({columns}) VALUES ({placeholders})", values)

    def update(self, opportunity_id, row, status):  # saves an edited listing (and its new status)
        assignments = ", ".join(f"{c} = %s" for c in ROW_COLUMNS + ["status"])
        self.db.execute(f"UPDATE opportunities SET {assignments} WHERE id = %s",
                        [row[c] for c in ROW_COLUMNS] + [status, opportunity_id])

    def update_status(self, opportunity_id, status):  # validate, reject or close
        self.db.execute("UPDATE opportunities SET status = %s WHERE id = %s", (status, opportunity_id))

    def delete(self, opportunity_id):    # its bookmarks, applications and reports go too (ON DELETE CASCADE)
        self.db.execute("DELETE FROM opportunities WHERE id = %s", (opportunity_id,))
