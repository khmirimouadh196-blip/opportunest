// AdminService.js – business layer: everything the admin does. It is a CONCRETE SUBJECT of the Observer
// pattern: decisions on listings and club verifications warn the club member.

const Subject = require('../observers/Subject');   // the Subject base class
const AppError = require('../utils/AppError');     // errors with an HTTP status

class AdminService extends Subject {
  constructor(opportunityRepository, reviewDecisionRepository, reportRepository, userRepository) {
    super();                                       // creates the empty observer list
    this.opportunities = opportunityRepository;
    this.decisions = reviewDecisionRepository;
    this.reports = reportRepository;
    this.users = userRepository;
  }

  // ---------- Review listing (Validate listing / Reject listing) ----------
  async listPendingListings() {                    // listings waiting for a decision
    return this.opportunities.findByStatus('PENDING');
  }

  async reviewListing(opportunityId, admin, decision, comment) {
    if (!['VALIDATED', 'REJECTED'].includes(decision)) throw new AppError(400, 'Decision must be VALIDATED or REJECTED');
    const text = (comment || '').trim();
    if (decision === 'REJECTED' && !text) throw new AppError(400, 'Give a comment so the club member knows what to fix');
    const opportunity = await this.opportunities.findById(opportunityId);
    if (!opportunity) throw new AppError(404, 'Opportunity not found');
    if (opportunity.status !== 'PENDING') throw new AppError(400, 'Only a PENDING listing can be reviewed');
    await this.opportunities.updateStatus(opportunityId, decision);              // VALIDATED = visible to students; REJECTED = back to the club member
    await this.decisions.create(opportunityId, admin.id, decision, text || null); // keeps a ReviewDecision
    await this.#notifyOwner(opportunity, decision === 'VALIDATED'                 // "Receive listing decision"
      ? `Your listing "${opportunity.title}" was validated and is now visible to students.`
      : `Your listing "${opportunity.title}" was rejected: ${text}`);
    return this.opportunities.findById(opportunityId);
  }

  // ---------- Handle reported listings ----------
  async listOpenReports() {
    return this.reports.findOpen();
  }

  async handleReport(reportId, closeListing) {     // closes the report, and the listing too if the admin decides so
    const report = await this.reports.findById(reportId);
    if (!report || report.status !== 'OPEN') throw new AppError(404, 'Open report not found');
    if (closeListing) {
      const opportunity = await this.opportunities.findById(report.opportunity_id);
      await this.opportunities.updateStatus(report.opportunity_id, 'CLOSED');
      await this.#notifyOwner(opportunity, `Your listing "${opportunity.title}" was closed by an admin after a report: ${report.reason}`);
    }
    await this.reports.markHandled(reportId);
    return { handled: true, listingClosed: Boolean(closeListing) };
  }

  // ---------- Verify club account ----------
  async listPendingClubs() {
    return this.users.findPendingClubs();
  }

  async verifyClub(clubId, admin) {
    const club = await this.users.findById(clubId);
    if (!club || club.role !== 'CLUB_MEMBER' || club.account_status !== 'PENDING_VERIFICATION') {
      throw new AppError(404, 'No club account is waiting for verification with this id');
    }
    await this.users.verifyClub(clubId, admin.id); // association "verifies" (verifier = this admin)
    await this.notifyObservers({ userId: club.id, email: club.email,
      message: `Your club account for "${club.club_name}" is verified. You can now publish listings.` });
    return this.users.findById(clubId);
  }

  // ---------- Manage users ----------
  async listUsers() {
    return this.users.findAll();
  }

  async setBlocked(userId, admin, blocked) {       // blockUser(u) / unblockUser(u)
    const user = await this.users.findById(userId);
    if (!user) throw new AppError(404, 'User not found');
    if (user.role === 'ADMIN') throw new AppError(400, 'An admin account cannot be blocked');
    if (!blocked && user.account_status !== 'BLOCKED') throw new AppError(400, 'This account is not blocked');
    await this.users.setAccountStatus(userId, blocked ? 'BLOCKED' : 'ACTIVE');
    return this.users.findById(userId);
  }

  async #notifyOwner(opportunity, message) {       // warns the club member who published the listing
    if (!opportunity.created_by) return;           // the publisher's account was deleted
    const owner = await this.users.findById(opportunity.created_by);
    await this.notifyObservers({ userId: owner.id, email: owner.email, message });
  }
}

module.exports = AdminService;                     // exports the class
