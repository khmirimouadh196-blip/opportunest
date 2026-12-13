# notification_controller.py – presentation layer of the API for notifications.

from flask import Blueprint, g, jsonify

from middleware.auth import require_auth


def create_notification_controller(notification_service):
    bp = Blueprint("notifications", __name__)

    @bp.get("/notifications")            # the caller's notifications
    @require_auth
    def list_notifications():
        return jsonify(notification_service.list(g.user["id"]))

    @bp.post("/notifications/read")      # marks them all as read
    @require_auth
    def mark_read():
        notification_service.mark_all_read(g.user["id"])
        return "", 204

    return bp
