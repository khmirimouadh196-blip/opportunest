# notification_repository.py – persistence layer: notifications shown in the bell.

from db.database import Database


class NotificationRepository:
    def __init__(self):
        self.db = Database.get_instance()

    def find_by_user(self, user_id):     # the 20 most recent notifications of one user
        return self.db.query(
            "SELECT * FROM notifications WHERE user_id = %s ORDER BY sent_at DESC, id DESC LIMIT 20", (user_id,))

    def create(self, user_id, message):  # saves a new notification (is_read = FALSE by default)
        self.db.execute("INSERT INTO notifications (user_id, message) VALUES (%s, %s)", (user_id, message))

    def mark_all_read(self, user_id):    # called when the user opens the bell
        self.db.execute("UPDATE notifications SET is_read = TRUE WHERE user_id = %s", (user_id,))
