// DESIGN PATTERN 1: FACTORY METHOD (creational)
// "Define an interface for creating an object, but let subclasses decide which class to
// instantiate." (Gamma et al., 1995)
//
// Problem: the app creates 3 kinds of opportunities. One factory with if/else on the type
// would break the Open/Closed Principle: adding a new type would mean modifying that code.
// Solution (same structure as the CarFactory example of the course):
//   - OpportunityFactory (Creator) declares the factory method createOpportunity().
//   - Each concrete factory (Concrete Creator) decides which product class to instantiate.
//   - publish() is the shared logic that uses the factory method (like deliverCar() in the course).
// To add a new type (e.g. Training), we ADD a Training class and a TrainingFactory: no existing class changes.
const { Internship, Hackathon, Scholarship } = require('../models/Opportunity');

// Creator (abstract)
class OpportunityFactory {
  constructor() {
    if (new.target === OpportunityFactory) {
      throw new Error('OpportunityFactory is abstract');
    }
  }

  // The factory method: implemented by the subclasses.
  createOpportunity(data) {
    throw new Error('createOpportunity() must be implemented by the subclass');
  }

  // Template logic shared by all factories: create the product, then validate it.
  publish(data) {
    const opportunity = this.createOpportunity(data);
    opportunity.validate();
    return opportunity;
  }
}

// Concrete creators
class InternshipFactory extends OpportunityFactory {
  createOpportunity(data) {
    return new Internship(data);
  }
}

class HackathonFactory extends OpportunityFactory {
  createOpportunity(data) {
    return new Hackathon(data);
  }
}

class ScholarshipFactory extends OpportunityFactory {
  createOpportunity(data) {
    return new Scholarship(data);
  }
}

module.exports = { OpportunityFactory, InternshipFactory, HackathonFactory, ScholarshipFactory };
