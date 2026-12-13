# application_controller.py – presentation layer of the API for applications.

from flask import Blueprint, g, jsonify

from controllers.helpers import body, to_int
from middleware.auth import require_auth, require_role


def create_application_controller(application_service):
    bp = Blueprint("applications", __name__)

    @bp.get("/applications")             # Track applications (student)
    @require_auth
    @require_role("STUDENT")
    def list_applications():
        return jsonify(application_service.list(g.user["id"]))

    @bp.post("/applications")            # POST {opportunityId, message} (Apply to opportunity)
    @require_auth
    @require_role("STUDENT")
    def apply():
        data = body()
        opportunity_id = to_int(data.get("opportunityId"), "opportunityId")
        return jsonify(application_service.apply(g.user["id"], opportunity_id, data.get("message"))), 201

    @bp.post("/applications/<int:application_id>/notes")  # POST {text} (Add notes to an application)
    @require_auth
    @require_role("STUDENT")
    def add_note(application_id):
        return jsonify(application_service.add_note(application_id, g.user["id"], body().get("text"))), 201

    @bp.patch("/applications/<int:application_id>/status")  # PATCH {status} (Update application status)
    @require_auth
    @require_role("CLUB_MEMBER", "ADMIN")  # the owner of the listing (Admin inherits Club Member)
    def update_status(application_id):
        return jsonify(application_service.update_status(application_id, g.user, body().get("status")))

    return bp
