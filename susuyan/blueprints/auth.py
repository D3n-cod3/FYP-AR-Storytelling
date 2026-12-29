"""Module 1: registration, login, logout and profile."""
from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required, login_user, logout_user

from ..extensions import db
from ..forms import AVATARS, LoginForm, ProfileForm, PupilRegisterForm, TeacherRegisterForm
from ..models import SchoolClass, User, utcnow
from ..services.codes import normalise_join_code
from ..services.visit_words import forget_visit_words

bp = Blueprint("auth", __name__)


def home_url_for(user):
    """Where each kind of user goes after logging in."""
    return url_for("main.teacher_home") if user.is_teacher else url_for("main.pupil_home")


@bp.route("/register/teacher", methods=["GET", "POST"])
def register_teacher():
    """Sign-up page for teachers. GET shows the form; POST checks it and creates the account."""
    form = TeacherRegisterForm()
    if form.validate_on_submit():
        user = User(
            role="teacher",
            display_name=form.display_name.data.strip(),
            # Stored in lower case so "Cikgu" and "cikgu" count as the same username.
            username=form.username.data.strip().lower(),
            email=form.email.data.strip().lower(),
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        login_user(user)  # log them straight in after signing up
        flash("Welcome! Start by creating a class for your pupils.", "success")
        return redirect(url_for("classes.list_classes"))
    return render_template("auth/register_teacher.html", form=form)


@bp.route("/register/pupil", methods=["GET", "POST"])
def register_pupil():
    """Sign-up page for pupils, who join their teacher's class with its join code."""
    form = PupilRegisterForm()
    if form.validate_on_submit():
        school_class = SchoolClass.query.filter_by(join_code=normalise_join_code(form.join_code.data)).first()
        if school_class is None:
            # Shown under the join code box, like the form's other error messages.
            form.join_code.errors.append("Class code not found. Ask your teacher for the code.")
        else:
            user = User(
                role="pupil",
                display_name=form.display_name.data.strip(),
                username=form.username.data.strip().lower(),
                class_id=school_class.id,
                # Nothing is recorded about the pupil until their teacher confirms parental consent.
                consent_status="pending",
            )
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash(f"Welcome to Susuyan, {user.display_name}!", "success")
            return redirect(url_for("main.pupil_home"))
    return render_template("auth/register_pupil.html", form=form)


@bp.route("/login", methods=["GET", "POST"])
def login():
    """Log in with username and password, then go to the right home page."""
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data.strip().lower()).first()
        if user and user.check_password(form.password.data):
            if user.is_teacher or user.can_be_tracked:  # nothing is recorded before consent
                user.last_active_at = utcnow()
                db.session.commit()
            login_user(user)
            return redirect(home_url_for(user))
        # The same message whether the username or the password was wrong, so nobody can find out
        # which usernames exist by trying them.
        flash("Wrong username or password.", "error")
    return render_template("auth/login.html", form=form)


# POST only (a button in a form), so another website can't log you out with a simple link.
@bp.route("/logout", methods=["POST"])
def logout():
    logout_user()
    forget_visit_words()
    flash("You have logged out. See you again!", "success")
    return redirect(url_for("main.landing"))


@bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    """Change your name, picture or password."""
    form = ProfileForm(obj=current_user)  # obj= fills the form with the user's current values
    if form.validate_on_submit():
        current_user.display_name = form.display_name.data.strip()
        if form.avatar.data in AVATARS:  # only accept one of our own pictures
            current_user.avatar = form.avatar.data
        if form.new_password.data:
            # Ask for the current password first, so someone using a computer left logged in
            # can't lock the owner out.
            if not current_user.check_password(form.current_password.data or ""):
                form.current_password.errors.append("Your current password is not correct.")
                return render_template("auth/profile.html", form=form, avatars=AVATARS)
            current_user.set_password(form.new_password.data)
        db.session.commit()
        flash("Profile saved.", "success")
        # Redirect after saving (Post/Redirect/Get), so refreshing the page doesn't post the form again.
        return redirect(url_for("auth.profile"))
    return render_template("auth/profile.html", form=form, avatars=AVATARS)
