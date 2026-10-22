"""Susuyan: Educational Support Web-Based Storytelling System.

create_app() builds the Flask application and plugs in one blueprint per module.
"""
import random
import sqlite3
from pathlib import Path

from flask import Flask, send_from_directory
from sqlalchemy import event
from sqlalchemy.engine import Engine

from .config import Config
from .extensions import csrf, db, login_manager


@event.listens_for(Engine, "connect")
def _sqlite_foreign_keys(dbapi_connection, _record):
    # SQLite ignores foreign keys unless this is switched on for every connection (PostgreSQL always checks them).
    if not isinstance(dbapi_connection, sqlite3.Connection):
        return
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    if not app.config["TESTING"]:
        app.config["UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from . import models

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(models.User, int(user_id))

    from .blueprints import auth, classes, dashboard, encyclopedia, feedback, main, narration, quizzes, stories

    for blueprint in (main.bp, auth.bp, classes.bp, stories.bp, encyclopedia.bp, quizzes.bp, dashboard.bp,
                      narration.bp, feedback.bp):
        app.register_blueprint(blueprint)

    @app.template_filter("shuffle_for")
    def shuffle_for(items, seed):
        """Shuffle quiz choices, the same way every time for the same question."""
        items = list(items)
        random.Random(seed).shuffle(items)
        return items

    @app.route("/content/<path:filename>")
    def content_file(filename):
        # Story pictures live in content/images, separate from the code.
        return send_from_directory(Path(app.config["CONTENT_DIR"]) / "images", filename)

    from .cli import register_cli

    register_cli(app)

    with app.app_context():
        db.create_all()

    return app
