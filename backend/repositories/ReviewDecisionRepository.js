// ReviewDecisionRepository.js – persistence layer: the decisions of the admins (validate / reject + comment).

const Database = require('../db/Database');

class ReviewDecisionRepository {
  constructor() {
    this.db = Database.getInstance();
  }

  async create(opportunityId, adminId, decision, comment) { // saves one decision in the history of a listing
    await this.db.query(
      'INSERT INTO review_decisions (opportunity_id, admin_id, decision, comment) VALUES (?, ?, ?, ?)',
      [opportunityId, adminId, decision, comment || null]
    );
  }
}

module.exports = ReviewDecisionRepository;
