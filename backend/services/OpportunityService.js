// OpportunityService.js – business layer: listings of club members. Uses the Factory Method pattern to create them.

const AppError = require('../utils/AppError');     // errors with an HTTP status
const { InternshipFactory, HackathonFactory, ScholarshipFactory } = require('../factories/OpportunityFactory'); // the 3 concrete factories

class OpportunityService {
  constructor(opportunityRepository) {             // receives the repository (dependency injection)
    this.repo = opportunityRepository;
    this.factories = {                             // one concrete factory per type; to add a type, add one line here
      INTERNSHIP: new InternshipFactory(),
      HACKATHON: new HackathonFactory(),
      SCHOLARSHIP: new ScholarshipFactory(),
    };
  }

  #factoryFor(type) {                              // picks the factory that matches the type
    const factory = this.factories[String(type || '').toUpperCase()];
    if (!factory) throw new AppError(400, 'Type must be INTERNSHIP, HACKATHON or SCHOLARSHIP');
    return factory;
  }

  async search(filters) {                          // "Browse / Filter opportunities": only visible listings
    return this.repo.findVisible(filters);
  }

  async getById(id) {
    const opportunity = await this.repo.findById(id);
    if (!opportunity) throw new AppError(404, 'Opportunity not found');
    return opportunity;
  }

  async getForViewer(id, user) {                   // "View opportunity details": a hidden listing is only shown to its owner and to admins
    const opportunity = await this.getById(id);
    const canSee = OpportunityService.isVisibleToStudents(opportunity) || opportunity.created_by === user.id || user.role === 'ADMIN';
    if (!canSee) throw new AppError(404, 'Opportunity not found');
    return opportunity;
  }

  static isVisibleToStudents(o) {                  // isVisibleToStudents(): validated and not expired
    return o.status === 'VALIDATED' && String(o.deadline).slice(0, 10) >= new Date().toISOString().slice(0, 10);
  }

  async create(type, data, user) {                 // "Add listing" (Add internship / hackathon / scholarship)
    const opportunity = this.#factoryFor(type).publish(data); // Factory Method: the right factory builds AND validates the right object
    const id = await this.repo.insert(opportunity.toRow(), 'PENDING', user.id); // a new listing is PENDING and hidden until an admin validates it
    return this.getById(id);
  }

  async update(id, type, data, user) {             // "Edit listing" and "Resubmit rejected listing"
    const existing = await this.#getOwn(id, user);
    if (existing.status === 'CLOSED') throw new AppError(400, 'A closed listing cannot be edited');
    const opportunity = this.#factoryFor(type).publish(data);
    await this.repo.update(id, opportunity.toRow(), 'PENDING'); // every change goes back to the admin for validation
    return this.getById(id);
  }

  async close(id, user) {                          // "Close listing": stops new applications
    const existing = await this.#getOwn(id, user);
    if (existing.status !== 'VALIDATED') throw new AppError(400, 'Only a published (validated) listing can be closed');
    await this.repo.updateStatus(id, 'CLOSED');
    return this.getById(id);
  }

  async delete(id, user) {                         // "Delete listing"
    await this.#getOwn(id, user);
    await this.repo.delete(id);
  }

  async listMine(user) {                           // "View my listings" (with applicant count and the admin's last comment)
    return this.repo.findByCreator(user.id);
  }

  async #getOwn(id, user) {                        // a club member can only change his own listings
    const opportunity = await this.getById(id);
    if (opportunity.created_by !== user.id) throw new AppError(403, 'You can only change your own listings');
    return opportunity;
  }
}

module.exports = OpportunityService;               // exports the class
