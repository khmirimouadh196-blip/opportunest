// ReportRepository.js – persistence layer: listing reports sent by students (class ListingReport).

const Database = require('../db/Database');        // the Singleton that runs SQL queries

class ReportRepository {
  constructor() {
    this.db = Database.getInstance();              // gets THE single database object
  }

  async create(opportunityId, studentId, reason) { // "Report listing"
    const result = await this.db.query(
      'INSERT INTO listing_reports (opportunity_id, student_id, reason) VALUES (?, ?, ?)',
      [opportunityId, studentId, reason]
    );
    return result.insertId;
  }

  async findOpen() {                               // reports the admin still has to handle, with the listing and the reporter
    return this.db.query(
      `SELECT r.*, o.title, o.status AS listing_status, u.full_name AS student_name
       FROM listing_reports r
       JOIN opportunities o ON o.id = r.opportunity_id
       LEFT JOIN users u ON u.id = r.student_id
       WHERE r.status = 'OPEN' ORDER BY r.created_at`
    );
  }

  async findById(id) {                             // one report
    const rows = await this.db.query('SELECT * FROM listing_reports WHERE id = ?', [id]);
    return rows[0] || null;
  }

  async markHandled(id) {                          // "Handle reported listings": the report is closed
    await this.db.query("UPDATE listing_reports SET status = 'HANDLED' WHERE id = ?", [id]);
  }
}

module.exports = ReportRepository;                 // exports the class
