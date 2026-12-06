// Persistence layer: all SQL about users. Uses the Database Singleton.
const Database = require('../db/Database');

const PUBLIC_COLUMNS = 'id, full_name, email, role, field, level, interests, created_at';

class UserRepository {
  constructor() {
    this.db = Database.getInstance();
  }

  async findByEmail(email) {
    const rows = await this.db.query('SELECT * FROM users WHERE email = ?', [email]);
    return rows[0] || null;
  }

  async findById(id) {
    const rows = await this.db.query(`SELECT ${PUBLIC_COLUMNS} FROM users WHERE id = ?`, [id]);
    return rows[0] || null;
  }

  async create(user) {
    const result = await this.db.query(
      'INSERT INTO users (full_name, email, password_hash, role, field, level, interests) VALUES (?, ?, ?, ?, ?, ?, ?)',
      [user.fullName, user.email, user.passwordHash, user.role, user.field, user.level, user.interests]
    );
    return result.insertId;
  }

  async updateProfile(id, data) {
    await this.db.query(
      'UPDATE users SET full_name = ?, field = ?, level = ?, interests = ? WHERE id = ?',
      [data.fullName, data.field, data.level, data.interests, id]
    );
  }

  async findAll() {
    return this.db.query(`SELECT ${PUBLIC_COLUMNS} FROM users ORDER BY id`);
  }
}

module.exports = UserRepository;
