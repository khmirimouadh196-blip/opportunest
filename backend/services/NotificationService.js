// NotificationService.js – business layer: notifications for the bell icon.

class NotificationService {
  constructor(notificationRepository) {            // receives the repository (dependency injection)
    this.notifications = notificationRepository;   // keeps it to read/update notifications
  }

  async list(userId) {                             // the notifications of the logged-in user
    return this.notifications.findByUser(userId);
  }

  async markAllRead(userId) {                      // marks all of them as read (when the bell is opened)
    await this.notifications.markAllRead(userId);
  }
}

module.exports = NotificationService;              // exports the class
