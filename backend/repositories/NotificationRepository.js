// Persistence layer: notifications shown in the bell.
const Database = require('../db/Database');

class NotificationRepository {
  constructor() {
    this.db = Database.getInstance();
  }

  async findByUser(userId) {
    return this.db.query('SELECT * FROM notifications WHERE user_id = ? ORDER BY sent_at DESC, id DESC LIMIT 20', [userId]);
  }

  async create(userId, message) {
    await this.db.query('INSERT INTO notifications (user_id, message) VALUES (?, ?)', [userId, message]);
  }

  async markAllRead(userId) {
    await this.db.query('UPDATE notifications SET is_read = TRUE WHERE user_id = ?', [userId]);
  }
}

module.exports = NotificationRepository;
