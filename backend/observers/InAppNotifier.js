// Concrete observer 1: saves a notification that the student sees in the bell icon.
const ApplicationObserver = require('./ApplicationObserver');

class InAppNotifier extends ApplicationObserver {
  constructor(notificationRepository) {
    super();
    this.notificationRepository = notificationRepository;
  }

  async update(application) {
    const message = `Your application for "${application.title}" is now ${application.status.replace('_', ' ')}.`;
    await this.notificationRepository.create(application.student_id, message);
  }
}

module.exports = InAppNotifier;
