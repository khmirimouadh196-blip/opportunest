// ApplicationService.js – business layer: applications. It is a CONCRETE SUBJECT of the Observer pattern:
// a new application warns the club member, a status change warns the student.

const Subject = require('../observers/Subject');   // the Subject base class (attach / detach / notifyObservers)
const AppError = require('../utils/AppError');     // errors with an HTTP status
const OpportunityService = require('./OpportunityService'); // for isVisibleToStudents()
const AuthService = require('./AuthService');      // for isProfileComplete()

const CLUB_STATUSES = ['INTERVIEW', 'ACCEPTED', 'REJECTED']; // statuses the club member can set
const ACTIVE_STATUSES = ['APPLIED', 'INTERVIEW'];            // an application can still change only in these statuses

class ApplicationService extends Subject {
  constructor(applicationRepository, opportunityRepository, userRepository, noteRepository, cvRepository) {
    super();                                       // creates the empty observer list
    this.applications = applicationRepository;
    this.opportunities = opportunityRepository;
    this.users = userRepository;
    this.notes = noteRepository;
    this.cvs = cvRepository;
  }

  // ---------- Student ----------
  async list(studentId) {                          // "Track applications"
    return this.applications.findByStudent(studentId);
  }

  async apply(studentId, opportunityId, message) { // "Apply to opportunity"
    const opportunity = await this.opportunities.findById(opportunityId);
    if (!opportunity || !OpportunityService.isVisibleToStudents(opportunity)) throw new AppError(400, 'This opportunity is not open for applications');
    const student = await this.users.findById(studentId);
    if (!AuthService.isProfileComplete(student)) throw new AppError(400, 'Complete your profile (field and level) before applying'); // precondition
    if (await this.applications.findOne(studentId, opportunityId)) throw new AppError(400, 'You already applied to this opportunity');
    const id = await this.applications.insert(studentId, opportunityId, (message || '').trim() || null);
    const application = await this.applications.findById(id);
    await this.notifyObservers({                   // "Receive new applicant alert" → the club member who owns the listing
      userId: application.owner_id, email: application.owner_email,
      message: `New applicant for "${application.title}": ${application.student_name}.`,
    });
    return application;
  }

  async withdraw(id, studentId) {                  // "Withdraw application"
    const application = await this.#getForStudent(id, studentId);
    if (!ACTIVE_STATUSES.includes(application.status)) throw new AppError(400, `An application that is ${application.status} cannot be withdrawn`);
    await this.applications.updateStatus(id, 'WITHDRAWN');
    return this.applications.findById(id);
  }

  async listNotes(id, studentId) {                 // notes of one application
    await this.#getForStudent(id, studentId);
    return this.notes.findByApplication(id);
  }

  async addNote(id, studentId, text) {             // "Add notes to an application"
    await this.#getForStudent(id, studentId);
    const clean = (text || '').trim();
    if (!clean) throw new AppError(400, 'The note is empty');
    await this.notes.create(id, clean);
    return this.notes.findByApplication(id);
  }

  // ---------- Club member ----------
  async listApplicants(opportunityId, clubMember) { // "View applicants"
    await this.#getOwnOpportunity(opportunityId, clubMember);
    return this.applications.findByOpportunity(opportunityId);
  }

  async updateStatus(id, clubMember, status) {     // "Update application status" → notifies the student
    const application = await this.#getForOwner(id, clubMember);
    if (!CLUB_STATUSES.includes(status)) throw new AppError(400, `Status must be one of: ${CLUB_STATUSES.join(', ')}`);
    if (!ACTIVE_STATUSES.includes(application.status)) throw new AppError(400, `This application is already ${application.status}`);
    await this.applications.updateStatus(id, status);
    const updated = await this.applications.findById(id);
    await this.notifyObservers({                   // "Receive status notification" → the student
      userId: updated.student_id, email: updated.student_email,
      message: `Your application for "${updated.title}" is now ${status}.`,
    });
    return updated;
  }

  async getApplicantCv(id, clubMember) {           // the club member opens the applicant's CV
    const application = await this.#getForOwner(id, clubMember);
    const cv = await this.cvs.findByStudent(application.student_id);
    if (!cv) throw new AppError(404, 'This applicant has not uploaded a CV');
    return cv;
  }

  // ---------- Private checks ----------
  async #getForStudent(id, studentId) {            // the application must belong to this student
    const application = await this.applications.findById(id);
    if (!application || application.student_id !== studentId) throw new AppError(404, 'Application not found');
    return application;
  }

  async #getForOwner(id, clubMember) {             // the application must be for a listing of this club member
    const application = await this.applications.findById(id);
    if (!application || application.owner_id !== clubMember.id) throw new AppError(404, 'Application not found');
    return application;
  }

  async #getOwnOpportunity(opportunityId, clubMember) {
    const opportunity = await this.opportunities.findById(opportunityId);
    if (!opportunity || opportunity.created_by !== clubMember.id) throw new AppError(404, 'Opportunity not found');
    return opportunity;
  }
}

module.exports = ApplicationService;               // exports the class
