# email_notifier.py – concrete observer 2: the use case "Send email notification".
# It talks to the external actor "Email Service". For the demo the email is SIMULATED
# (printed in the terminal). Sending real emails needs an SMTP server (future work).

from observers.notification_observer import NotificationObserver


class EmailNotifier(NotificationObserver):
    def update(self, event):
        if not event.get("email"):       # no address → nothing to send
            return
        print(f"[Email Service] (simulated) To: {event['email']} | Subject: OpportuNest | {event['message']}", flush=True)
