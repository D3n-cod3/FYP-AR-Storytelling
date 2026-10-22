"""Landing page and the pupil / teacher home pages."""
from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user

from ..decorators import role_required
from ..models import SchoolClass
from ..services.badges import journey_summary

bp = Blueprint("main", __name__)


@bp.route("/")
def landing():
    if current_user.is_authenticated:
        return redirect(url_for("main.teacher_home" if current_user.is_teacher else "main.pupil_home"))
    return render_template("main/landing.html")


@bp.route("/home")
@role_required("pupil")
def pupil_home():
    return render_template("main/home.html", summary=journey_summary(current_user))


@bp.route("/teacher")
@role_required("teacher")
def teacher_home():
    first = SchoolClass.query.filter_by(teacher_id=current_user.id).order_by(SchoolClass.name).first()
    if first is None:
        return redirect(url_for("classes.list_classes"))
    return redirect(url_for("dashboard.index", class_id=first.id))
