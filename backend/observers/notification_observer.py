# notification_observer.py – the Observer interface of the Observer pattern (see subject.py).

from abc import ABC, abstractmethod


class NotificationObserver(ABC):
    @abstractmethod
    def update(self, event):             # event = {"user_id", "email", "message"}
        ...
