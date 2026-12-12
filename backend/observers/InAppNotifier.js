// InAppNotifier.js – concrete observer 1: saves a notification that the user sees in the bell icon.

const NotificationObserver = require('./NotificationObserver'); // the Observer interface

class InAppNotifier extends NotificationObserver {
  constructor(notificationRepository) {            // receives the repository that saves notifications
    super();                                       // calls the parent constructor (required before using "this")
    this.notificationRepository = notificationRepository; // keeps it for later
  }

  async update(event) {                            // called by a Subject (ApplicationService, AdminService)
    await this.notificationRepository.create(event.userId, event.message); // saves the message for this user
  }
}

module.exports = InAppNotifier;                    // exports the class
