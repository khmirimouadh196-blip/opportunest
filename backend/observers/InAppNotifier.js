// InAppNotifier.js – concrete observer 1: saves a notification that the user sees in the bell icon.

const NotificationObserver = require('./NotificationObserver'); // the Observer interface

class InAppNotifier extends NotificationObserver { // a concrete observer
  constructor(notificationRepository) {            // receives the repository that saves notifications
    super();                                       // calls the parent constructor (required before using "this")
    this.notificationRepository = notificationRepository; // keeps it for later
  }

  async update(event) {                            // called by a Subject (ApplicationService, OpportunityService)
    await this.notificationRepository.create(event.userId, event.message.slice(0, 255)); // saves it for this user (max 255 characters)
  }
}

module.exports = InAppNotifier;                    // exports the class
