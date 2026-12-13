# application_service.py – business layer: Apply to opportunity, Track applications, Add notes (Student)
# and View applicants, Update application status (Club Member).
# This class is a SUBJECT of the Observer pattern: "Receive new applicant alert" (club member) and
# "Receive status notification" (student), each with an email (Send email notification).

from models.application import CLUB_STATUSES, can_change_status
from models.opportunity import Opportunity
from models.user import is_profile_complete
from observers.subject import Subject
from utils.app_error import AppError


class ApplicationService(Subject):
    def __init__(self, application_repository, opportunity_repository, user_repository):
        super().__init__()               # Subject constructor (the list of observers)
        self.applications = application_repository
        self.opportunities = opportunity_repository
        self.users = user_repository

    # ---------- Student ----------
    def list(self, student_id):          # Track applications (with their notes)
        applications = self.applications.find_by_student(student_id)
        notes = self.applications.find_notes([a["id"] for a in applications])  # all the notes in one query
        for a in applications:
            a["notes"] = [n for n in notes if n["application_id"] == a["id"]]
        return applications

    def apply(self, student_id, opportunity_id, message):  # Apply to opportunity
        student = self.users.find_by_id(student_id)
        if not is_profile_complete(student):  # precondition: the profile is complete
            raise AppError(400, "Complete your profile (field and level) before applying")
        listing = self.opportunities.find_by_id(opportunity_id)
        if not listing or not Opportunity.is_visible_to_students(listing):  # validated and not expired (not closed)
            raise AppError(400, "This opportunity is not open for applications")
        if self.applications.find_one(student_id, opportunity_id):
            raise AppError(400, "You already applied to this opportunity")

        new_id = self.applications.insert(student_id, opportunity_id, str(message or "").strip()[:1000] or None)
        if listing["created_by"]:        # Receive new applicant alert → the owner of the listing
            self.notify_observers({
                "user_id": listing["created_by"],
                "email": listing["owner_email"],
                "message": f'New applicant: {student["full_name"]} applied to "{listing["title"]}".',
            })
        return self.applications.find_by_id(new_id)

    def add_note(self, application_id, student_id, text):  # Add notes to an application
        application = self.applications.find_by_id(application_id)
        if not application or application["student_id"] != student_id:
            raise AppError(404, "Application not found")
        clean = str(text or "").strip()
        if not clean:
            raise AppError(400, "The note is empty")
        self.applications.add_note(application_id, clean[:500])
        return self.list(student_id)

    # ---------- Club Member (owner of the listing) ----------
    def list_applicants(self, opportunity_id, user):  # View applicants
        listing = self.opportunities.find_by_id(opportunity_id)
        if not listing or listing["created_by"] != user["id"]:
            raise AppError(404, "Listing not found")
        return self.applications.find_by_opportunity(opportunity_id)

    def update_status(self, application_id, user, status):  # Update application status → the student is notified
        application = self.applications.find_by_id(application_id)
        if not application or application["owner_id"] != user["id"]:  # only the owner of the listing
            raise AppError(404, "Application not found")
        if status not in CLUB_STATUSES:
            raise AppError(400, f"Status must be one of: {', '.join(CLUB_STATUSES)}")
        if not can_change_status(application["status"], status):
            raise AppError(400, f"The status cannot change from {application['status']} to {status}")
        self.applications.update_status(application_id, status)  # changeStatus()
        self.notify_observers({          # Receive status notification + Send email notification
            "user_id": application["student_id"],
            "email": application["email"],
            "message": f'Your application for "{application["title"]}" is now {status}.',
        })
        return self.applications.find_by_id(application_id)
