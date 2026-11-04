"""Route decorators for role-based access control (Module 1)."""
from functools import wraps

from flask import abort
from flask_login import current_user, login_required


def role_required(*roles):
    """Allow only logged-in users whose role is one of `roles`; others get 403 Forbidden.

    Used like this above a route:

        @bp.route("/dashboard/<int:class_id>")
        @role_required("teacher")
        def index(class_id): ...
    """

    def decorator(view):
        @wraps(view)  # keep the view's name, so url_for() still finds it
        @login_required  # logged-out visitors are sent to the login page first
        def wrapped(*args, **kwargs):
            if current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)

        return wrapped

    return decorator
