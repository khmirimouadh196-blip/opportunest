// OpportunityService.js – business layer: listings (Add, Edit, Resubmit, Close, Delete) and their review by an admin.
// Uses the Factory Method pattern to create listings, and is a SUBJECT of the Observer pattern
// ("Receive listing decision" → in-app notification + email).

const AppError = require('../utils/AppError');     // errors with an HTTP status
const Subject = require('../observers/Subject');   // Observer pattern: attach / detach / notifyObservers
const { InternshipFactory, HackathonFactory, ScholarshipFactory } = require('../factories/OpportunityFactory'); // the 3 concrete factories

class OpportunityService extends Subject {
  constructor(opportunityRepository, reviewDecisionRepository) { // receives the repositories (dependency injection)
    super();                                       // Subject constructor (the list of observers)
    this.repo = opportunityRepository;             // to read/write opportunities
    this.reviews = reviewDecisionRepository;       // to keep the history of admin decisions
    this.factories = {                             // one concrete factory per type; to add a type, add one line here
      INTERNSHIP: new InternshipFactory(),
      HACKATHON: new HackathonFactory(),
      SCHOLARSHIP: new ScholarshipFactory(),
    };
  }

  #factoryFor(type) {                              // private: picks the factory that matches the type
    const factory = this.factories[String(type || '').toUpperCase()]; // e.g. 'hackathon' → HackathonFactory
    if (!factory) throw new AppError(400, 'Type must be INTERNSHIP, HACKATHON or SCHOLARSHIP'); // unknown type
    return factory;
  }

  // ---------- Browsing (Student) ----------
  async search(filters) {                          // Browse / Filter: only VALIDATED listings that are not expired
    return this.repo.findVisible(filters);
  }

  async getById(id) {                              // View opportunity details: one opportunity, or a 404 error
    const opportunity = await this.repo.findById(id);
    if (!opportunity) throw new AppError(404, 'Opportunity not found');
    return opportunity;
  }

  // ---------- Listings (Club Member; Admin inherits Club Member) ----------
  async create(type, data, user) {                 // Add listing (Add internship / hackathon / scholarship) – Factory Method in action
    const opportunity = this.#factoryFor(type).publish(data); // the right factory builds AND validates the right object (required fields and dates)
    const id = await this.repo.insert(opportunity.toRow(), 'PENDING', user.id); // a new listing is PENDING and hidden until an admin validates it
    return this.getById(id);                       // returns the saved listing
  }

  async update(id, type, data, user) {             // Edit listing; if it was REJECTED this is "Resubmit rejected listing"
    const existing = await this.#getOwn(id, user); // 404/403 if it does not exist or is not his
    if (existing.status === 'CLOSED') throw new AppError(400, 'A closed listing cannot be edited');
    const opportunity = this.#factoryFor(type).publish(data); // builds and validates the new version with the factory
    const status = existing.status === 'REJECTED' ? 'PENDING' : existing.status; // resubmit: back to the admin
    await this.repo.update(id, opportunity.toRow(), status);
    return this.getById(id);
  }

  async close(id, user) {                          // Close listing: students cannot apply any more
    const existing = await this.#getOwn(id, user);
    if (existing.status !== 'VALIDATED') throw new AppError(400, 'Only a validated listing can be closed');
    await this.repo.updateStatus(id, 'CLOSED');
    return this.getById(id);
  }

  async delete(id, user) {                         // Delete listing
    await this.#getOwn(id, user);
    await this.repo.delete(id);
  }

  async listMine(user) {                           // View my listings (with /applicantCount and the last review comment)
    return this.repo.findByOwner(user.id);
  }

  // ---------- Administration (Admin) ----------
  async listPending() {                            // listings waiting for "Review listing"
    return this.repo.findByStatus('PENDING');
  }

  async validate(id, admin, comment) {             // Validate listing (a kind of Review listing)
    const listing = await this.getById(id);
    if (listing.status !== 'PENDING') throw new AppError(400, 'Only a pending listing can be validated');
    return this.#decide(listing, admin, 'VALIDATED', comment);
  }

  async reject(id, admin, comment) {               // Reject listing: it goes back to the club member with a comment
    const listing = await this.getById(id);
    if (!['PENDING', 'VALIDATED'].includes(listing.status)) throw new AppError(400, 'This listing cannot be rejected');
    if (!String(comment || '').trim()) throw new AppError(400, 'Write a comment to explain the rejection');
    return this.#decide(listing, admin, 'REJECTED', comment);
  }

  async #decide(listing, admin, decision, comment) { // private: saves the decision and notifies the owner (Observer)
    const text = String(comment || '').trim();
    await this.repo.updateStatus(listing.id, decision);
    await this.reviews.create(listing.id, admin.id, decision, text); // ReviewDecision (history of the listing)
    if (listing.created_by && listing.created_by !== admin.id) { // Receive listing decision (no need to notify yourself)
      await this.notifyObservers({
        userId: listing.created_by,
        email: listing.owner_email,
        message: decision === 'VALIDATED'
          ? `Your listing "${listing.title}" was validated: students can see it now.`
          : `Your listing "${listing.title}" was rejected: ${text}`,
      });
    }
    return this.getById(listing.id);
  }

  async #getOwn(id, user) {                        // private: the listing, only if the user is its owner
    const listing = await this.getById(id);        // 404 if it does not exist
    if (listing.created_by !== user.id) throw new AppError(403, 'You can only change your own listings'); // 403 = forbidden
    return listing;
  }
}

module.exports = OpportunityService;               // exports the class
