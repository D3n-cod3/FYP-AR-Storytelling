"""Module 3: cultural encyclopedia. Pupils unlock terms by reading the stories."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..decorators import role_required
from ..models import CollectedTerm, SchoolClass, Story, Term, User
from ..services.visit_words import is_visiting, visit_word_ids

bp = Blueprint("encyclopedia", __name__, url_prefix="/encyclopedia")

# The filter buttons on the encyclopedia page.
CATEGORIES = ["food", "festival", "belief", "object", "place", "music", "people"]


def unlocked_term_ids(user):
    """Which terms this user can see. Pupils unlock them by reading; teachers see them all."""
    if not user.is_pupil:
        return None  # None means "everything is unlocked"
    if is_visiting(user):  # waiting for consent: the words are only in the browser's session
        return visit_word_ids(user)
    return {row.term_id for row in CollectedTerm.query.filter_by(user_id=user.id)}


def term_or_404(slug):
    """The term with this slug, or a 404 page."""
    term = Term.query.filter_by(slug=slug).first()
    if term is None:
        abort(404)
    return term


@bp.route("")
@login_required
def index():
    """All the cultural words, with filters by category and story, and a search box."""
    # The filters come from the address bar, e.g. /encyclopedia?category=food&q=rice
    category = request.args.get("category", "")
    story_slug = request.args.get("story", "")
    q = request.args.get("q", "").strip()

    query = Term.query.order_by(Term.word)
    if category in CATEGORIES:  # ignore made-up categories instead of erroring
        query = query.filter(Term.category == category)
    story = Story.query.filter_by(slug=story_slug).first() if story_slug else None
    if story:
        query = query.filter(Term.story_id == story.id)

    unlocked = unlocked_term_ids(current_user)
    terms = query.all()
    if q:
        # Search only matches words the pupil has already unlocked, so it can't reveal locked ones.
        terms = [t for t in terms if q.lower() in t.word.lower() and (unlocked is None or t.id in unlocked)]

    return render_template(
        "encyclopedia/index.html",
        terms=terms, unlocked=unlocked, categories=CATEGORIES, stories=Story.query.order_by(Story.position).all(),
        category=category, story_slug=story_slug, q=q,
        total=Term.query.count(), collected=len(unlocked) if unlocked is not None else None,
        not_saved=is_visiting(current_user),
    )


@bp.route("/<slug>")
@login_required
def detail(slug):
    """One word's page. Pupils must unlock it first by reading the page it appears on."""
    term = term_or_404(slug)
    unlocked = unlocked_term_ids(current_user)
    if unlocked is not None and term.id not in unlocked:
        flash("Keep reading to find this word!", "info")
        return redirect(url_for("encyclopedia.index"))
    return render_template("encyclopedia/detail.html", term=term)


@bp.route("/<slug>/who")
@role_required("teacher")
def who(slug):
    """For teachers: which of their pupils have collected this word."""
    term = term_or_404(slug)
    rows = (
        CollectedTerm.query.join(User, CollectedTerm.user_id == User.id)
        .join(SchoolClass, User.class_id == SchoolClass.id)
        # Only this teacher's own classes, never other teachers' pupils.
        .filter(CollectedTerm.term_id == term.id, SchoolClass.teacher_id == current_user.id)
        .order_by(SchoolClass.name, User.display_name)
        .all()
    )
    return render_template("encyclopedia/who.html", term=term, rows=rows)
