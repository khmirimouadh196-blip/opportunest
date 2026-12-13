# auth_controller.py – presentation layer of the API: Register, Request club account, Log in, Manage profile.
# A Blueprint is a group of routes; app.py registers it under /api.

from flask import Blueprint, g, jsonify

from controllers.helpers import body
from middleware.auth import require_auth


def create_auth_controller(auth_service):  # app.py calls this function and gives the service
    bp = Blueprint("auth", __name__)

    @bp.post("/auth/register")           # POST /api/auth/register (role STUDENT or CLUB_MEMBER)
    def register():
        return jsonify(auth_service.register(body())), 201  # 201 = created

    @bp.post("/auth/login")              # POST /api/auth/login
    def login():
        data = body()
        return jsonify(auth_service.login(data.get("email"), data.get("password")))

    @bp.get("/users/me")                 # GET /api/users/me (logged in only)
    @require_auth
    def get_profile():
        return jsonify(auth_service.get_profile(g.user["id"]))

    @bp.put("/users/me")                 # PUT /api/users/me (logged in only)
    @require_auth
    def update_profile():
        return jsonify(auth_service.update_profile(g.user["id"], body()))

    return bp
