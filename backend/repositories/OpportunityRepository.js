// OpportunityRepository.js – persistence layer: all the SQL about opportunities.

const Database = require('../db/Database');        // the Singleton that runs SQL queries

// o.* + the derived attributes of the class diagram (/isExpired, /daysLeft, /applicantCount)
const COLUMNS = `o.*,
  (o.deadline < CURDATE()) AS is_expired,
  DATEDIFF(o.deadline, CURDATE()) AS days_left,
  (SELECT COUNT(*) FROM applications a WHERE a.opportunity_id = o.id AND a.status <> 'WITHDRAWN') AS applicant_count`;

class OpportunityRepository {
  constructor() {
    this.db = Database.getInstance();              // gets THE single database object
  }

  async findVisible(filters) {                     // Browse / Filter: only listings visible to students
    let sql = `SELECT ${COLUMNS} FROM opportunities o WHERE o.status = 'VALIDATED' AND o.deadline >= CURDATE()`; // isVisibleToStudents()
    const params = [];
    if (filters.type) { sql += ' AND o.type = ?'; params.push(filters.type); }                         // filter by type
    if (filters.field) { sql += ' AND o.field LIKE ?'; params.push(`%${filters.field}%`); }           // field contains the text (% = anything)
    if (filters.location) { sql += ' AND o.location LIKE ?'; params.push(`%${filters.location}%`); }  // location contains the text
    if (filters.deadline) { sql += ' AND o.deadline <= ?'; params.push(filters.deadline); }           // deadline before the chosen date
    if (filters.q) {                                                                                   // keyword search...
      sql += ' AND (o.title LIKE ? OR o.organization LIKE ? OR o.description LIKE ?)';                // ...in 3 columns
      params.push(`%${filters.q}%`, `%${filters.q}%`, `%${filters.q}%`);
    }
    sql += ' ORDER BY o.deadline ASC';             // closest deadline first
    return this.db.query(sql, params);
  }

  async findById(id) {                             // one opportunity + its owner's name and email (for notifications)
    const rows = await this.db.query(
      `SELECT ${COLUMNS}, u.full_name AS owner_name, u.email AS owner_email
       FROM opportunities o LEFT JOIN users u ON u.id = o.created_by WHERE o.id = ?`, [id]);
    return rows[0] || null;                        // the opportunity, or null
  }

  async findByOwner(userId) {                      // View my listings (+ the comment of the last review, to explain a rejection)
    return this.db.query(
      `SELECT ${COLUMNS},
         (SELECT r.comment FROM review_decisions r WHERE r.opportunity_id = o.id
          ORDER BY r.decided_at DESC, r.id DESC LIMIT 1) AS last_review_comment
       FROM opportunities o WHERE o.created_by = ? ORDER BY o.created_at DESC, o.id DESC`, [userId]);
  }

  async findByStatus(status) {                     // e.g. all PENDING listings for the admin
    return this.db.query(
      `SELECT ${COLUMNS}, u.full_name AS owner_name, u.club_name AS owner_club
       FROM opportunities o LEFT JOIN users u ON u.id = o.created_by
       WHERE o.status = ? ORDER BY o.created_at ASC, o.id ASC`, [status]);
  }

  async insert(row, status, userId) {              // row = opportunity.toRow(), built by a factory
    const result = await this.db.query('INSERT INTO opportunities SET ?', [{ ...row, status, created_by: userId }]); // "SET ?" turns the object into column = value pairs
    return result.insertId;                        // the new id
  }

  async update(id, row, status) {                  // saves an edited listing (and its new status)
    await this.db.query('UPDATE opportunities SET ? WHERE id = ?', [{ ...row, status }, id]);
  }

  async updateStatus(id, status) {                 // validate, reject or close
    await this.db.query('UPDATE opportunities SET status = ? WHERE id = ?', [status, id]);
  }

  async delete(id) {                               // deletes a listing (its bookmarks, applications, reports go too: ON DELETE CASCADE)
    await this.db.query('DELETE FROM opportunities WHERE id = ?', [id]);
  }
}

module.exports = OpportunityRepository;            // exports the class
