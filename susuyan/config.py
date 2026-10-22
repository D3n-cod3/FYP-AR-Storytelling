"""Settings for the Susuyan app.

Config is used when running the website; TestConfig is used by the automated tests.
Secret settings (the Supabase database address and password) are read from a `.env` file in
the project folder, which is never committed to git. See `.env.example`.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
INSTANCE_DIR = BASE_DIR / "instance"
LOCAL_SQLITE_URL = f"sqlite:///{INSTANCE_DIR / 'susuyan.db'}"

load_dotenv(BASE_DIR / ".env")


def normalise_database_url(url):
    """Supabase shows 'postgresql://...'; SQLAlchemy needs to be told to use the psycopg driver."""
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url


class Config:
    # Change SECRET_KEY (set SUSUYAN_SECRET_KEY in .env) before publishing online.
    SECRET_KEY = os.environ.get("SUSUYAN_SECRET_KEY", "dev-only-change-me")
    # SUSUYAN_DATABASE_URL = Supabase connection string; without it, the local SQLite file is used.
    SQLALCHEMY_DATABASE_URI = normalise_database_url(os.environ.get("SUSUYAN_DATABASE_URL", LOCAL_SQLITE_URL))
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}  # reconnect after Supabase drops idle connections
    CONTENT_DIR = BASE_DIR / "content"
    UPLOAD_FOLDER = INSTANCE_DIR / "uploads"
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB per upload (narration audio)
    TESTING = False


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite://"  # in-memory database: tests never touch real data
    WTF_CSRF_ENABLED = False
    SECRET_KEY = "test"
