# cv_controller.py – presentation layer of the API: Upload CV (student) and View applicant CV (club member).

from flask import Blueprint, g, jsonify, send_file

from controllers.helpers import body
from middleware.auth import require_auth, require_role


def create_cv_controller(cv_service):
    bp = Blueprint("cv", __name__)

    @bp.post("/users/me/cv")             # POST {fileName, content (base64)}
    @require_auth
    @require_role("STUDENT")
    def upload():
        data = body()
        return jsonify(cv_service.upload(g.user["id"], data.get("fileName"), data.get("content"))), 201

    @bp.get("/users/me/cv")              # download my CV
    @require_auth
    @require_role("STUDENT")
    def download_own():
        file = cv_service.get_own(g.user["id"])
        return send_file(file["full_path"], as_attachment=True, download_name=file["file_name"])

    @bp.get("/applications/<int:application_id>/cv")  # CV of an applicant (owner of the listing)
    @require_auth
    @require_role("CLUB_MEMBER", "ADMIN")
    def download_applicant(application_id):
        file = cv_service.get_for_application(application_id, g.user)
        return send_file(file["full_path"], as_attachment=True, download_name=file["file_name"])

    return bp
