"""Flask extensions, created here and attached to the app in create_app().

They live in their own file so every other module can import them (`from .extensions import db`)
without importing the whole app, which would cause a circular import.
"""
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect

# Each request has its own session, so objects need not be re-read from the database after every
# commit. Re-reading costs a round trip to Supabase per object, which made pages very slow.
db = SQLAlchemy(session_options={"expire_on_commit": False})
login_manager = LoginManager()  # remembers who is logged in, using a signed session cookie
csrf = CSRFProtect()  # every form must carry a secret token, so other websites can't submit forms for you

# Where to send someone who opens a login-only page while logged out, and what to tell them.
login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in first."
