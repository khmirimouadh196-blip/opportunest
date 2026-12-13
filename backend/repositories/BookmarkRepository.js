// BookmarkRepository.js – persistence layer: bookmarks (saved opportunities).

const Database = require('../db/Database');        // the Singleton that runs SQL queries

class BookmarkRepository {
  constructor() {
    this.db = Database.getInstance();              // gets THE single database object
  }

  async findByStudent(studentId) {                 // all bookmarks of one student, with the opportunity details
    return this.db.query(
      `SELECT b.id AS bookmark_id, b.saved_at, o.*
       FROM bookmarks b JOIN opportunities o ON o.id = b.opportunity_id
       WHERE b.student_id = ? ORDER BY o.deadline ASC`, // JOIN = combine each bookmark with its opportunity; closest deadline first
      [studentId]
    );
  }

  async insert(studentId, opportunityId) {         // saves a bookmark
    const result = await this.db.query(
      'INSERT IGNORE INTO bookmarks (student_id, opportunity_id) VALUES (?, ?)', // IGNORE = no error if it is already bookmarked (UNIQUE pair)
      [studentId, opportunityId]
    );
    return result.insertId;                        // the new id (0 if it already existed)
  }

  async delete(studentId, opportunityId) {         // removes a bookmark of this student only
    await this.db.query('DELETE FROM bookmarks WHERE student_id = ? AND opportunity_id = ?', [studentId, opportunityId]);
  }
}

module.exports = BookmarkRepository;               // exports the class
