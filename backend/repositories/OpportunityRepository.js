// Persistence layer: all SQL about opportunities.
const Database = require('../db/Database');

class OpportunityRepository {
  constructor() {
    this.db = Database.getInstance();
  }

  // Search with optional filters. Only shows listings with the given status whose deadline is not passed.
  async findAll(filters, status) {
    let sql = 'SELECT * FROM opportunities WHERE status = ? AND deadline >= CURDATE()';
    const params = [status];
    if (filters.type) { sql += ' AND type = ?'; params.push(filters.type); }
    if (filters.field) { sql += ' AND field LIKE ?'; params.push(`%${filters.field}%`); }
    if (filters.location) { sql += ' AND location LIKE ?'; params.push(`%${filters.location}%`); }
    if (filters.deadline) { sql += ' AND deadline <= ?'; params.push(filters.deadline); }
    if (filters.q) {
      sql += ' AND (title LIKE ? OR organization LIKE ? OR description LIKE ?)';
      params.push(`%${filters.q}%`, `%${filters.q}%`, `%${filters.q}%`);
    }
    sql += ' ORDER BY deadline ASC';
    return this.db.query(sql, params);
  }

  async findById(id) {
    const rows = await this.db.query('SELECT * FROM opportunities WHERE id = ?', [id]);
    return rows[0] || null;
  }

  async findByCreator(userId) {
    return this.db.query('SELECT * FROM opportunities WHERE created_by = ? ORDER BY created_at DESC', [userId]);
  }

  async findByStatus(status) {
    return this.db.query('SELECT * FROM opportunities WHERE status = ? ORDER BY created_at DESC', [status]);
  }

  // row = opportunity.toRow() (built by a factory)
  async insert(row, status, userId) {
    const result = await this.db.query('INSERT INTO opportunities SET ?', [{ ...row, status, created_by: userId }]);
    return result.insertId;
  }

  async update(id, row) {
    await this.db.query('UPDATE opportunities SET ? WHERE id = ?', [row, id]);
  }

  async updateStatus(id, status) {
    await this.db.query('UPDATE opportunities SET status = ? WHERE id = ?', [status, id]);
  }

  async delete(id) {
    await this.db.query('DELETE FROM opportunities WHERE id = ?', [id]);
  }
}

module.exports = OpportunityRepository;
