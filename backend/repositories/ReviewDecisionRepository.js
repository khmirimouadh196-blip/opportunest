// ReviewDecisionRepository.js – persistence layer: admin decisions on listings (class ReviewDecision).

const Database = require('../db/Database');        // the Singleton that runs SQL queries

class ReviewDecisionRepository {
  constructor() {
    this.db = Database.getInstance();              // gets THE single database object
  }

  async create(opportunityId, adminId, decision, comment) { // saves one decision (VALIDATED or REJECTED) with its comment
    const result = await this.db.query(
      'INSERT INTO review_decisions (opportunity_id, admin_id, decision, comment) VALUES (?, ?, ?, ?)',
      [opportunityId, adminId, decision, comment]
    );
    return result.insertId;
  }
}

module.exports = ReviewDecisionRepository;         // exports the class
