// DESIGN PATTERN 2: OBSERVER (behavioral)
// "Define a one-to-many dependency between objects so that when one object changes state,
// all its dependents are notified and updated automatically." (Gamma et al., 1995)
//
// Problem: when an application status changes, several things must react (an in-app
// notification, an email...). If ApplicationService called each of them directly, it would be
// tightly coupled to them, and adding a new reaction would mean changing the service.
// Solution (same structure as the IndeedPortal / JobSeeker example of the course):
//   - ApplicationObserver = the Observer interface with update().
//   - InAppNotifier and EmailNotifier = concrete observers.
//   - ApplicationService = the Subject: it keeps a list of observers (attach / detach)
//     and calls notifyObservers() after each status change.

// Observer interface
class ApplicationObserver {
  update(application) {
    throw new Error('update() must be implemented by the concrete observer');
  }
}

module.exports = ApplicationObserver;
