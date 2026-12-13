// ListingReportRepository.js – persistence layer: reports about outdated or suspicious listings.

const Database = require('../db/Database');

class ListingReportRepository {
  constructor() {
    this.db = Database.getInstance();
  }

  async findOpen() {                               // the reports an admin still has to handle
    return this.db.query(
      `SELECT r.*, o.title, o.organization, o.status AS listing_status, u.full_name AS reporter_name
       FROM listing_reports r
       JOIN opportunities o ON o.id = r.opportunity_id
       LEFT JOIN users u ON u.id = r.student_id
       WHERE r.status = 'OPEN' ORDER BY r.created_at ASC, r.id ASC`
    );
  }

  async findById(id) {
    const rows = await this.db.query('SELECT * FROM listing_reports WHERE id = ?', [id]);
    return rows[0] || null;
  }

  async create(opportunityId, studentId, reason) { // used by "Report listing" (planned in the use case diagram)
    const result = await this.db.query(
      'INSERT INTO listing_reports (opportunity_id, student_id, reason) VALUES (?, ?, ?)', [opportunityId, studentId, reason]);
    return result.insertId;
  }

  async markHandled(id, status, adminId) {         // DISMISSED or LISTING_REJECTED
    await this.db.query(
      'UPDATE listing_reports SET status = ?, handled_by = ?, handled_at = CURRENT_TIMESTAMP WHERE id = ?',
      [status, adminId, id]
    );
  }
}

module.exports = ListingReportRepository;
