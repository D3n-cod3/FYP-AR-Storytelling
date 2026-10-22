"""Flask extensions, created here and attached to the app in create_app()."""
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect

# Each request has its own session, so objects need not be re-read from the database after every
# commit. Re-reading costs a round trip to Supabase per object, which made pages very slow.
db = SQLAlchemy(session_options={"expire_on_commit": False})
login_manager = LoginManager()
csrf = CSRFProtect()

login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in first."
