// Persistence layer: bookmarks (saved opportunities).
const Database = require('../db/Database');

class BookmarkRepository {
  constructor() {
    this.db = Database.getInstance();
  }

  async findByStudent(studentId) {
    return this.db.query(
      `SELECT b.id AS bookmark_id, b.saved_at, o.*
       FROM bookmarks b JOIN opportunities o ON o.id = b.opportunity_id
       WHERE b.student_id = ? ORDER BY o.deadline ASC`,
      [studentId]
    );
  }

  async insert(studentId, opportunityId) {
    const result = await this.db.query(
      'INSERT IGNORE INTO bookmarks (student_id, opportunity_id) VALUES (?, ?)', [studentId, opportunityId]
    );
    return result.insertId;
  }

  async delete(studentId, opportunityId) {
    await this.db.query('DELETE FROM bookmarks WHERE student_id = ? AND opportunity_id = ?', [studentId, opportunityId]);
  }
}

module.exports = BookmarkRepository;
