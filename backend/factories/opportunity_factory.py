# DESIGN PATTERN 1: FACTORY METHOD (creational)
# "Define an interface for creating an object, but let subclasses decide which class to
# instantiate." (Gamma et al., 1995)
#
# Problem: the app creates 3 kinds of opportunities. One factory with if/else on the type
# would break the Open/Closed Principle: adding a new type would mean modifying that code.
# Solution (same structure as the CarFactory example of the course):
#   - OpportunityFactory (Creator) declares the factory method create_opportunity().
#   - Each concrete factory (Concrete Creator) decides which product class to instantiate.
#   - publish() is the shared logic that uses the factory method (like deliverCar() in the course).
# To add a new type (e.g. Training), we ADD a Training class and a TrainingFactory: no existing class changes.

from abc import ABC, abstractmethod

from models.opportunity import Hackathon, Internship, Scholarship


class OpportunityFactory(ABC):           # Creator (abstract: cannot be created directly)
    @abstractmethod
    def create_opportunity(self, data):  # THE factory method: each subclass gives its own version
        ...

    def publish(self, data):             # shared logic used by every factory
        opportunity = self.create_opportunity(data)  # 1. the subclass creates the right product
        opportunity.validate()           # 2. the product checks its own data
        return opportunity               # 3. the ready, validated object


class InternshipFactory(OpportunityFactory):   # Concrete Creator 1
    def create_opportunity(self, data):
        return Internship(data)


class HackathonFactory(OpportunityFactory):    # Concrete Creator 2
    def create_opportunity(self, data):
        return Hackathon(data)


class ScholarshipFactory(OpportunityFactory):  # Concrete Creator 3
    def create_opportunity(self, data):
        return Scholarship(data)
