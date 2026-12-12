// OpportunityRepository.js – persistence layer: all the SQL about opportunities.

const Database = require('../db/Database');        // the Singleton that runs SQL queries

class OpportunityRepository {
  constructor() {
    this.db = Database.getInstance();              // gets THE single database object
  }

  async findVisible(filters) {                     // what students see: VALIDATED and not expired, with optional filters
    let sql = "SELECT * FROM opportunities WHERE status = 'VALIDATED' AND deadline >= CURDATE()";
    const params = [];                             // values for the "?" added below
    if (filters.type) { sql += ' AND type = ?'; params.push(filters.type); }                         // filter by type
    if (filters.field) { sql += ' AND field LIKE ?'; params.push(`%${filters.field}%`); }           // field contains the text (% = anything)
    if (filters.location) { sql += ' AND location LIKE ?'; params.push(`%${filters.location}%`); }  // location contains the text
    if (filters.deadline) { sql += ' AND deadline <= ?'; params.push(filters.deadline); }           // deadline before the chosen date
    if (filters.q) {                                                                                 // keyword search in 3 columns
      sql += ' AND (title LIKE ? OR organization LIKE ? OR description LIKE ?)';
      params.push(`%${filters.q}%`, `%${filters.q}%`, `%${filters.q}%`);
    }
    sql += ' ORDER BY deadline ASC';               // closest deadline first
    return this.db.query(sql, params);
  }

  async findById(id) {                             // one opportunity by its id
    const rows = await this.db.query('SELECT * FROM opportunities WHERE id = ?', [id]);
    return rows[0] || null;
  }

  async findByCreator(userId) {                    // "View my listings": with the derived attribute /applicantCount and the last admin comment
    return this.db.query(
      `SELECT o.*,
              (SELECT COUNT(*) FROM applications a WHERE a.opportunity_id = o.id AND a.status <> 'WITHDRAWN') AS applicant_count,
              (SELECT r.comment FROM review_decisions r WHERE r.opportunity_id = o.id ORDER BY r.decided_at DESC, r.id DESC LIMIT 1) AS review_comment
       FROM opportunities o WHERE o.created_by = ? ORDER BY o.created_at DESC`,
      [userId]
    );
  }

  async findByStatus(status) {                     // e.g. all PENDING listings for the admin, with the publisher's club
    return this.db.query(
      `SELECT o.*, u.full_name AS owner_name, u.club_name
       FROM opportunities o LEFT JOIN users u ON u.id = o.created_by
       WHERE o.status = ? ORDER BY o.created_at`,
      [status]
    );
  }

  async insert(row, status, userId) {              // row = opportunity.toRow(), built by a factory
    const result = await this.db.query('INSERT INTO opportunities SET ?', [{ ...row, status, created_by: userId }]);
    return result.insertId;
  }

  async update(id, row, status) {                  // saves an edited listing and its new status
    await this.db.query('UPDATE opportunities SET ? WHERE id = ?', [{ ...row, status }, id]);
  }

  async updateStatus(id, status) {                 // validate, reject or close
    await this.db.query('UPDATE opportunities SET status = ? WHERE id = ?', [status, id]);
  }

  async delete(id) {                               // deletes a listing (its bookmarks, applications and reports go too: ON DELETE CASCADE)
    await this.db.query('DELETE FROM opportunities WHERE id = ?', [id]);
  }
}

module.exports = OpportunityRepository;            // exports the class
