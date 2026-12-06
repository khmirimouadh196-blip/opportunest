// DESIGN PATTERN 3 (bonus): SINGLETON
// Problem: every repository needs the database, but opening a new connection pool in each one
// would waste resources and make access hard to control.
// Solution (as in the course): the class has ONE instance, stored in a static private field,
// and a static getInstance() method is the single global access point to it.
const mysql = require('mysql2/promise');
const config = require('../config');

class Database {
  static #instance = null;      // the single instance
  static #creating = false;     // true only while getInstance() is creating it

  constructor() {
    // JavaScript has no private constructors, so we block "new Database()" from outside.
    if (!Database.#creating) {
      throw new Error('Database is a Singleton: use Database.getInstance()');
    }
    this.pool = mysql.createPool({ ...config.db, connectionLimit: 10, dateStrings: true });
  }

  static getInstance() {
    if (!Database.#instance) {
      Database.#creating = true;
      Database.#instance = new Database();
      Database.#creating = false;
    }
    return Database.#instance;
  }

  // Runs a SQL query with "?" placeholders (protects against SQL injection) and returns the rows.
  async query(sql, params = []) {
    const [rows] = await this.pool.query(sql, params);
    return rows;
  }
}

module.exports = Database;
