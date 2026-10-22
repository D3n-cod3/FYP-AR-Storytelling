"""Settings for the Susuyan app.

Config is used when running the website; TestConfig is used by the automated tests.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
INSTANCE_DIR = BASE_DIR / "instance"


class Config:
    # Change SECRET_KEY (set the SUSUYAN_SECRET_KEY environment variable) before publishing online.
    SECRET_KEY = os.environ.get("SUSUYAN_SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "SUSUYAN_DATABASE_URL", f"sqlite:///{INSTANCE_DIR / 'susuyan.db'}"
    )
    CONTENT_DIR = BASE_DIR / "content"
    UPLOAD_FOLDER = INSTANCE_DIR / "uploads"
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB per upload (narration audio)
    TESTING = False


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite://"  # in-memory database
    WTF_CSRF_ENABLED = False
    SECRET_KEY = "test"
