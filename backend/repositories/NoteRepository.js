// NoteRepository.js – persistence layer: private notes of a student on an application (class Note).

const Database = require('../db/Database');        // the Singleton that runs SQL queries

class NoteRepository {
  constructor() {
    this.db = Database.getInstance();              // gets THE single database object
  }

  async findByApplication(applicationId) {         // all notes of one application, oldest first
    return this.db.query('SELECT * FROM application_notes WHERE application_id = ? ORDER BY created_at, id', [applicationId]);
  }

  async create(applicationId, text) {              // adds a note (composition: it is deleted with its application)
    await this.db.query('INSERT INTO application_notes (application_id, text) VALUES (?, ?)', [applicationId, text]);
  }
}

module.exports = NoteRepository;                   // exports the class
