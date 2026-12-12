// BookmarkService.js – business layer: bookmarks.

const AppError = require('../utils/AppError');     // errors with an HTTP status

class BookmarkService {
  constructor(bookmarkRepository, opportunityRepository) { // receives 2 repositories (dependency injection)
    this.bookmarks = bookmarkRepository;           // to save/remove bookmarks
    this.opportunities = opportunityRepository;    // to check that the opportunity exists
  }

  async list(studentId) {                          // all bookmarks of the student
    return this.bookmarks.findByStudent(studentId);
  }

  async add(studentId, opportunityId) {            // bookmarks an opportunity
    if (!(await this.opportunities.findById(opportunityId))) throw new AppError(404, 'Opportunity not found'); // it must exist
    await this.bookmarks.insert(studentId, opportunityId); // saves the bookmark
    return { studentId, opportunityId };           // confirms what was saved
  }

  async remove(studentId, opportunityId) {         // removes a bookmark
    await this.bookmarks.delete(studentId, opportunityId);
  }
}

module.exports = BookmarkService;                  // exports the class
