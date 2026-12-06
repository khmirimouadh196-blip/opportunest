// Persistence layer: applications tracked by students.
const Database = require('../db/Database');

class ApplicationRepository {
  constructor() {
    this.db = Database.getInstance();
  }

  async findByStudent(studentId) {
    return this.db.query(
      `SELECT a.id, a.status, a.notes, a.updated_at, a.opportunity_id,
              o.title, o.organization, o.type, o.deadline, o.link
       FROM applications a JOIN opportunities o ON o.id = a.opportunity_id
       WHERE a.student_id = ? ORDER BY o.deadline ASC`,
      [studentId]
    );
  }

  // Returns the application with the data the observers need (title, student email).
  async findById(id) {
    const rows = await this.db.query(
      `SELECT a.*, o.title, u.email
       FROM applications a
       JOIN opportunities o ON o.id = a.opportunity_id
       JOIN users u ON u.id = a.student_id
       WHERE a.id = ?`,
      [id]
    );
    return rows[0] || null;
  }

  async insert(studentId, opportunityId) {
    const result = await this.db.query(
      'INSERT IGNORE INTO applications (student_id, opportunity_id) VALUES (?, ?)', [studentId, opportunityId]
    );
    return result.insertId;
  }

  async updateStatus(id, status, notes) {
    await this.db.query('UPDATE applications SET status = ?, notes = ? WHERE id = ?', [status, notes, id]);
  }

  async delete(id) {
    await this.db.query('DELETE FROM applications WHERE id = ?', [id]);
  }
}

module.exports = ApplicationRepository;
