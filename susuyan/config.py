"""Settings for the Susuyan app.

Config is used when running the website; TestConfig is used by the automated tests.
Secret settings (the Supabase database address and password) are read from a `.env` file in
the project folder, which is never committed to git. See `.env.example`.
"""
import os
from pathlib import Path
from urllib.parse import quote

from dotenv import load_dotenv
from sqlalchemy.pool import NullPool

BASE_DIR = Path(__file__).resolve().parent.parent  # the project folder (one level above susuyan/)
INSTANCE_DIR = BASE_DIR / "instance"  # local files that aren't code, e.g. the SQLite database
LOCAL_SQLITE_URL = f"sqlite:///{INSTANCE_DIR / 'susuyan.db'}"

# Copy the settings in .env into os.environ (settings already set, e.g. on Vercel, are not replaced).
load_dotenv(BASE_DIR / ".env")


def normalise_database_url(url, password=""):
    """Supabase shows 'postgresql://...'; SQLAlchemy needs to be told to use the psycopg driver.

    If a separate password is given, it replaces the [YOUR-PASSWORD] placeholder, URL-encoded so
    symbols such as @ or # in the password can't break the address.
    """
    if password:
        url = url.replace("[YOUR-PASSWORD]", quote(password, safe=""))
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url  # e.g. a sqlite:/// address, which needs no change


ON_VERCEL = bool(os.environ.get("VERCEL"))  # Vercel sets this on its servers
DEV_SECRET_KEY = "dev-only-change-me"


class Config:
    # SECRET_KEY signs the login cookie; anyone who knows it could pretend to be any user.
    # Change SECRET_KEY (set SUSUYAN_SECRET_KEY in .env) before publishing online.
    SECRET_KEY = os.environ.get("SUSUYAN_SECRET_KEY", DEV_SECRET_KEY)
    if ON_VERCEL and SECRET_KEY == DEV_SECRET_KEY:
        raise RuntimeError("Set SUSUYAN_SECRET_KEY in the Vercel project's environment variables.")
    # SUSUYAN_DATABASE_URL = Supabase connection string; without it, the local SQLite file is used.
    SQLALCHEMY_DATABASE_URI = normalise_database_url(
        os.environ.get("SUSUYAN_DATABASE_URL", LOCAL_SQLITE_URL), os.environ.get("SUSUYAN_DB_PASSWORD", ""))
    if ON_VERCEL:
        # Vercel uses Supabase's transaction pooler (port 6543): it hands out a connection per
        # transaction, so don't hold connections open or keep prepared statements on them.
        SQLALCHEMY_ENGINE_OPTIONS = {"poolclass": NullPool, "connect_args": {"prepare_threshold": None}}
    else:
        SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}  # reconnect after Supabase drops idle connections
    CONTENT_DIR = BASE_DIR / "content"  # stories, terms and quizzes as JSON, plus their pictures
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB per upload (narration audio)
    # The CSRF token lasts as long as the login, instead of 1 hour, so a page left open (for example the
    # AR storybook before a demo) can still send answers.
    WTF_CSRF_TIME_LIMIT = None
    # Shows the AR buttons (Module 7). Off until AR is finished; the /ar page itself always works.
    AR_ENABLED = os.environ.get("SUSUYAN_AR_ENABLED") == "1"
    TESTING = False


class TestConfig(Config):
    """Settings for pytest: same as Config, but safe and fast for automated tests."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite://"  # in-memory database: tests never touch real data
    WTF_CSRF_ENABLED = False  # tests post forms directly, without fetching a CSRF token first
    SECRET_KEY = "test"
