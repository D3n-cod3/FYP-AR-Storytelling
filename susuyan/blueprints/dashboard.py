"""Module 6: teacher analytics dashboard, individual and quiz reports, CSV export."""
from flask import Blueprint, Response, abort, render_template, request
from flask_login import current_user
from sqlalchemy.orm import contains_eager, joinedload

from ..decorators import role_required
from ..extensions import db
from ..models import CollectedTerm, Quiz, QuizAssignment, QuizAttempt, SchoolClass, User
from ..services.badges import journey_summary
from ..services.reports import ClassData, chart_data, class_summary, pupil_rows, quiz_report, to_csv
from .classes import own_class_or_404

bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


def wants_anonymised():
    """CSV exports hide names unless the teacher explicitly asks for them (?anonymise=0)."""
    return request.args.get("anonymise", "1") != "0"


def csv_response(text, filename):
    """Send CSV text as a file download (the Content-Disposition header makes the browser save it)."""
    return Response(text, mimetype="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})


def assigned_quiz_or_404(school_class, quiz_id):
    """A quiz assigned to this class, or a 404 page."""
    quiz = db.session.get(Quiz, quiz_id)
    if quiz is None or not QuizAssignment.query.filter_by(quiz_id=quiz_id, class_id=school_class.id).first():
        abort(404)
    return quiz


@bp.route("/<int:class_id>")
@role_required("teacher")
def index(class_id):
    """The class dashboard: headline numbers, four charts and a table of pupils."""
    school_class = own_class_or_404(class_id)
    # All the teacher's classes, for the "switch class" menu.
    classes = SchoolClass.query.filter_by(teacher_id=current_user.id).order_by(SchoolClass.name).all()
    quizzes = (Quiz.query.join(QuizAssignment, QuizAssignment.quiz_id == Quiz.id)
               .filter(QuizAssignment.class_id == school_class.id).all())
    data = ClassData(school_class)  # loaded once, shared by the summary, charts and table
    return render_template(
        "dashboard/index.html", school_class=school_class, classes=classes, quizzes=quizzes,
        summary=class_summary(school_class, data), charts=chart_data(school_class, data),
        rows=pupil_rows(school_class, anonymise=False, data=data),
    )


@bp.route("/<int:class_id>/pupil/<int:pupil_id>")
@role_required("teacher")
def pupil(class_id, pupil_id):
    """One pupil's report: reading, quiz attempts and collected words."""
    school_class = own_class_or_404(class_id)
    pupil = db.session.get(User, pupil_id)
    if pupil is None or pupil.class_id != school_class.id:
        abort(404)
    # quiz and term are loaded in the same queries, not one extra query per row
    attempts = (QuizAttempt.query.filter_by(user_id=pupil.id).join(Quiz, QuizAttempt.quiz_id == Quiz.id)
                .options(contains_eager(QuizAttempt.quiz)).order_by(QuizAttempt.finished_at.desc()).all())
    terms = (CollectedTerm.query.filter_by(user_id=pupil.id).options(joinedload(CollectedTerm.term))
             .order_by(CollectedTerm.collected_at).all())
    return render_template("dashboard/pupil.html", school_class=school_class, pupil=pupil,
                           summary=journey_summary(pupil), attempts=attempts, terms=terms)


@bp.route("/<int:class_id>/quiz/<int:quiz_id>")
@role_required("teacher")
def quiz(class_id, quiz_id):
    """One quiz's report: each pupil's best score and the hardest questions."""
    school_class = own_class_or_404(class_id)
    quiz = assigned_quiz_or_404(school_class, quiz_id)
    return render_template("dashboard/quiz.html", school_class=school_class, quiz=quiz,
                           report=quiz_report(quiz, school_class, anonymise=False))


@bp.route("/<int:class_id>/export/pupils.csv")
@role_required("teacher")
def export_pupils(class_id):
    """Download the pupil table as CSV (names hidden unless the teacher asks for them)."""
    school_class = own_class_or_404(class_id)
    rows = pupil_rows(school_class, anonymise=wants_anonymised())
    return csv_response(to_csv(rows), f"susuyan-{school_class.join_code}-pupils.csv")


@bp.route("/<int:class_id>/export/quiz-<int:quiz_id>.csv")
@role_required("teacher")
def export_quiz(class_id, quiz_id):
    """Download one quiz's results as CSV."""
    school_class = own_class_or_404(class_id)
    quiz = assigned_quiz_or_404(school_class, quiz_id)
    report = quiz_report(quiz, school_class, anonymise=wants_anonymised())
    return csv_response(to_csv(report["rows"]), f"susuyan-{school_class.join_code}-quiz-{quiz.id}.csv")
