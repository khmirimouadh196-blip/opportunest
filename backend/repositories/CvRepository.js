// CvRepository.js – persistence layer: the CV of each student (class CV, at most one per student).

const Database = require('../db/Database');        // the Singleton that runs SQL queries

class CvRepository {
  constructor() {
    this.db = Database.getInstance();              // gets THE single database object
  }

  async findByStudent(studentId) {                 // the student's CV, or null
    const rows = await this.db.query('SELECT * FROM cvs WHERE student_id = ?', [studentId]);
    return rows[0] || null;
  }

  async save(studentId, fileName, filePath) {      // inserts the CV, or replaces it if the student already has one
    await this.db.query(
      `INSERT INTO cvs (student_id, file_name, path) VALUES (?, ?, ?)
       ON DUPLICATE KEY UPDATE file_name = VALUES(file_name), path = VALUES(path), uploaded_at = NOW()`, // student_id is UNIQUE → update instead of a second row
      [studentId, fileName, filePath]
    );
  }
}

module.exports = CvRepository;                     // exports the class
