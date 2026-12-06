// Business layer: notifications for the bell icon.
class NotificationService {
  constructor(notificationRepository) {
    this.notifications = notificationRepository;
  }

  async list(userId) {
    return this.notifications.findByUser(userId);
  }

  async markAllRead(userId) {
    await this.notifications.markAllRead(userId);
  }
}

module.exports = NotificationService;
