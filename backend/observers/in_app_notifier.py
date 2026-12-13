# in_app_notifier.py – concrete observer 1: saves a notification that the user sees in the bell icon.

from observers.notification_observer import NotificationObserver


class InAppNotifier(NotificationObserver):
    def __init__(self, notification_repository):  # receives the repository that saves notifications
        self.notification_repository = notification_repository

    def update(self, event):             # called by a Subject (ApplicationService, OpportunityService)
        self.notification_repository.create(event["user_id"], event["message"][:255])  # max 255 characters
