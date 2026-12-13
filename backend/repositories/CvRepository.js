// CvRepository.js – persistence layer: the CV of a student (0..1 per student).

const Database = require('../db/Database');        // the Singleton that runs SQL queries

class CvRepository {
  constructor() {
    this.db = Database.getInstance();
  }

  async findByStudent(studentId) {                 // the CV of one student, or null
    const rows = await this.db.query('SELECT * FROM cvs WHERE student_id = ?', [studentId]);
    return rows[0] || null;
  }

  async save(studentId, fileName, path) {          // uploads the first CV, or replaces the old one (replace())
    await this.db.query(
      `INSERT INTO cvs (student_id, file_name, path) VALUES (?, ?, ?)
       ON DUPLICATE KEY UPDATE file_name = VALUES(file_name), path = VALUES(path), uploaded_at = CURRENT_TIMESTAMP`,
      [studentId, fileName, path]                  // student_id is UNIQUE, so a second upload updates the same row
    );
  }
}

module.exports = CvRepository;
