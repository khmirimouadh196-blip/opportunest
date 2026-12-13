# admin_service.py – business layer: Verify club account and Handle reported listings (Admin).
# Validate / Reject listing are in OpportunityService (they are about listings).

from utils.app_error import AppError


class AdminService:
    def __init__(self, user_repository, listing_report_repository, opportunity_service):
        self.users = user_repository
        self.reports = listing_report_repository
        self.opportunities = opportunity_service  # "Handle reported listings" extends "Review listing"

    def list_club_requests(self):        # club accounts waiting for verification
        return self.users.find_pending_club_accounts()

    def verify_club_account(self, club_id, admin):  # PENDING_VERIFICATION → ACTIVE
        club = self.users.find_by_id(club_id)
        if not club or club["role"] != "CLUB_MEMBER":
            raise AppError(404, "Club account not found")
        if club["account_status"] != "PENDING_VERIFICATION":
            raise AppError(400, "This account is not waiting for verification")
        self.users.verify_club_account(club_id, admin["id"])
        return self.users.find_by_id(club_id)

    def list_reports(self):              # reported listings that are still OPEN
        return self.reports.find_open()

    def handle_report(self, report_id, admin, action, comment):  # keep the listing, or reject it
        report = self.reports.find_by_id(report_id)
        if not report or report["status"] != "OPEN":
            raise AppError(404, "Open report not found")
        if action == "DISMISS":          # the listing is fine
            self.reports.mark_handled(report_id, "DISMISSED", admin["id"])
        elif action == "REJECT_LISTING":  # outdated or suspicious: Reject listing (with a comment)
            self.opportunities.reject(report["opportunity_id"], admin, comment)
            self.reports.mark_handled(report_id, "LISTING_REJECTED", admin["id"])
        else:
            raise AppError(400, "Action must be DISMISS or REJECT_LISTING")
        return self.list_reports()
