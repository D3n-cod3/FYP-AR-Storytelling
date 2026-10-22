"""Module 2: storybook library and page-by-page reader."""
import re

from flask import Blueprint, abort, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from markupsafe import Markup, escape

from ..extensions import db
from ..models import Quiz, Story, Term
from ..services.progress import (
    allowed_page, blocking_checkpoint, checkpoint_pages, collect_term, get_progress, record_page_read,
)
from ..services.badges import celebration, check_badges
from ..services.quiz import best_attempt, grade_attempt, parse_answers
from .narration import narration_source

bp = Blueprint("stories", __name__)

LANGUAGES = {"en": "English", "ms": "Bahasa Melayu", "kd": "KadazanDusun"}
KD_MISSING = "translation needed"


def story_or_404(slug):
    story = Story.query.filter_by(slug=slug).first()
    if story is None:
        abort(404)
    return story


@bp.app_template_filter("highlight_terms")
def highlight_terms(text, terms):
    """Wrap each cultural term found in the text in a tappable button."""
    html = str(escape(text))
    if not terms:
        return Markup(html)
    by_word = {t.word.lower(): t for t in terms}
    pattern = re.compile(
        r"\b(" + "|".join(re.escape(w) for w in sorted(by_word, key=len, reverse=True)) + r")\b",
        re.IGNORECASE,
    )

    def wrap(match):
        term = by_word[match.group(1).lower()]
        return f'<button type="button" class="term" data-slug="{term.slug}">{match.group(1)}</button>'

    return Markup(pattern.sub(wrap, html))


def page_text(page, lang):
    """Returns (text, missing_kd) for the chosen language, falling back to English for missing KD."""
    if lang == "kd" and (not page.text_kd or page.text_kd.strip().lower() == KD_MISSING):
        return page.text_en, True
    return page.text(lang), False


def next_url_for(story, number, pages=None):
    """Where the Next button goes: the checkpoint after this page, the next page, or the end."""
    if number in (checkpoint_pages(story) if pages is None else pages):
        progress = get_progress(current_user, story)
        if not (current_user.can_be_tracked and progress and progress.passed(number)):
            return url_for("stories.checkpoint", slug=story.slug, number=number)
    if number < story.page_count:
        return url_for("stories.read", slug=story.slug, number=number + 1)
    return url_for("stories.finished", slug=story.slug)


@bp.route("/stories")
@login_required
def library():
    stories = Story.query.order_by(Story.position).all()
    progress = {s.id: get_progress(current_user, s) for s in stories}
    return render_template("stories/library.html", stories=stories, progress=progress)


@bp.route("/stories/<slug>")
@login_required
def resume(slug):
    story = story_or_404(slug)
    progress = get_progress(current_user, story) if current_user.can_be_tracked else None
    number = progress.furthest_page if progress and progress.furthest_page else 1
    return redirect(url_for("stories.read", slug=slug, number=number))


@bp.route("/stories/<slug>/<int:number>")
@login_required
def read(slug, number):
    story = story_or_404(slug)
    page = story.page(number)
    if page is None:
        abort(404)

    pages = checkpoint_pages(story)  # loaded once and passed to the helpers below
    # Holding the progress row keeps it in the session, so the helpers' get_progress() calls reuse it
    # instead of each asking the database again.
    progress = get_progress(current_user, story)  # noqa: F841
    limit = allowed_page(current_user, story, pages)
    if number > limit:
        blocked_at = blocking_checkpoint(current_user, story, pages)
        if blocked_at is not None and blocked_at == limit:
            return redirect(url_for("stories.checkpoint", slug=slug, number=blocked_at))
        return redirect(url_for("stories.read", slug=slug, number=limit))

    new_terms = record_page_read(current_user, story, number, pages)
    new_badges = check_badges(current_user)
    lang = current_user.reader_lang if current_user.reader_lang in LANGUAGES else "en"
    text, kd_missing = page_text(page, lang)
    return render_template(
        "stories/reader.html",
        story=story, page=page, lang=lang, languages=LANGUAGES, text=text, kd_missing=kd_missing,
        next_url=next_url_for(story, number, pages),
        prev_url=url_for("stories.read", slug=slug, number=number - 1) if number > 1 else None,
        allowed=allowed_page(current_user, story, pages),
        celebrate=celebration(new_badges, new_terms),
        narration=narration_source(page, lang),
        term_data={
            t.slug: {
                "word": t.word,
                "pronunciation": t.pronunciation,
                "meaning": t.meaning_ms if lang == "ms" else t.meaning_en,
                "image": url_for("content_file", filename=t.image) if t.image else None,
                "url": url_for("encyclopedia.detail", slug=t.slug),
            }
            for t in page.terms
        },
    )


@bp.route("/stories/<slug>/<int:number>/checkpoint", methods=["GET", "POST"])
@login_required
def checkpoint(slug, number):
    """Module 4a: the short quiz that follows certain story pages."""
    story = story_or_404(slug)
    quiz = Quiz.query.filter_by(kind="checkpoint", story_id=story.id, after_page=number).first()
    if quiz is None:
        abort(404)
    if current_user.can_be_tracked:
        progress = get_progress(current_user, story)
        if not progress or progress.furthest_page < number:
            return redirect(url_for("stories.read", slug=slug, number=allowed_page(current_user, story)))

    lang = "ms" if current_user.reader_lang == "ms" else "en"
    continue_url = (url_for("stories.read", slug=slug, number=number + 1) if number < story.page_count
                    else url_for("stories.finished", slug=slug))

    if request.method == "POST":
        attempt = grade_attempt(current_user, quiz, parse_answers(request.form, quiz))
        if current_user.can_be_tracked:
            progress = get_progress(current_user, story)
            progress.mark_passed(number)
            db.session.commit()
        best = best_attempt(current_user, quiz) if current_user.can_be_tracked else attempt
        return render_template("stories/checkpoint_result.html", story=story, quiz=quiz, number=number,
                               attempt=attempt, best=best, lang=lang, continue_url=continue_url,
                               celebrate=celebration(check_badges(current_user)))

    return render_template("stories/checkpoint.html", story=story, quiz=quiz, number=number, lang=lang)


@bp.route("/stories/<slug>/finished")
@login_required
def finished(slug):
    story = story_or_404(slug)
    return render_template("stories/finished.html", story=story)


@bp.route("/api/reader-lang", methods=["POST"])
@login_required
def set_reader_lang():
    lang = (request.get_json(silent=True) or {}).get("lang")
    if lang not in LANGUAGES:
        return jsonify(error="unknown language"), 400
    current_user.reader_lang = lang
    db.session.commit()
    return jsonify(lang=lang)


@bp.route("/api/terms/<slug>/collect", methods=["POST"])
@login_required
def collect(slug):
    term = Term.query.filter_by(slug=slug).first()
    if term is None:
        abort(404)
    return jsonify(new=collect_term(current_user, term))
