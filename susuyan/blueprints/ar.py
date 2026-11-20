"""Module 7: the AR storybook.

The pupil scans the printed Susuyan AR card with a phone camera and reads the story as a 3D book
on top of it. The camera work happens entirely in the browser (static/ar/js/); this file serves
the pages and a small JSON API. The API reuses the website reader's rules (services/progress.py,
services/quiz.py, services/badges.py), so reading in AR and on the website is one and the same
progress, with the same locked pages and checkpoints.
"""
from flask import Blueprint, abort, jsonify, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy.orm import selectinload

from ..models import Page, ReadingProgress, Story
from ..services.progress import allowed_page, checkpoint_pages, get_progress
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
        # Where to open the book: the furthest page reached, the same rule as the website's "Continue".
        start_page=progress.furthest_page if progress and progress.furthest_page else 1,
        pages=page_list, terms=terms,
    )
