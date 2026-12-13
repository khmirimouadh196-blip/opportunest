# bookmark_service.py – business layer: Bookmark opportunity, View saved opportunities, Remove bookmark.

from models.opportunity import Opportunity
from utils.app_error import AppError


class BookmarkService:
    def __init__(self, bookmark_repository, opportunity_repository):
        self.bookmarks = bookmark_repository
        self.opportunities = opportunity_repository

    def list(self, student_id):          # View saved opportunities
        return self.bookmarks.find_by_student(student_id)

    def add(self, student_id, opportunity_id):  # Bookmark opportunity
        listing = self.opportunities.find_by_id(opportunity_id)
        if not listing or not Opportunity.is_visible_to_students(listing):  # it must exist and be visible
            raise AppError(404, "Opportunity not found")
        self.bookmarks.insert(student_id, opportunity_id)
        return {"studentId": student_id, "opportunityId": opportunity_id}

    def remove(self, student_id, opportunity_id):  # Remove bookmark (extends View saved opportunities)
        self.bookmarks.delete(student_id, opportunity_id)
