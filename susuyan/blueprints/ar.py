"""Module 7: the AR storybook.

The pupil scans the printed Susuyan AR card with a phone camera and reads the story as a 3D book
on top of it. The camera work happens entirely in the browser (static/ar/js/); this file serves
the pages and a small JSON API. The API reuses the website reader's rules (services/progress.py,
services/quiz.py, services/badges.py), so reading in AR and on the website is one and the same
progress, with the same locked pages and checkpoints.
"""
import random

from flask import Blueprint, abort, jsonify, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy.orm import selectinload

from ..extensions import db
from ..models import Page, Quiz, ReadingProgress, Story
from ..services.badges import celebration, check_badges
from ..services.progress import allowed_page, blocking_checkpoint, checkpoint_pages, get_progress, record_page_read
from ..services.quiz import best_attempt, grade_attempt
from ..services.visit_words import unlock_visit_words
from .narration import LANGUAGES, narration_sources
from .stories import page_text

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


# ------------------------------------------------------------------ JSON API
def _start_page(progress):
    """Where to open the AR book: the furthest page reached (like the website's "Continue"),
    but a finished story starts again from page 1."""
    if progress is None or progress.completed_at or not progress.furthest_page:
        return 1
    return progress.furthest_page


def _titles(story):
    return {"en": story.title_en, "ms": story.title_ms, "kd": story.title_kd}


def _picture(filename):
    return url_for("content_file", filename=filename) if filename else None


@bp.route("/api/ar/stories")
@login_required
def stories():
    """The bookshelf: every story with how far this pupil has read it."""
    progress = {p.story_id: p for p in ReadingProgress.query.filter_by(user_id=current_user.id)}
    return jsonify(stories=[{
        "slug": s.slug,
        "title": _titles(s),
        "cover": _picture(s.cover),
        "page_count": s.page_count,
        "furthest_page": progress[s.id].furthest_page if s.id in progress else 0,
        "completed": bool(s.id in progress and progress[s.id].completed_at),
    } for s in Story.query.order_by(Story.position)])


@bp.route("/api/ar/stories/<slug>")
@login_required
def story(slug):
    """Everything the AR book needs for one story, in one request: pages, words, narration and where to start."""
    story = Story.query.filter_by(slug=slug).first()
    if story is None:
        abort(404)
    pages = Page.query.filter_by(story_id=story.id).options(selectinload(Page.terms)).order_by(Page.number).all()
    checkpoints = checkpoint_pages(story)
    # Holding the progress row keeps it in the session, so allowed_page() reuses it instead of asking again.
    progress = get_progress(current_user, story)
    narration = narration_sources(pages)

    page_list, terms = [], {}
    for page in pages:
        _, kd_missing = page_text(page, "kd")
        page_list.append({
            "number": page.number,
            "image": _picture(page.image),
            "text": {"en": page.text_en, "ms": page.text_ms, "kd": page.text_en if kd_missing else page.text_kd},
            "kd_missing": kd_missing,
            "terms": [t.slug for t in page.terms],
            "checkpoint": page.number in checkpoints,
            "checkpoint_passed": bool(progress and progress.passed(page.number)),
            "narration": {lang: narration[(page.id, lang)] for lang in LANGUAGES},
        })
        for t in page.terms:
            terms[t.slug] = {
                "word": t.word,
                "pronunciation": t.pronunciation,
                "meaning": {"en": t.meaning_en, "ms": t.meaning_ms},
                "image": _picture(t.image),
                "url": url_for("encyclopedia.detail", slug=t.slug),
            }

    return jsonify(
        slug=story.slug, title=_titles(story), cover=_picture(story.cover), page_count=story.page_count,
        lang=current_user.reader_lang if current_user.reader_lang in LANGUAGES else "en",
        tracked=current_user.can_be_tracked,
        allowed_page=allowed_page(current_user, story, checkpoints),
        start_page=_start_page(progress),
        pages=page_list, terms=terms,
    )


def _story_or_404(slug):
    story = Story.query.filter_by(slug=slug).first()
    if story is None:
        abort(404)
    return story


