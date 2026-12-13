# DESIGN PATTERN 2: OBSERVER (behavioral) – the Subject.
# "Define a one-to-many dependency between objects so that when one object changes state,
# all its dependents are notified and updated automatically." (Gamma et al., 1995)
#
# Problem: many use cases end with "Receive ... notification" (new applicant alert, listing decision,
# status notification), and each one «include»s "Send email notification". If the services called the
# bell and the email code directly, they would be tightly coupled to them.
# Solution (same structure as the IndeedPortal / JobSeeker example of the course):
#   - Subject (this class) keeps a list of observers (attach / detach / notify_observers).
#   - ApplicationService and OpportunityService extend Subject.
#   - NotificationObserver = the Observer interface with update(event).
#   - InAppNotifier (bell) and EmailNotifier (Email Service) = the concrete observers.


class Subject:
    def __init__(self):
        self._observers = []             # the subscribed observers ("_" = private by convention)

    def attach(self, observer):          # subscribes an observer
        self._observers.append(observer)

    def detach(self, observer):          # unsubscribes an observer
        self._observers = [o for o in self._observers if o is not observer]

    def notify_observers(self, event):   # event = {"user_id", "email", "message"}
        for observer in self._observers:  # for each subscribed observer...
            observer.update(event)       # ...call its update() method
