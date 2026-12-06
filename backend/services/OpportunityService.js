// Business layer: opportunities. Uses the Factory Method pattern to create them.
const AppError = require('../utils/AppError');
const { InternshipFactory, HackathonFactory, ScholarshipFactory } = require('../factories/OpportunityFactory');

class OpportunityService {
  constructor(opportunityRepository) {
    this.repo = opportunityRepository;
    // One concrete factory per type. To add a new type, add its factory here (no other change).
    this.factories = {
      INTERNSHIP: new InternshipFactory(),
      HACKATHON: new HackathonFactory(),
      SCHOLARSHIP: new ScholarshipFactory(),
    };
  }

  #factoryFor(type) {
    const factory = this.factories[String(type || '').toUpperCase()];
    if (!factory) throw new AppError(400, 'Type must be INTERNSHIP, HACKATHON or SCHOLARSHIP');
    return factory;
  }

  // Students only see validated listings whose deadline has not passed.
  async search(filters) {
    return this.repo.findAll(filters, 'VALIDATED');
  }

  async getById(id) {
    const opportunity = await this.repo.findById(id);
    if (!opportunity) throw new AppError(404, 'Opportunity not found');
    return opportunity;
  }

  // Factory Method in action: the right factory builds and validates the right object.
  async create(type, data, user) {
    const opportunity = this.#factoryFor(type).publish(data);
    // Listings from club members wait for admin validation; admin listings are published directly.
    const status = user.role === 'ADMIN' ? 'VALIDATED' : 'PENDING';
    const id = await this.repo.insert(opportunity.toRow(), status, user.id);
    return this.getById(id);
  }

  async update(id, type, data, user) {
    const existing = await this.getById(id);
    this.#checkOwner(existing, user);
    const opportunity = this.#factoryFor(type).publish(data);
    await this.repo.update(id, opportunity.toRow());
    return this.getById(id);
  }

  async delete(id, user) {
    const existing = await this.getById(id);
    this.#checkOwner(existing, user);
    await this.repo.delete(id);
  }

  async listMine(user) {
    return this.repo.findByCreator(user.id);
  }

  // Admin only
  async listPending() {
    return this.repo.findByStatus('PENDING');
  }

  async setStatus(id, status) {
    if (!['VALIDATED', 'REJECTED'].includes(status)) throw new AppError(400, 'Status must be VALIDATED or REJECTED');
    await this.getById(id);
    await this.repo.updateStatus(id, status);
    return this.getById(id);
  }

  #checkOwner(opportunity, user) {
    if (user.role !== 'ADMIN' && opportunity.created_by !== user.id) {
      throw new AppError(403, 'You can only change your own listings');
    }
  }
}

module.exports = OpportunityService;
