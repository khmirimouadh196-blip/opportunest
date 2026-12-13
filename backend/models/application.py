# application.py – business rules of the association class Application (Student applies to Opportunity).

STATUSES = ["APPLIED", "INTERVIEW", "ACCEPTED", "REJECTED", "WITHDRAWN"]  # enumeration ApplicationStatus
CLUB_STATUSES = ["APPLIED", "INTERVIEW", "ACCEPTED", "REJECTED"]          # what the listing owner can set


def can_change_status(current, new):     # changeStatus(): a withdrawn application cannot change any more
    return current != "WITHDRAWN" and new in CLUB_STATUSES and current != new
