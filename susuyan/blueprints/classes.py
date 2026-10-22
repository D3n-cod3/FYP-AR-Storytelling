"""Module 1: teachers manage classes, parental consent, passwords and pupil data."""
from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user
from markupsafe import Markup, escape

from ..decorators import role_required
from ..extensions import db
from ..forms import ClassForm
from ..models import SchoolClass, User
from ..services.codes import generate_join_code, generate_temp_password

bp = Blueprint("classes", __name__, url_prefix="/classes")


def own_class_or_404(class_id):
    """A teacher may only see their own classes; anything else looks like it doesn't exist."""
    school_class = db.session.get(SchoolClass, class_id)
    if school_class is None or school_class.teacher_id != current_user.id:
        abort(404)
    return school_class


def own_pupil_or_404(school_class, pupil_id):
    pupil = db.session.get(User, pupil_id)
    if pupil is None or pupil.class_id != school_class.id:
        abort(404)
    return pupil


@bp.route("", methods=["GET", "POST"])
@role_required("teacher")
def list_classes():
    form = ClassForm()
    if form.validate_on_submit():
        school_class = SchoolClass(name=form.name.data.strip(), join_code=generate_join_code(),
                                   teacher_id=current_user.id)
        db.session.add(school_class)
        db.session.commit()
        flash(f"Class created. Pupils join with the code {school_class.join_code}.", "success")
        return redirect(url_for("classes.detail", class_id=school_class.id))
    classes = SchoolClass.query.filter_by(teacher_id=current_user.id).order_by(SchoolClass.name).all()
    return render_template("classes/list.html", form=form, classes=classes)


@bp.route("/<int:class_id>")
@role_required("teacher")
def detail(class_id):
    school_class = own_class_or_404(class_id)
    return render_template("classes/detail.html", school_class=school_class)


@bp.route("/<int:class_id>/pupils/<int:pupil_id>/consent", methods=["POST"])
@role_required("teacher")
def confirm_consent(class_id, pupil_id):
    pupil = own_pupil_or_404(own_class_or_404(class_id), pupil_id)
    pupil.consent_status = "confirmed"
    db.session.commit()
    flash(f"Consent recorded for {pupil.display_name}. Their progress will now be saved.", "success")
    return redirect(url_for("classes.detail", class_id=class_id))


@bp.route("/<int:class_id>/pupils/<int:pupil_id>/reset-password", methods=["POST"])
@role_required("teacher")
def reset_password(class_id, pupil_id):
    pupil = own_pupil_or_404(own_class_or_404(class_id), pupil_id)
    new_password = generate_temp_password()
    pupil.set_password(new_password)
    db.session.commit()
    flash(Markup(f"New password for {escape(pupil.display_name)}: <strong>{new_password}</strong>"), "success")
    return redirect(url_for("classes.detail", class_id=class_id))


@bp.route("/<int:class_id>/pupils/<int:pupil_id>/delete", methods=["POST"])
@role_required("teacher")
def delete_pupil(class_id, pupil_id):
    pupil = own_pupil_or_404(own_class_or_404(class_id), pupil_id)
    name = pupil.display_name
    db.session.delete(pupil)
    db.session.commit()
    flash(f"{name} and all their data have been deleted.", "success")
    return redirect(url_for("classes.detail", class_id=class_id))


@bp.route("/<int:class_id>/delete", methods=["POST"])
@role_required("teacher")
def delete_class(class_id):
    school_class = own_class_or_404(class_id)
    for pupil in list(school_class.pupils):
        db.session.delete(pupil)
    db.session.delete(school_class)
    db.session.commit()
    flash("The class, its pupils and all their data have been deleted.", "success")
    return redirect(url_for("classes.list_classes"))
