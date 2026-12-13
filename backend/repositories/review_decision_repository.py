# review_decision_repository.py – persistence layer: the decisions of the admins (validate / reject + comment).

from db.database import Database


class ReviewDecisionRepository:
    def __init__(self):
        self.db = Database.get_instance()

    def create(self, opportunity_id, admin_id, decision, comment):  # one decision in the history of a listing
        self.db.execute(
            "INSERT INTO review_decisions (opportunity_id, admin_id, decision, comment) VALUES (%s, %s, %s, %s)",
            (opportunity_id, admin_id, decision, comment or None))
