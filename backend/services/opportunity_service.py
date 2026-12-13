# opportunity_service.py – business layer: listings (Add, Edit, Resubmit, Close, Delete) and their review.
# Uses the Factory Method pattern to create listings, and is a SUBJECT of the Observer pattern
# ("Receive listing decision" → in-app notification + email).

from factories.opportunity_factory import HackathonFactory, InternshipFactory, ScholarshipFactory
from observers.subject import Subject
from utils.app_error import AppError


class OpportunityService(Subject):
    def __init__(self, opportunity_repository, review_decision_repository):  # dependency injection
        super().__init__()               # Subject constructor (the list of observers)
        self.repo = opportunity_repository
        self.reviews = review_decision_repository
        self.factories = {               # one concrete factory per type; to add a type, add one line here
            "INTERNSHIP": InternshipFactory(),
            "HACKATHON": HackathonFactory(),
            "SCHOLARSHIP": ScholarshipFactory(),
        }

    def _factory_for(self, type_):       # private: picks the factory that matches the type
        factory = self.factories.get(str(type_ or "").upper())
        if not factory:
            raise AppError(400, "Type must be INTERNSHIP, HACKATHON or SCHOLARSHIP")
        return factory

    # ---------- Browsing (Student) ----------
    def search(self, filters):           # Browse / Filter: only VALIDATED listings that are not expired
        return self.repo.find_visible(filters)

    def get_by_id(self, opportunity_id):  # View opportunity details, or a 404 error
        opportunity = self.repo.find_by_id(opportunity_id)
        if not opportunity:
            raise AppError(404, "Opportunity not found")
        return opportunity

    # ---------- Listings (Club Member; Admin inherits Club Member) ----------
    def create(self, type_, data, user):  # Add listing – Factory Method in action
        opportunity = self._factory_for(type_).publish(data)  # the right factory builds AND validates the right object
        new_id = self.repo.insert(opportunity.to_row(), "PENDING", user["id"])  # PENDING and hidden until validated
        return self.get_by_id(new_id)

    def update(self, opportunity_id, type_, data, user):  # Edit listing; if REJECTED → Resubmit rejected listing
        existing = self._get_own(opportunity_id, user)
        if existing["status"] == "CLOSED":
            raise AppError(400, "A closed listing cannot be edited")
        opportunity = self._factory_for(type_).publish(data)
        status = "PENDING" if existing["status"] == "REJECTED" else existing["status"]  # resubmit: back to the admin
        self.repo.update(opportunity_id, opportunity.to_row(), status)
        return self.get_by_id(opportunity_id)

    def close(self, opportunity_id, user):  # Close listing: students cannot apply any more
        existing = self._get_own(opportunity_id, user)
        if existing["status"] != "VALIDATED":
            raise AppError(400, "Only a validated listing can be closed")
        self.repo.update_status(opportunity_id, "CLOSED")
        return self.get_by_id(opportunity_id)

    def delete(self, opportunity_id, user):  # Delete listing
        self._get_own(opportunity_id, user)
        self.repo.delete(opportunity_id)

    def list_mine(self, user):           # View my listings
        return self.repo.find_by_owner(user["id"])

    # ---------- Administration (Admin) ----------
    def list_pending(self):              # listings waiting for "Review listing"
        return self.repo.find_by_status("PENDING")

    def validate(self, opportunity_id, admin, comment=None):  # Validate listing
        listing = self.get_by_id(opportunity_id)
        if listing["status"] != "PENDING":
            raise AppError(400, "Only a pending listing can be validated")
        return self._decide(listing, admin, "VALIDATED", comment)

    def reject(self, opportunity_id, admin, comment):  # Reject listing: back to the club member with a comment
        listing = self.get_by_id(opportunity_id)
        if listing["status"] not in ("PENDING", "VALIDATED"):
            raise AppError(400, "This listing cannot be rejected")
        if not str(comment or "").strip():
            raise AppError(400, "Write a comment to explain the rejection")
        return self._decide(listing, admin, "REJECTED", comment)

    def _decide(self, listing, admin, decision, comment):  # private: saves the decision and notifies the owner
        text = str(comment or "").strip()
        self.repo.update_status(listing["id"], decision)
        self.reviews.create(listing["id"], admin["id"], decision, text)  # ReviewDecision (history of the listing)
        if listing["created_by"] and listing["created_by"] != admin["id"]:  # Receive listing decision
            self.notify_observers({
                "user_id": listing["created_by"],
                "email": listing["owner_email"],
                "message": (f'Your listing "{listing["title"]}" was validated: students can see it now.'
                            if decision == "VALIDATED" else f'Your listing "{listing["title"]}" was rejected: {text}'),
            })
        return self.get_by_id(listing["id"])

    def _get_own(self, opportunity_id, user):  # private: the listing, only if the user is its owner
        listing = self.get_by_id(opportunity_id)
        if listing["created_by"] != user["id"]:
            raise AppError(403, "You can only change your own listings")
        return listing
