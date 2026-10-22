"""Landing page and the pupil / teacher home pages."""
from flask import Blueprint, render_template

bp = Blueprint("main", __name__)


@bp.route("/")
def landing():
    return render_template("main/landing.html")
