// ReportService.js – business layer: "Report listing" (a student warns the admin about an outdated or suspicious listing).

const AppError = require('../utils/AppError');     // errors with an HTTP status

class ReportService {
  constructor(reportRepository, opportunityRepository) {
    this.reports = reportRepository;
    this.opportunities = opportunityRepository;
  }

  async report(studentId, opportunityId, reason) {
    const text = (reason || '').trim();
    if (text.length < 5) throw new AppError(400, 'Explain the problem in a few words');
    if (!(await this.opportunities.findById(opportunityId))) throw new AppError(404, 'Opportunity not found');
    await this.reports.create(opportunityId, studentId, text);
    return { message: 'Thank you. An admin will check this listing.' };
  }
}

module.exports = ReportService;                    // exports the class
