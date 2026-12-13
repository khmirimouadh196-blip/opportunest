// AdminService.js – business layer: Verify club account and Handle reported listings (Admin).
// Validate / Reject listing are in OpportunityService (they are about listings).

const AppError = require('../utils/AppError');

class AdminService {
  constructor(userRepository, listingReportRepository, opportunityService) {
    this.users = userRepository;
    this.reports = listingReportRepository;
    this.opportunities = opportunityService;       // "Handle reported listings" extends "Review listing"
  }

  async listClubRequests() {                       // club accounts waiting for verification
    return this.users.findPendingClubAccounts();
  }

  async verifyClubAccount(clubId, admin) {         // verifyClubAccount(c): PENDING_VERIFICATION → ACTIVE
    const club = await this.users.findById(clubId);
    if (!club || club.role !== 'CLUB_MEMBER') throw new AppError(404, 'Club account not found');
    if (club.account_status !== 'PENDING_VERIFICATION') throw new AppError(400, 'This account is not waiting for verification');
    await this.users.verifyClubAccount(clubId, admin.id);
    return this.users.findById(clubId);
  }

  async listReports() {                            // reported listings that are still OPEN
    return this.reports.findOpen();
  }

  async handleReport(reportId, admin, action, comment) { // handleReport(r): keep the listing, or reject it
    const report = await this.reports.findById(reportId);
    if (!report || report.status !== 'OPEN') throw new AppError(404, 'Open report not found');
    if (action === 'DISMISS') {                    // the listing is fine
      await this.reports.markHandled(reportId, 'DISMISSED', admin.id);
    } else if (action === 'REJECT_LISTING') {      // the listing is outdated or suspicious: Reject listing (with a comment)
      await this.opportunities.reject(report.opportunity_id, admin, comment);
      await this.reports.markHandled(reportId, 'LISTING_REJECTED', admin.id);
    } else {
      throw new AppError(400, 'Action must be DISMISS or REJECT_LISTING');
    }
    return this.listReports();
  }
}

module.exports = AdminService;
