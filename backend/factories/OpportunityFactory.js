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

const { Internship, Hackathon, Scholarship } = require('../models/Opportunity'); // the concrete products

class OpportunityFactory {                         // Creator (abstract)
  constructor() {
    if (new.target === OpportunityFactory) {       // refuse "new OpportunityFactory()": only subclasses can be created
      throw new Error('OpportunityFactory is abstract');
    }
  }

  createOpportunity(data) {                        // THE factory method: each subclass gives its own version
    throw new Error('createOpportunity() must be implemented by the subclass');
  }

  publish(data) {                                  // shared logic used by every factory
    const opportunity = this.createOpportunity(data); // 1. the subclass creates the right product
    opportunity.validate();                        // 2. the product checks its own data
    return opportunity;                            // 3. the ready, validated object
  }
}

class InternshipFactory extends OpportunityFactory { // Concrete Creator 1
  createOpportunity(data) {
    return new Internship(data);                   // decides: this factory makes Internships
  }
}

class HackathonFactory extends OpportunityFactory {  // Concrete Creator 2
  createOpportunity(data) {
    return new Hackathon(data);                    // decides: this factory makes Hackathons
  }
}

class ScholarshipFactory extends OpportunityFactory { // Concrete Creator 3
  createOpportunity(data) {
    return new Scholarship(data);                  // decides: this factory makes Scholarships
  }
}

module.exports = { OpportunityFactory, InternshipFactory, HackathonFactory, ScholarshipFactory }; // exports the 4 classes
