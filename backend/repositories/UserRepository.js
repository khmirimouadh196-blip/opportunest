// UserRepository.js – persistence layer: all the SQL about users. Uses the Database Singleton.

const Database = require('../db/Database');        // the Singleton that runs SQL queries

const PUBLIC_COLUMNS = `id, full_name, email, role, account_status, field, level, interests,
  club_name, proof_document, verified_at, verified_by, created_at`; // every column EXCEPT the password hash

class UserRepository {
  constructor() {
    this.db = Database.getInstance();              // gets THE single database object
  }

  async findByEmail(email) {                       // used by login and register (includes the hash, to check the password)
    const rows = await this.db.query('SELECT * FROM users WHERE email = ?', [email]); // "?" is replaced safely by the email
    return rows[0] || null;                        // the user, or null
  }

  async findById(id) {                             // used for the profile and by the services
    const rows = await this.db.query(`SELECT ${PUBLIC_COLUMNS} FROM users WHERE id = ?`, [id]); // never returns the hash
    return rows[0] || null;
  }

  async create(user) {                             // inserts a student or a club member and returns its id
    const result = await this.db.query('INSERT INTO users SET ?', [{ // "SET ?" turns the object into column = value pairs
      full_name: user.fullName,
      email: user.email,
      password_hash: user.passwordHash,
      role: user.role,
      account_status: user.accountStatus,
      field: user.field ?? null,
      level: user.level ?? null,
      interests: user.interests ?? null,
      club_name: user.clubName ?? null,
      proof_document: user.proofDocument ?? null,
    }]);
    return result.insertId;                        // the id MySQL generated
  }

  async updateProfile(id, data) {                  // saves the profile form (student or club fields)
    await this.db.query(
      'UPDATE users SET full_name = ?, field = ?, level = ?, interests = ?, club_name = ? WHERE id = ?',
      [data.fullName, data.field, data.level, data.interests, data.clubName, id]
    );
  }

  async findAll() {                                // all users, for the admin's "Manage users" page
    return this.db.query(`SELECT ${PUBLIC_COLUMNS} FROM users ORDER BY role, full_name`);
  }

  async findPendingClubs() {                       // club members waiting for verification
    return this.db.query(`SELECT ${PUBLIC_COLUMNS} FROM users WHERE role = 'CLUB_MEMBER' AND account_status = 'PENDING_VERIFICATION' ORDER BY created_at`);
  }

  async verifyClub(clubId, adminId) {              // association "verifies": the admin activates the club account
    await this.db.query(
      "UPDATE users SET account_status = 'ACTIVE', verified_at = NOW(), verified_by = ? WHERE id = ?",
      [adminId, clubId]
    );
  }

  async setAccountStatus(id, status) {             // ACTIVE or BLOCKED (Manage users)
    await this.db.query('UPDATE users SET account_status = ? WHERE id = ?', [status, id]);
  }
}

module.exports = UserRepository;                   // exports the class
