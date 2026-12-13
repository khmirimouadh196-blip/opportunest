# app.py – the entry point of the backend (started with: python app.py).
# It builds the layers (repositories → services → controllers), connects the observers,
# serves the frontend pages and starts the web server.

import os
import sys
from datetime import date, datetime
from decimal import Decimal

import pymysql
from flask import Flask, jsonify, request, send_from_directory
from flask.json.provider import DefaultJSONProvider
from werkzeug.exceptions import HTTPException

import config
# ---------- Presentation layer: the REST API (Flask Blueprints) ----------
from controllers.admin_controller import create_admin_controller
from controllers.application_controller import create_application_controller
from controllers.auth_controller import create_auth_controller
from controllers.bookmark_controller import create_bookmark_controller
from controllers.cv_controller import create_cv_controller
from controllers.notification_controller import create_notification_controller
from controllers.opportunity_controller import create_opportunity_controller
# ---------- Observers (Observer pattern) ----------
from observers.email_notifier import EmailNotifier
from observers.in_app_notifier import InAppNotifier
# ---------- Persistence layer: classes that run SQL ----------
from repositories.application_repository import ApplicationRepository
from repositories.bookmark_repository import BookmarkRepository
from repositories.cv_repository import CvRepository
from repositories.listing_report_repository import ListingReportRepository
from repositories.notification_repository import NotificationRepository
from repositories.opportunity_repository import OpportunityRepository
from repositories.review_decision_repository import ReviewDecisionRepository
from repositories.user_repository import UserRepository
# ---------- Business layer: classes with the rules of the app ----------
from services.admin_service import AdminService
from services.application_service import ApplicationService
from services.auth_service import AuthService
from services.bookmark_service import BookmarkService
from services.cv_service import CvService
from services.notification_service import NotificationService
from services.opportunity_service import OpportunityService
from utils.app_error import AppError

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BACKEND_DIR, "..", "frontend")


class JsonProvider(DefaultJSONProvider):  # how dates and decimals from MySQL are sent to the browser
    sort_keys = False                    # keep the columns in the order of the SQL

    @staticmethod
    def default(o):
        if isinstance(o, datetime):
            return o.strftime("%Y-%m-%d %H:%M:%S")  # e.g. '2026-12-13 11:58:46'
        if isinstance(o, date):
            return o.isoformat()         # e.g. '2026-12-20'
        if isinstance(o, Decimal):
            return float(o)              # e.g. 12000.0
        return DefaultJSONProvider.default(o)


def create_app():
    # Create one object of each repository (they all share the Database Singleton)
    user_repo = UserRepository()
    cv_repo = CvRepository()
    opportunity_repo = OpportunityRepository()
    review_repo = ReviewDecisionRepository()
    report_repo = ListingReportRepository()
    bookmark_repo = BookmarkRepository()
    application_repo = ApplicationRepository()
    notification_repo = NotificationRepository()

    # Create the services and give each one the repositories it needs (dependency injection)
    auth_service = AuthService(user_repo, cv_repo)
    cv_service = CvService(cv_repo, application_repo, os.path.join(BACKEND_DIR, "uploads", "cvs"))
    opportunity_service = OpportunityService(opportunity_repo, review_repo)
    bookmark_service = BookmarkService(bookmark_repo, opportunity_repo)
    application_service = ApplicationService(application_repo, opportunity_repo, user_repo)
    admin_service = AdminService(user_repo, report_repo, opportunity_service)
    notification_service = NotificationService(notification_repo)

    # Observer pattern: subscribe (attach) the same two observers to both subjects
    in_app = InAppNotifier(notification_repo)  # observer 1: in-app notification (bell)
    email = EmailNotifier()                    # observer 2: email (Email Service, simulated)
    for subject in (application_service, opportunity_service):
        subject.attach(in_app)
        subject.attach(email)

    app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")  # serves frontend/ at http://localhost:3000/
    app.json = JsonProvider(app)
    app.config["MAX_CONTENT_LENGTH"] = config.MAX_UPLOAD_MB * 1024 * 1024  # biggest request accepted

    # REST API: every route of each controller starts with /api
    for blueprint in (create_auth_controller(auth_service),
                      create_cv_controller(cv_service),
                      create_opportunity_controller(opportunity_service, application_service),
                      create_bookmark_controller(bookmark_service),
                      create_application_controller(application_service),
                      create_admin_controller(admin_service),
                      create_notification_controller(notification_service)):
        app.register_blueprint(blueprint, url_prefix="/api")

    @app.get("/")                        # http://localhost:3000/ → frontend/index.html
    def home():
        return send_from_directory(FRONTEND_DIR, "index.html")

    # ---------- Error handlers: every error becomes a JSON {error: "..."} ----------
    @app.errorhandler(AppError)          # our errors (400, 401, 403, 404) keep their status and message
    def app_error(err):
        return jsonify(error=err.message), err.status

    @app.errorhandler(HTTPException)     # errors made by Flask itself (unknown address, file too big...)
    def http_error(err):
        if request.path.startswith("/api"):
            if err.code in (404, 405):
                return jsonify(error="Unknown API route"), 404
            if err.code == 413:
                return jsonify(error="The file is too big"), 413
            return jsonify(error=err.description), err.code
        return err                       # pages: keep Flask's normal answer

    @app.errorhandler(pymysql.err.OperationalError)  # MySQL is not started (or the password is wrong)
    def mysql_error(err):
        print(err, flush=True)
        return jsonify(error="Cannot reach MySQL. Start MySQL in the XAMPP Control Panel."), 500

    @app.errorhandler(Exception)         # unexpected error: print it in the terminal to debug
    def unexpected_error(err):
        app.logger.exception(err)
        return jsonify(error="Something went wrong on the server"), 500

    return app


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")  # the Windows terminal cannot show every character: never crash on one
    print(f"OpportuNest is running: open http://localhost:{config.PORT} in your browser", flush=True)
    create_app().run(host="localhost", port=config.PORT, debug=False)  # Ctrl + C stops the server
