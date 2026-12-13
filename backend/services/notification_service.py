# notification_service.py – business layer: notifications for the bell icon.


class NotificationService:
    def __init__(self, notification_repository):
        self.notifications = notification_repository

    def list(self, user_id):             # the notifications of the logged-in user
        return self.notifications.find_by_user(user_id)

    def mark_all_read(self, user_id):    # marks all of them as read (when the bell is opened)
        self.notifications.mark_all_read(user_id)
