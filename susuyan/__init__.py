"""Susuyan: Educational Support Web-Based Storytelling System.

create_app() builds the Flask application and plugs in one blueprint per module.

This is the "application factory" pattern: instead of one global app, a function builds it.
That lets the tests build a separate app with a throwaway in-memory database (TestConfig),
while the real site uses Config (Supabase or the local SQLite file).
"""
import hashlib
import random
import sqlite3
from pathlib import Path

from flask import Flask, send_from_directory
from sqlalchemy import event
from sqlalchemy.engine import Engine
from werkzeug.utils import safe_join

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


def send_file_fresh(folder, filename):
    """Send a file with an ETag (its "version") made from what's inside it.

    Browsers keep a copy and ask whether the ETag changed. Flask's usual ETag uses the file's date and
    size, but Vercel gives every file the same date, so an edit that kept the size was never noticed.
    """
    # safe_join and send_from_directory refuse paths like "../", so files outside the folder can't be read.
    path = safe_join(str(folder), filename)
    etag = True
    if path and Path(path).is_file():
        etag = hashlib.sha256(Path(path).read_bytes()).hexdigest()[:32]
    return send_from_directory(folder, filename, etag=etag)


def create_app(config_class=Config):
    """Build and return the Flask app, configured with `config_class`."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Connect the shared extensions (database, login, CSRF protection) to this app.
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Imported here, not at the top, so the tables are registered after `db` is set up.
    from . import models

    @login_manager.user_loader
    def load_user(user_id):
        # Flask-Login keeps only the user's id in the session cookie; this turns it back into a User.
        return db.session.get(models.User, int(user_id))

    from .blueprints import ar, auth, classes, dashboard, encyclopedia, feedback, main, narration, quizzes, stories

    # Each blueprint is one group of pages (roughly one per module), kept in its own file.
    for blueprint in (main.bp, auth.bp, classes.bp, stories.bp, encyclopedia.bp, quizzes.bp, dashboard.bp,
                      narration.bp, feedback.bp, ar.bp):
        app.register_blueprint(blueprint)

    @app.context_processor
    def ar_switch():
        # Every template can check `ar_enabled` to decide whether to show the AR buttons.
        return {"ar_enabled": app.config["AR_ENABLED"]}

    @app.template_filter("shuffle_for")
    def shuffle_for(items, seed):
        """Shuffle quiz choices, the same way every time for the same question."""
        # Seeding with the question id means the order doesn't jump around if the page reloads.
        items = list(items)
        random.Random(seed).shuffle(items)
        return items

    @app.route("/content/<path:filename>")
    def content_file(filename):
        # Story pictures live in content/images, separate from the code.
        return send_file_fresh(Path(app.config["CONTENT_DIR"]) / "images", filename)

    # Flask's own /static/ files are sent the same way.
    app.view_functions["static"] = lambda filename: send_file_fresh(app.static_folder, filename)

    from .cli import register_cli

    register_cli(app)

    # Create any tables that don't exist yet (existing tables and their data are left alone).
    with app.app_context():
        db.create_all()
        if db.engine.dialect.name == "sqlite":
            models.add_missing_columns(db.engine)

    return app
