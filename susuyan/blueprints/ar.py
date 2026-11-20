"""Module 7: the AR storybook.

The pupil scans the printed Susuyan AR card with a phone camera and reads the story as a 3D book
on top of it. The camera work happens entirely in the browser (static/ar/js/); this file only
serves the pages and, later, a small JSON API built on the same rules as the website reader.
"""
from flask import Blueprint, render_template
from flask_login import login_required

bp = Blueprint("ar", __name__)


@bp.route("/ar")
@login_required
def index():
    """The camera page. Always reachable (for testing), even while the AR buttons are switched off."""
    return render_template("ar/index.html")


@bp.route("/ar/card")
@login_required
def card():
    """The printable Susuyan AR card that the camera looks for."""
    return render_template("ar/card.html")
