// DESIGN PATTERN 3 (bonus): SINGLETON (creational)
// "Ensure a class only has one instance, and provide a global point of access to it." (Gamma et al., 1995)
// Problem: every repository needs the database. Opening a new connection pool in each one would
// waste resources and make access hard to control.
// Solution (as in the course's DatabaseConnection example): ONE instance stored in a static private
// field, and a static getInstance() method that is the single access point.

const mysql = require('mysql2/promise');           // the MySQL library (promise version, for async/await)
const config = require('../config');               // our database settings

class Database {
  static #instance = null;                         // the single instance; "static" = belongs to the class; "#" = private
  static #creating = false;                        // true only while getInstance() is creating the instance

  constructor() {                                  // JavaScript has no private constructors, so we protect it ourselves
    if (!Database.#creating) {                     // someone wrote "new Database()" directly...
      throw new Error('Database is a Singleton: use Database.getInstance()'); // ...so we refuse
    }
    this.pool = mysql.createPool({ ...config.db, connectionLimit: 10, dateStrings: true }); // a pool of up to 10 reusable connections; dates come back as text 'YYYY-MM-DD'
  }

  static getInstance() {                           // the global access point
    if (!Database.#instance) {                     // first call: the instance does not exist yet
      Database.#creating = true;                   // allow the constructor for this one time
      Database.#instance = new Database();         // create the only instance
      Database.#creating = false;                  // block the constructor again
    }
    return Database.#instance;                     // every call returns the SAME object
  }

  async query(sql, params = []) {                  // runs one SQL query; "?" in the SQL are replaced by params (protects against SQL injection)
    const [rows] = await this.pool.query(sql, params); // mysql2 returns [rows, fields]; we keep only the rows
    return rows;                                   // for SELECT: the list of rows; for INSERT/UPDATE: info like insertId
  }
}

module.exports = Database;                         // exports the class (others call Database.getInstance())
