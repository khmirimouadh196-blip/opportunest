// ApplicationRepository.js – persistence layer: applications (association class Student – Opportunity) and their notes.

const Database = require('../db/Database');        // the Singleton that runs SQL queries

class ApplicationRepository {
  constructor() {
    this.db = Database.getInstance();              // gets THE single database object
  }

  async findByStudent(studentId) {                 // Track applications: all applications of one student
    return this.db.query(
      `SELECT a.id, a.status, a.message, a.applied_at, a.updated_at, a.opportunity_id,
              o.title, o.organization, o.type, o.deadline, o.link, o.status AS listing_status
       FROM applications a JOIN opportunities o ON o.id = a.opportunity_id
       WHERE a.student_id = ? ORDER BY a.updated_at DESC, a.id DESC`,
      [studentId]
    );
  }

  async findByOpportunity(opportunityId) {         // View applicants: the applicants of one listing (+ their profile and CV)
    return this.db.query(
      `SELECT a.id, a.status, a.message, a.applied_at, a.updated_at,
              u.id AS student_id, u.full_name, u.email, u.field, u.level, u.interests,
              c.file_name AS cv_file_name
       FROM applications a
       JOIN users u ON u.id = a.student_id
       LEFT JOIN cvs c ON c.student_id = a.student_id
       WHERE a.opportunity_id = ? ORDER BY a.applied_at ASC, a.id ASC`,
      [opportunityId]
    );
  }

  async findById(id) {                             // one application + what the rules and observers need
    const rows = await this.db.query(
      `SELECT a.*, o.title, o.created_by AS owner_id, u.email, u.full_name
       FROM applications a
       JOIN opportunities o ON o.id = a.opportunity_id
       JOIN users u ON u.id = a.student_id
       WHERE a.id = ?`,
      [id]
    );
    return rows[0] || null;                        // the application, or null
  }

  async findOne(studentId, opportunityId) {        // has this student already applied?
    const rows = await this.db.query(
      'SELECT * FROM applications WHERE student_id = ? AND opportunity_id = ?', [studentId, opportunityId]);
    return rows[0] || null;
  }

  async insert(studentId, opportunityId, message) { // Apply to opportunity (status APPLIED by default)
    const result = await this.db.query(
      'INSERT INTO applications (student_id, opportunity_id, message) VALUES (?, ?, ?)',
      [studentId, opportunityId, message]
    );
    return result.insertId;                        // the new id
  }

  async updateStatus(id, status) {                 // Update application status (club member)
    await this.db.query('UPDATE applications SET status = ? WHERE id = ?', [status, id]);
  }

  // ---------- Notes (composition: Application 1 ◆— 0..* Note) ----------
  async addNote(applicationId, text) {
    const result = await this.db.query('INSERT INTO notes (application_id, text) VALUES (?, ?)', [applicationId, text]);
    return result.insertId;
  }

  async findNotes(applicationIds) {                // the notes of several applications at once
    if (!applicationIds.length) return [];         // "IN ()" is not valid SQL, so stop here
    return this.db.query(
      'SELECT * FROM notes WHERE application_id IN (?) ORDER BY created_at ASC, id ASC', [applicationIds]);
  }
}

module.exports = ApplicationRepository;            // exports the class
