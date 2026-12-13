# bookmark_controller.py – presentation layer of the API for bookmarks (students only).

from flask import Blueprint, g, jsonify

from controllers.helpers import body, to_int
from middleware.auth import require_auth, require_role


def create_bookmark_controller(bookmark_service):
    bp = Blueprint("bookmarks", __name__)

    @bp.get("/bookmarks")                # View saved opportunities
    @require_auth
    @require_role("STUDENT")
    def list_bookmarks():
        return jsonify(bookmark_service.list(g.user["id"]))

    @bp.post("/bookmarks")               # POST {opportunityId} (Bookmark opportunity)
    @require_auth
    @require_role("STUDENT")
    def add():
        opportunity_id = to_int(body().get("opportunityId"), "opportunityId")
        return jsonify(bookmark_service.add(g.user["id"], opportunity_id)), 201

    @bp.delete("/bookmarks/<int:opportunity_id>")  # Remove bookmark
    @require_auth
    @require_role("STUDENT")
    def remove(opportunity_id):
        bookmark_service.remove(g.user["id"], opportunity_id)
        return "", 204

    return bp
