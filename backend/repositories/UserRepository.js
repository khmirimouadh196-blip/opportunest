// UserRepository.js – persistence layer: all the SQL about users (Student, ClubMember, Admin). Uses the Database Singleton.

const Database = require('../db/Database');        // the Singleton that runs SQL queries

const PUBLIC_COLUMNS = `id, full_name, email, role, account_status, field, level, interests,
  club_name, proof_document, verified_at, verified_by, created_at`; // every column EXCEPT the password hash

class UserRepository {
  constructor() {
    this.db = Database.getInstance();              // gets THE single database object
  }

  async findByEmail(email) {                       // used by login and register (includes the hash, never sent to the browser)
    const rows = await this.db.query('SELECT * FROM users WHERE email = ?', [email]); // "?" is replaced safely by the email
    return rows[0] || null;                        // the first row found, or null if no user has this email
  }

  async findById(id) {                             // used to show the profile
    const rows = await this.db.query(`SELECT ${PUBLIC_COLUMNS} FROM users WHERE id = ?`, [id]); // never returns the hash
    return rows[0] || null;                        // the user, or null
  }

  async create(user) {                             // inserts a new user and returns its id
    const result = await this.db.query(
      `INSERT INTO users (full_name, email, password_hash, role, account_status, field, level, interests, club_name, proof_document)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,      // 10 placeholders...
      [user.fullName, user.email, user.passwordHash, user.role, user.accountStatus, // ...10 values in the same order
        user.field, user.level, user.interests, user.clubName, user.proofDocument]
    );
    return result.insertId;                        // MySQL gives back the id it generated (AUTO_INCREMENT)
  }

  async updateProfile(id, data) {                  // saves the profile form (Manage profile)
    await this.db.query(
      'UPDATE users SET full_name = ?, field = ?, level = ?, interests = ?, club_name = ? WHERE id = ?',
      [data.fullName, data.field, data.level, data.interests, data.clubName, id]
    );
  }

  async findPendingClubAccounts() {                // club account requests waiting for an admin
    return this.db.query(
      `SELECT ${PUBLIC_COLUMNS} FROM users WHERE role = 'CLUB_MEMBER' AND account_status = 'PENDING_VERIFICATION' ORDER BY created_at`
    );
  }

  async verifyClubAccount(id, adminId) {           // Verify club account: ACTIVE + the "verifies" association
    await this.db.query(
      "UPDATE users SET account_status = 'ACTIVE', verified_at = CURRENT_TIMESTAMP, verified_by = ? WHERE id = ?",
      [adminId, id]
    );
  }
}

module.exports = UserRepository;                   // exports the class
