"""Landing page and the pupil / teacher home pages."""
from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user

from ..decorators import role_required
from ..models import SchoolClass
from ..services.badges import journey_summary
from ..services.visit_words import is_visiting, visit_word_ids

# A blueprint is a group of related pages; it's registered with the app in susuyan/__init__.py.
bp = Blueprint("main", __name__)


@bp.route("/")
def landing():
    """The welcome page. Logged-in users skip it and go straight to their own home page."""
    if current_user.is_authenticated:
        return redirect(url_for("main.teacher_home" if current_user.is_teacher else "main.pupil_home"))
    return render_template("main/landing.html")


@bp.route("/home")
@role_required("pupil")
def pupil_home():
    """The pupil's "My Journey" page: stories, stars, collected words, badges and quizzes to do."""
    summary = journey_summary(current_user)
    if is_visiting(current_user):  # waiting for consent: show the same word count as the Words page
        summary["terms_collected"] = len(visit_word_ids(current_user))
    return render_template("main/home.html", summary=summary)


@bp.route("/teacher")
@role_required("teacher")
def teacher_home():
    """Teachers land on the dashboard of their first class, or on the class list if they have none yet."""
    first = SchoolClass.query.filter_by(teacher_id=current_user.id).order_by(SchoolClass.name).first()
    if first is None:
        return redirect(url_for("classes.list_classes"))
    return redirect(url_for("dashboard.index", class_id=first.id))
