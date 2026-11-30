import json
import logging
import os
import sys
import time

from flask import Flask, jsonify, redirect, request, url_for
from flask_login import LoginManager
from sqlalchemy.exc import OperationalError

from .metrics import init_metrics
from .models import User, db

login_manager = LoginManager()


class JsonFormatter(logging.Formatter):
    """One JSON object per line -> easy to parse by Fluentd / Elasticsearch."""

    def format(self, record):
        payload = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload)


def _configure_logging(app):
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    app.logger.handlers = [handler]
    app.logger.setLevel(os.getenv("LOG_LEVEL", "INFO").upper())
    app.logger.propagate = False


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-only-change-me"),
        SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", "sqlite:///taskflow.db"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SQLALCHEMY_ENGINE_OPTIONS={"pool_pre_ping": True},
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if config:
        app.config.update(config)

    _configure_logging(app)
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "web.login"
    init_metrics(app)

    from .routes import api, web

    app.register_blueprint(web)
    app.register_blueprint(api)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    @login_manager.unauthorized_handler
    def unauthorized():
        if request.path.startswith("/api/"):
            return jsonify(error="authentication required"), 401
        return redirect(url_for("web.login"))

    @app.errorhandler(404)
    def not_found(_e):
        if request.path.startswith("/api/"):
            return jsonify(error="not found"), 404
        return "Page not found", 404

    @app.errorhandler(500)
    def server_error(e):
        app.logger.error("unhandled error: %s", e, exc_info=True)
        if request.path.startswith("/api/"):
            return jsonify(error="internal server error"), 500
        return "Something went wrong", 500

    with app.app_context():
        for attempt in range(30):  # wait for the database container to come up
            try:
                db.create_all()
                break
            except OperationalError:
                app.logger.warning("database not ready (attempt %s)", attempt + 1)
                time.sleep(2)
        else:
            raise RuntimeError("database unavailable")

    app.logger.info("TaskFlow started")
    return app
