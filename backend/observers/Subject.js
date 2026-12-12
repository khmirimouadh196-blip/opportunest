// DESIGN PATTERN 2: OBSERVER (behavioral) – the SUBJECT side
// "Define a one-to-many dependency between objects so that when one object changes state,
// all its dependents are notified and updated automatically." (Gamma et al., 1995)
//
// Problem: several actions must warn someone (new applicant → club member, status change → student,
// admin decision → club member). If each service called the in-app and email code directly, it would be
// tightly coupled to them, and adding a new channel (SMS...) would mean changing every service.
// Solution (same structure as the IndeedPortal / JobSeeker example of the course):
//   - Subject (this class) keeps a list of observers: attach / detach / notifyObservers.
//   - ApplicationService and AdminService extend Subject (they are the concrete subjects).
//   - NotificationObserver is the observer interface; InAppNotifier and EmailNotifier are concrete observers.

class Subject {
  constructor() {
    this.observers = [];                           // the list of subscribed observers (empty at the start)
  }

  attach(observer) {                               // subscribes an observer
    this.observers.push(observer);
  }

  detach(observer) {                               // unsubscribes an observer
    this.observers = this.observers.filter((o) => o !== observer); // keeps every observer except this one
  }

  async notifyObservers(event) {                   // event = { userId, email, message }: who to warn and what to say
    for (const observer of this.observers) {       // for each subscribed observer...
      await observer.update(event);                // ...call its update() method
    }
  }
}

module.exports = Subject;                          // exports the class
