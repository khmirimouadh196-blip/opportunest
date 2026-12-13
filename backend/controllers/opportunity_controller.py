# opportunity_controller.py – presentation layer of the API for opportunities (listings).

from flask import Blueprint, g, jsonify, request

from controllers.helpers import body
from middleware.auth import require_auth, require_role


def create_opportunity_controller(opportunity_service, application_service):
    bp = Blueprint("opportunities", __name__)
    can_publish = require_role("CLUB_MEMBER", "ADMIN")  # Admin inherits Club Member
    admin_only = require_role("ADMIN")

    @bp.get("/opportunities")            # GET /api/opportunities?type=&field=... (Browse, Filter)
    @require_auth
    def search():
        filters = {k: request.args.get(k) for k in ("type", "field", "location", "deadline", "q")}
        return jsonify(opportunity_service.search(filters))

    @bp.get("/opportunities/mine")       # View my listings
    @require_auth
    @can_publish
    def mine():
        return jsonify(opportunity_service.list_mine(g.user))

    @bp.get("/opportunities/pending")    # admin: listings to review
    @require_auth
    @admin_only
    def pending():
        return jsonify(opportunity_service.list_pending())

    @bp.get("/opportunities/<int:opportunity_id>")  # View opportunity details
    @require_auth
    def get_one(opportunity_id):
        return jsonify(opportunity_service.get_by_id(opportunity_id))

    @bp.post("/opportunities")           # Add listing
    @require_auth
    @can_publish
    def create():
        data = body()
        return jsonify(opportunity_service.create(data.pop("type", None), data, g.user)), 201

    @bp.put("/opportunities/<int:opportunity_id>")  # Edit listing / Resubmit rejected listing
    @require_auth
    @can_publish
    def update(opportunity_id):
        data = body()
        return jsonify(opportunity_service.update(opportunity_id, data.pop("type", None), data, g.user))

    @bp.post("/opportunities/<int:opportunity_id>/close")  # Close listing
    @require_auth
    @can_publish
    def close(opportunity_id):
        return jsonify(opportunity_service.close(opportunity_id, g.user))

    @bp.delete("/opportunities/<int:opportunity_id>")  # Delete listing
    @require_auth
    @can_publish
    def delete(opportunity_id):
        opportunity_service.delete(opportunity_id, g.user)
        return "", 204                   # 204 = done, nothing to send back

    @bp.get("/opportunities/<int:opportunity_id>/applicants")  # View applicants
    @require_auth
    @can_publish
    def applicants(opportunity_id):
        return jsonify(application_service.list_applicants(opportunity_id, g.user))

    @bp.post("/opportunities/<int:opportunity_id>/validate")  # Validate listing
    @require_auth
    @admin_only
    def validate(opportunity_id):
        return jsonify(opportunity_service.validate(opportunity_id, g.user, body().get("comment")))

    @bp.post("/opportunities/<int:opportunity_id>/reject")  # Reject listing (comment required)
    @require_auth
    @admin_only
    def reject(opportunity_id):
        return jsonify(opportunity_service.reject(opportunity_id, g.user, body().get("comment")))

    return bp
