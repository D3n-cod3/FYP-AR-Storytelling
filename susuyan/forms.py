"""Web forms for Module 1 (validated on the server by Flask-WTF).

Each class describes one form: its fields and the rules each field must pass. In a route,
`form.validate_on_submit()` is True only when the form was posted, the CSRF token is right,
and every rule passed; otherwise the page is shown again with the error messages.
"""
from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, RadioField, StringField
from wtforms.validators import (
    DataRequired, Email, EqualTo, Length, Optional, Regexp, ValidationError,
)

from .models import User

AVATARS = [f"a{i}" for i in range(1, 7)]  # a1 ... a6, the profile pictures in static/img/avatars

# Shared by both sign-up forms, so pupils and teachers follow the same username rules.
USERNAME_RULES = [
    DataRequired(),
    Length(min=3, max=20),
    Regexp(r"^[A-Za-z0-9_]+$", message="Use only letters, numbers and _"),
]


class _UniqueUsername:
    """Validator: fail if someone already has this username (usernames are stored in lower case)."""

    def __call__(self, form, field):
        if User.query.filter_by(username=field.data.strip().lower()).first():
            raise ValidationError("That username is already taken. Try another one.")


class TeacherRegisterForm(FlaskForm):
    display_name = StringField("Your name", validators=[DataRequired(), Length(max=60)])
    username = StringField("Username", validators=USERNAME_RULES + [_UniqueUsername()])
    # check_deliverability=False: don't look the domain up online (it also lets test addresses work).
    email = StringField("Email", validators=[DataRequired(), Email(check_deliverability=False), Length(max=120)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8)])
    confirm = PasswordField("Type the password again", validators=[EqualTo("password", "Passwords do not match")])

    def validate_email(self, field):
        # WTForms runs any method named validate_<field> automatically, after the field's own rules.
        if User.query.filter_by(email=field.data.strip().lower()).first():
            raise ValidationError("An account with this email already exists.")


class PupilRegisterForm(FlaskForm):
    """Pupils give no email or surname: only a nickname, to keep personal data to a minimum."""
    display_name = StringField("Your first name or nickname", validators=[DataRequired(), Length(max=30)])
    username = StringField("Choose a username", validators=USERNAME_RULES + [_UniqueUsername()])
    password = PasswordField("Choose a password", validators=[DataRequired(), Length(min=8)])
    confirm = PasswordField("Type it again", validators=[EqualTo("password", "Passwords do not match")])
    join_code = StringField("Class code from your teacher", validators=[DataRequired()])
    # The child's own agreement (assent); the parent's consent is confirmed by the teacher later.
    assent = BooleanField(
        "I agree to try Susuyan and share what I think.",
        validators=[DataRequired(message="Please tick the box to continue.")],
    )


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])


class ProfileForm(FlaskForm):
    display_name = StringField("Name", validators=[DataRequired(), Length(max=60)])
    avatar = RadioField("Picture", choices=[(a, a) for a in AVATARS], default="a1")
    # Both optional: the password only changes if a new one is typed (and the current one is right).
    current_password = PasswordField("Current password", validators=[Optional()])
    new_password = PasswordField("New password", validators=[Optional(), Length(min=8)])


class ClassForm(FlaskForm):
    name = StringField("Class name", validators=[DataRequired(), Length(max=60)])
