// NotificationRepository.js – persistence layer: notifications shown in the bell.

const Database = require('../db/Database');        // the Singleton that runs SQL queries

class NotificationRepository {
  constructor() {
    this.db = Database.getInstance();              // gets THE single database object
  }

  async findByUser(userId) {                       // the 20 most recent notifications of one user
    return this.db.query('SELECT * FROM notifications WHERE user_id = ? ORDER BY sent_at DESC, id DESC LIMIT 20', [userId]);
  }

  async create(userId, message) {                  // saves a new notification (is_read = FALSE by default)
    await this.db.query('INSERT INTO notifications (user_id, message) VALUES (?, ?)', [userId, message]);
  }

  async markAllRead(userId) {                      // called when the user opens the bell
    await this.db.query('UPDATE notifications SET is_read = TRUE WHERE user_id = ?', [userId]);
  }
}

module.exports = NotificationRepository;           // exports the class