@bp.route("/api/ar/stories/<slug>/pages/<int:number>/read", methods=["POST"])
@login_required
def read_page(slug, number):
    """The pupil turned to this page in AR: save it, unlock its words and award any new badges.

    The server checks the page is allowed, so the phone can never skip ahead or past a checkpoint.
    """
    story = _story_or_404(slug)
    page = story.page(number)
    if page is None:
        abort(404)
    pages = checkpoint_pages(story)
    progress = get_progress(current_user, story)  # noqa: F841  (kept in the session for the helpers below)
    limit = allowed_page(current_user, story, pages)
    if number > limit:
        return jsonify(error="locked", allowed_page=limit,
                       checkpoint=blocking_checkpoint(current_user, story, pages)), 409

    # (Pupils waiting for consent: the words unlock for this visit only and nothing is saved.)
    new_terms = record_page_read(current_user, story, number, pages) or unlock_visit_words(current_user, page.terms)
    new_badges = check_badges(current_user)
    return jsonify(
        allowed_page=allowed_page(current_user, story, pages),
        new_terms=[t.slug for t in new_terms],
        celebrate=celebration(new_badges, new_terms),
    )


def _checkpoint_or_error(story, number):
    """The checkpoint quiz after page `number`, or an error response (404 none, 409 page not reached yet)."""
    quiz = Quiz.query.filter_by(kind="checkpoint", story_id=story.id, after_page=number).first()
    if quiz is None:
        abort(404)
    if current_user.can_be_tracked:
        progress = get_progress(current_user, story)
        if not progress or progress.furthest_page < number:
            return None, (jsonify(error="not-reached"), 409)
    return quiz, None


@bp.route("/api/ar/stories/<slug>/checkpoints/<int:number>")
@login_required
def checkpoint_questions(slug, number):
    """The checkpoint questions, without the answers, in the same shuffled order as the website."""
    quiz, error = _checkpoint_or_error(_story_or_404(slug), number)
    if error:
        return error
    questions = []
    for q in quiz.questions:
        choices = list(q.choices)
        random.Random(q.id).shuffle(choices)  # same as the website's shuffle_for filter
        questions.append({
            "id": q.id,
            "prompt": {"en": q.prompt, "ms": q.prompt_ms or q.prompt},
            "choices": [{"id": c.id, "text": {"en": c.text, "ms": c.text_ms or c.text}} for c in choices],
        })
    return jsonify(page=number, questions=questions)


def _choice_id(value):
    """A choice id sent by the phone: a whole number, or None for anything else (counts as unanswered)."""
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    if isinstance(value, str) and value.isdigit():
        return int(value)
    return None


@bp.route("/api/ar/stories/<slug>/checkpoints/<int:number>", methods=["POST"])
@login_required
def checkpoint_answers(slug, number):
    """Mark the pupil's checkpoint answers exactly like the website, and open the next page."""
    story = _story_or_404(slug)
    quiz, error = _checkpoint_or_error(story, number)
    if error:
        return error
    sent = (request.get_json(silent=True) or {}).get("answers") or {}
    answers = {int(k): _choice_id(v) for k, v in sent.items() if str(k).isdigit()} if isinstance(sent, dict) else {}

    attempt = grade_attempt(current_user, quiz, answers)
    if current_user.can_be_tracked:
        get_progress(current_user, story).mark_passed(number)  # answered, right or wrong: the next page opens
        db.session.commit()
    best = best_attempt(current_user, quiz) if current_user.can_be_tracked else attempt

    results = []
    for a in attempt.answers:
        q = a.question
        correct = q.correct_choice()
        results.append({
            "question_id": q.id,
            "correct": a.is_correct,
            "chosen_choice_id": a.choice.id if a.choice else None,
            "correct_choice_id": correct.id if correct else None,
            "explanation": {"en": q.explanation, "ms": q.explanation_ms or q.explanation},
        })
    return jsonify(
        score=attempt.score, max_score=attempt.max_score, stars=attempt.stars, best_stars=best.stars,
        results=results,
        allowed_page=allowed_page(current_user, story),
        celebrate=celebration(check_badges(current_user)),
    )
