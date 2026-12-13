// BookmarkService.js – business layer: bookmarks.

const AppError = require('../utils/AppError');     // errors with an HTTP status
const { Opportunity } = require('../models/Opportunity'); // isVisibleToStudents()

class BookmarkService {
  constructor(bookmarkRepository, opportunityRepository) { // receives 2 repositories (dependency injection)
    this.bookmarks = bookmarkRepository;           // to save/remove bookmarks
    this.opportunities = opportunityRepository;    // to check that the opportunity exists
  }

  async list(studentId) {                          // View saved opportunities
    return this.bookmarks.findByStudent(studentId);
  }

  async add(studentId, opportunityId) {            // Bookmark opportunity
    const listing = await this.opportunities.findById(opportunityId);
    if (!listing || !Opportunity.isVisibleToStudents(listing)) throw new AppError(404, 'Opportunity not found'); // it must exist and be visible
    await this.bookmarks.insert(studentId, opportunityId); // saves the bookmark
    return { studentId, opportunityId };           // confirms what was saved
  }

  async remove(studentId, opportunityId) {         // Remove bookmark (extends View saved opportunities)
    await this.bookmarks.delete(studentId, opportunityId);
  }
}

module.exports = BookmarkService;                  // exports the class
