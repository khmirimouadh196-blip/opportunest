// ApplicationRepository.js – persistence layer: applications (association class Student – Opportunity).

const Database = require('../db/Database');        // the Singleton that runs SQL queries

class ApplicationRepository {
  constructor() {
    this.db = Database.getInstance();              // gets THE single database object
  }

  async findByStudent(studentId) {                 // "Track applications": the student's applications with the opportunity
    return this.db.query(
      `SELECT a.id, a.status, a.message, a.applied_at, a.updated_at, a.opportunity_id,
              o.title, o.organization, o.type, o.deadline, o.link, o.status AS listing_status
       FROM applications a JOIN opportunities o ON o.id = a.opportunity_id
       WHERE a.student_id = ? ORDER BY a.applied_at DESC`,
      [studentId]
    );
  }

  async findByOpportunity(opportunityId) {         // "View applicants": who applied, with their profile and whether they have a CV
    return this.db.query(
      `SELECT a.id, a.status, a.message, a.applied_at, a.updated_at,
              u.id AS student_id, u.full_name, u.email, u.field, u.level, u.interests,
              (c.id IS NOT NULL) AS has_cv
       FROM applications a
       JOIN users u ON u.id = a.student_id
       LEFT JOIN cvs c ON c.student_id = a.student_id
       WHERE a.opportunity_id = ? ORDER BY a.applied_at`,
      [opportunityId]
    );
  }

  async findById(id) {                             // one application + what the services need (titles, emails, owner)
    const rows = await this.db.query(
      `SELECT a.*, o.title, o.created_by AS owner_id,
              s.email AS student_email, s.full_name AS student_name,
              owner.email AS owner_email
       FROM applications a
       JOIN opportunities o ON o.id = a.opportunity_id
       JOIN users s ON s.id = a.student_id
       LEFT JOIN users owner ON owner.id = o.created_by
       WHERE a.id = ?`,
      [id]
    );
    return rows[0] || null;
  }

  async findOne(studentId, opportunityId) {        // has this student already applied to this opportunity?
    const rows = await this.db.query('SELECT * FROM applications WHERE student_id = ? AND opportunity_id = ?', [studentId, opportunityId]);
    return rows[0] || null;
  }

  async insert(studentId, opportunityId, message) { // "Apply to opportunity": status APPLIED by default
    const result = await this.db.query(
      'INSERT INTO applications (student_id, opportunity_id, message) VALUES (?, ?, ?)',
      [studentId, opportunityId, message]
    );
    return result.insertId;
  }

  async updateStatus(id, status) {                 // INTERVIEW, ACCEPTED, REJECTED (club member) or WITHDRAWN (student)
    await this.db.query('UPDATE applications SET status = ? WHERE id = ?', [status, id]);
  }
}

module.exports = ApplicationRepository;            // exports the class
