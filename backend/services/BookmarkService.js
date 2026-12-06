// Business layer: bookmarks.
const AppError = require('../utils/AppError');

class BookmarkService {
  constructor(bookmarkRepository, opportunityRepository) {
    this.bookmarks = bookmarkRepository;
    this.opportunities = opportunityRepository;
  }

  async list(studentId) {
    return this.bookmarks.findByStudent(studentId);
  }

  async add(studentId, opportunityId) {
    if (!(await this.opportunities.findById(opportunityId))) throw new AppError(404, 'Opportunity not found');
    await this.bookmarks.insert(studentId, opportunityId);
    return { studentId, opportunityId };
  }

  async remove(studentId, opportunityId) {
    await this.bookmarks.delete(studentId, opportunityId);
  }
}

module.exports = BookmarkService;
