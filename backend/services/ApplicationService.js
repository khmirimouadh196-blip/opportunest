// Business layer: application tracking. This class is the SUBJECT of the Observer pattern.
const AppError = require('../utils/AppError');

const STATUSES = ['TO_APPLY', 'APPLIED', 'INTERVIEW', 'ACCEPTED', 'REJECTED'];

class ApplicationService {
  constructor(applicationRepository, opportunityRepository) {
    this.applications = applicationRepository;
    this.opportunities = opportunityRepository;
    this.observers = []; // the list of subscribed observers
  }

  // --- Subject methods (Observer pattern) ---
  attach(observer) {
    this.observers.push(observer);
  }

  detach(observer) {
    this.observers = this.observers.filter((o) => o !== observer);
  }

  async notifyObservers(application) {
    for (const observer of this.observers) {
      await observer.update(application);
    }
  }

  // --- Business methods ---
  async list(studentId) {
    return this.applications.findByStudent(studentId);
  }

  async track(studentId, opportunityId) {
    if (!(await this.opportunities.findById(opportunityId))) throw new AppError(404, 'Opportunity not found');
    await this.applications.insert(studentId, opportunityId);
    return this.list(studentId);
  }

  // When the status changes, every observer is notified automatically.
  async updateStatus(id, studentId, status, notes) {
    const application = await this.#getOwn(id, studentId);
    if (!STATUSES.includes(status)) throw new AppError(400, `Status must be one of: ${STATUSES.join(', ')}`);
    const statusChanged = application.status !== status;
    await this.applications.updateStatus(id, status, notes ?? application.notes);
    const updated = await this.applications.findById(id);
    if (statusChanged) {
      await this.notifyObservers(updated);
    }
    return updated;
  }

  async remove(id, studentId) {
    await this.#getOwn(id, studentId);
    await this.applications.delete(id);
  }

  async #getOwn(id, studentId) {
    const application = await this.applications.findById(id);
    if (!application || application.student_id !== studentId) throw new AppError(404, 'Application not found');
    return application;
  }
}

module.exports = ApplicationService;
