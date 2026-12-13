// ApplicationService.js – business layer: Apply to opportunity, Track applications, Add notes (Student)
// and View applicants, Update application status (Club Member).
// This class is a SUBJECT of the Observer pattern: "Receive new applicant alert" (club member) and
// "Receive status notification" (student), each with an email (Send email notification).

const AppError = require('../utils/AppError');     // errors with an HTTP status
const Subject = require('../observers/Subject');   // Observer pattern
const { CLUB_STATUSES, canChangeStatus } = require('../models/Application'); // rules of the Application class
const { isProfileComplete } = require('../models/User');
const { Opportunity } = require('../models/Opportunity');

class ApplicationService extends Subject {
  constructor(applicationRepository, opportunityRepository, userRepository) { // dependency injection
    super();                                       // Subject constructor (the list of observers)
    this.applications = applicationRepository;     // to read/write applications and notes
    this.opportunities = opportunityRepository;    // to check the listing
    this.users = userRepository;                   // to check the student's profile
  }

  // ---------- Student ----------
  async list(studentId) {                          // Track applications (with their notes)
    const list = await this.applications.findByStudent(studentId);
    const notes = await this.applications.findNotes(list.map((a) => a.id)); // all the notes in one query
    return list.map((a) => ({ ...a, notes: notes.filter((n) => n.application_id === a.id) }));
  }

  async apply(studentId, opportunityId, message) { // Apply to opportunity
    const student = await this.users.findById(studentId);
    if (!isProfileComplete(student)) {             // precondition: the profile is complete
      throw new AppError(400, 'Complete your profile (field and level) before applying');
    }
    const listing = await this.opportunities.findById(opportunityId);
    if (!listing || !Opportunity.isVisibleToStudents(listing)) { // must be validated and not expired (not closed)
      throw new AppError(400, 'This opportunity is not open for applications');
    }
    if (await this.applications.findOne(studentId, opportunityId)) throw new AppError(400, 'You already applied to this opportunity');

    const id = await this.applications.insert(studentId, opportunityId, String(message || '').trim().slice(0, 1000) || null);
    if (listing.created_by) {                      // Receive new applicant alert → the owner of the listing
      await this.notifyObservers({
        userId: listing.created_by,
        email: listing.owner_email,
        message: `New applicant: ${student.full_name} applied to "${listing.title}".`,
      });
    }
    return this.applications.findById(id);
  }

  async addNote(applicationId, studentId, text) {  // Add notes to an application (extends Track applications)
    const application = await this.applications.findById(applicationId);
    if (!application || application.student_id !== studentId) throw new AppError(404, 'Application not found');
    const clean = String(text || '').trim();
    if (!clean) throw new AppError(400, 'The note is empty');
    await this.applications.addNote(applicationId, clean.slice(0, 500));
    return this.list(studentId);
  }

  // ---------- Club Member (owner of the listing) ----------
  async listApplicants(opportunityId, user) {      // View applicants
    const listing = await this.opportunities.findById(opportunityId);
    if (!listing || listing.created_by !== user.id) throw new AppError(404, 'Listing not found');
    return this.applications.findByOpportunity(opportunityId);
  }

  async updateStatus(applicationId, user, status) { // Update application status → the student is notified (Observer)
    const application = await this.applications.findById(applicationId);
    if (!application || application.owner_id !== user.id) throw new AppError(404, 'Application not found'); // only the owner of the listing
    if (!CLUB_STATUSES.includes(status)) throw new AppError(400, `Status must be one of: ${CLUB_STATUSES.join(', ')}`);
    if (!canChangeStatus(application.status, status)) throw new AppError(400, `The status cannot change from ${application.status} to ${status}`);
    await this.applications.updateStatus(applicationId, status); // changeStatus()
    await this.notifyObservers({                   // Receive status notification + Send email notification
      userId: application.student_id,
      email: application.email,
      message: `Your application for "${application.title}" is now ${status}.`,
    });
    return this.applications.findById(applicationId);
  }
}

module.exports = ApplicationService;               // exports the class
