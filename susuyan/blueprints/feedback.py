"""Module 9: feedback and issue reports, teacher review, and the SUS questionnaire."""
from flask import Blueprint, Response, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..decorators import role_required
from ..extensions import db
from ..models import Feedback, Story, SusResponse
from ..services.reports import to_csv
from ..services.sus import SUS_PUPIL_ITEMS, SUS_TEACHER_ITEMS, sus_score

bp = Blueprint("feedback", __name__)

# Feedback kinds, with the child-friendly wording shown on the form.
TYPES = {
    "comment": "A comment",
    "suggestion": "An idea to make it better",
    "technical": "Something is not working",
    "content": "A mistake in a story or word",
}
STATUSES = ["new", "reviewed", "resolved"]
MAX_MESSAGE = 500  # letters
# Ratings are faces instead of numbers, which young children find easier.
FACES = {1: "😞", 2: "🙁", 3: "😐", 4: "🙂", 5: "😄"}


def _stored(user):
    """Nothing is stored for pupils whose parental consent is not yet confirmed."""
    return user.is_teacher or user.can_be_tracked


# ------------------------------------------------------------------ feedback & issue reports
@bp.route("/feedback/new", methods=["GET", "POST"])
@login_required
def new():
    """Send feedback, optionally about a particular story page (?story=...&page=...)."""
    story = Story.query.filter_by(slug=request.args.get("story", "")).first()
    page = request.args.get("page", type=int)
    # Ignore a story or page number that doesn't exist.
    if story is None or not page or not (1 <= page <= story.page_count):
        page = None

    errors = []
    if request.method == "POST":
        fb_type = request.form.get("type", "")
        rating = request.form.get("rating", type=int)
        message = request.form.get("message", "").strip()
        if fb_type not in TYPES:
            errors.append("Please choose what your feedback is about.")
        if rating not in FACES:
            errors.append("Please choose a face.")
        if len(message) > MAX_MESSAGE:
            errors.append(f"Please keep your message under {MAX_MESSAGE} letters.")
        # Pupils may send just a face; teachers are asked to write something.
        if current_user.is_teacher and not message:
            errors.append("Please write your message.")
        if not errors:
            # Pupils without consent still see "thank you", but nothing is saved.
            if _stored(current_user):
                db.session.add(Feedback(
                    user_id=current_user.id, type=fb_type, rating=rating, message=message,
                    story_id=story.id if story else None, page_number=page,
                ))
                db.session.commit()
            return redirect(url_for("feedback.thanks"))
    return render_template("feedback/new.html", story=story, page=page, types=TYPES, faces=FACES,
                           errors=errors, form=request.form, max_message=MAX_MESSAGE)


@bp.route("/feedback/thanks")
@login_required
def thanks():
    """The thank-you page after sending feedback or the SUS questionnaire."""
    return render_template("feedback/thanks.html")


@bp.route("/feedback/review")
@role_required("teacher")
def review():
    """For teachers: all feedback, newest first, filtered by type and status."""
    fb_type = request.args.get("type", "")
    status = request.args.get("status", "")
    query = Feedback.query.order_by(Feedback.created_at.desc())
    if fb_type in TYPES:
        query = query.filter(Feedback.type == fb_type)
    if status in STATUSES:
        query = query.filter(Feedback.status == status)
    return render_template("feedback/review.html", items=query.all(), types=TYPES, statuses=STATUSES,
                           faces=FACES, fb_type=fb_type, status=status)


@bp.route("/feedback/<int:feedback_id>/status", methods=["POST"])
@role_required("teacher")
def set_status(feedback_id):
    """Mark feedback as reviewed or resolved, with an optional reply."""
    item = db.session.get(Feedback, feedback_id)
    if item is None:
        abort(404)
    new_status = request.form.get("status", "")
    if new_status in STATUSES:
        item.status = new_status
        item.response = request.form.get("response", item.response or "").strip()[:MAX_MESSAGE]
        db.session.commit()
        flash("Feedback updated.", "success")
    # Go back to the page the teacher came from (keeping their filters), or to the list.
    return redirect(request.referrer or url_for("feedback.review"))


# ------------------------------------------------------------------ SUS questionnaire
@bp.route("/sus", methods=["GET", "POST"])
@login_required
def sus():
    """The SUS questionnaire, in the teacher or child-friendly version."""
    audience = "teacher" if current_user.is_teacher else "pupil"
    items = SUS_TEACHER_ITEMS if audience == "teacher" else SUS_PUPIL_ITEMS
    error = None
    if request.method == "POST":
        # type=int gives None for a missing answer, which sus_score() rejects with ValueError.
        answers = [request.form.get(f"item{i}", type=int) for i in range(1, 11)]
        try:
            score = sus_score(answers)
        except ValueError:
            error = "Please answer all 10 questions."
        else:
            if _stored(current_user):
                # Keep only each person's latest answers, so nobody is counted twice.
                SusResponse.query.filter_by(user_id=current_user.id).delete()
                db.session.add(SusResponse(user_id=current_user.id, audience=audience,
                                           answers=",".join(map(str, answers)), score=score))
                db.session.commit()
            return redirect(url_for("feedback.thanks"))
    return render_template("feedback/sus.html", items=items, audience=audience, faces=FACES, error=error,
                           form=request.form)


def _sus_stats(audience):
    """Number of responses, average SUS score and the average answer to each of the 10 items."""
    rows = SusResponse.query.filter_by(audience=audience).all()
    if not rows:
        return {"count": 0, "mean": 0.0, "items": [0.0] * 10}
    per_item = [round(sum(r.answer_list()[i] for r in rows) / len(rows), 2) for i in range(10)]
    return {"count": len(rows), "mean": round(sum(r.score for r in rows) / len(rows), 1), "items": per_item}


@bp.route("/sus/results")
@role_required("teacher")
def sus_results():
    """For teachers: SUS results for pupils and teachers side by side."""
    return render_template("feedback/sus_results.html",
                           pupil=_sus_stats("pupil"), teacher=_sus_stats("teacher"),
                           pupil_items=SUS_PUPIL_ITEMS, teacher_items=SUS_TEACHER_ITEMS)


@bp.route("/sus/results.csv")
@role_required("teacher")
def sus_results_csv():
    """All SUS responses without names: R01, R02, ... (for the thesis)."""
    rows = []
    for i, r in enumerate(SusResponse.query.order_by(SusResponse.audience, SusResponse.id), start=1):
        row = {"respondent": f"R{i:02d}", "audience": r.audience, "score": r.score}
        row.update({f"item{n + 1}": a for n, a in enumerate(r.answer_list())})
        rows.append(row)
    text = to_csv(rows) if rows else "respondent,audience,score\n"
    return Response(text, mimetype="text/csv",
                    headers={"Content-Disposition": 'attachment; filename="susuyan-sus-results.csv"'})
