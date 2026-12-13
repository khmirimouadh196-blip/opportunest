# admin_controller.py – presentation layer of the API: Verify club account, Handle reported listings (Admin only).

from flask import Blueprint, g, jsonify

from controllers.helpers import body
from middleware.auth import require_auth, require_role


def create_admin_controller(admin_service):
    bp = Blueprint("admin", __name__)

    @bp.get("/admin/club-requests")      # club accounts to verify
    @require_auth
    @require_role("ADMIN")
    def club_requests():
        return jsonify(admin_service.list_club_requests())

    @bp.post("/admin/club-requests/<int:club_id>/verify")  # Verify club account
    @require_auth
    @require_role("ADMIN")
    def verify(club_id):
        return jsonify(admin_service.verify_club_account(club_id, g.user))

    @bp.get("/admin/reports")            # open reports
    @require_auth
    @require_role("ADMIN")
    def reports():
        return jsonify(admin_service.list_reports())

    @bp.post("/admin/reports/<int:report_id>/handle")  # {action: DISMISS | REJECT_LISTING, comment}
    @require_auth
    @require_role("ADMIN")
    def handle(report_id):
        data = body()
        return jsonify(admin_service.handle_report(report_id, g.user, data.get("action"), data.get("comment")))

    return bp
