// DESIGN PATTERN 2: OBSERVER (behavioral) – the Subject.
// "Define a one-to-many dependency between objects so that when one object changes state,
// all its dependents are notified and updated automatically." (Gamma et al., 1995)
//
// Problem: many use cases end with "Receive ... notification" (new applicant alert, listing decision,
// status notification), and each one «include»s "Send email notification". If the services called the
// bell and the email code directly, they would be tightly coupled to them, and adding a new channel
// would mean changing every service.
// Solution (same structure as the IndeedPortal / JobSeeker example of the course):
//   - Subject (this class) keeps a list of observers and notifies them (attach / detach / notifyObservers).
//   - ApplicationService and OpportunityService extend Subject: they only say "something happened".
//   - NotificationObserver = the Observer interface with update(event).
//   - InAppNotifier (bell) and EmailNotifier (Email Service) = the concrete observers.

class Subject {
  #observers = [];                                 // the subscribed observers ("#" = private)

  attach(observer) {                               // subscribes an observer
    this.#observers.push(observer);
  }

  detach(observer) {                               // unsubscribes an observer
    this.#observers = this.#observers.filter((o) => o !== observer); // keeps every observer except this one
  }

  async notifyObservers(event) {                   // event = { userId, email, message }
    for (const observer of this.#observers) {      // for each subscribed observer...
      await observer.update(event);                // ...call its update() method
    }
  }
}

module.exports = Subject;                          // exports the class
