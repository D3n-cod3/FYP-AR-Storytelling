"""Module 8: multilingual audio narration.

Order of preference for each page: a recorded audio file, then the browser's text-to-speech
(English and Bahasa Melayu only, since no computer voice exists for KadazanDusun).
Recordings are kept in the database, because the Vercel server's disk is wiped now and then.
"""
from pathlib import Path

from flask import Blueprint, Response, abort, flash, redirect, request, render_template, url_for
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename

from ..decorators import role_required
from ..extensions import db
from ..models import AudioTrack, Page, Story

bp = Blueprint("narration", __name__)

LANGUAGES = {"en": "English", "ms": "Bahasa Melayu", "kd": "KadazanDusun"}
# Browser text-to-speech voices for each language (there is none for KadazanDusun).
TTS_VOICES = {"en": "en-GB", "ms": "ms-MY"}
# Allowed recording types, and the content type to send each one with.
AUDIO_TYPES = {".mp3": "audio/mpeg", ".m4a": "audio/mp4", ".ogg": "audio/ogg", ".wav": "audio/wav"}


def narration_source(page, lang):
    """What the Play button should do for this page and language."""
    track = AudioTrack.query.filter_by(page_id=page.id, language=lang).first()
    if track:
        return {"type": "audio", "url": url_for("narration.audio", filename=track.file_path)}
    if lang in TTS_VOICES:
        return {"type": "tts", "lang": TTS_VOICES[lang], "text": page.text(lang)}
    return {"type": "none"}


def narration_sources(pages):
    """narration_source for every page and language at once: {(page id, lang): source}.

    Used by the AR storybook, which loads a whole story in one go; one query instead of one per page.
    """
    tracks = {(t.page_id, t.language): t
              for t in AudioTrack.query.filter(AudioTrack.page_id.in_([p.id for p in pages] or [-1]))}
    sources = {}
    for page in pages:
        for lang in LANGUAGES:
            track = tracks.get((page.id, lang))
            if track:
                sources[(page.id, lang)] = {"type": "audio", "url": url_for("narration.audio", filename=track.file_path)}
            elif lang in TTS_VOICES:
                sources[(page.id, lang)] = {"type": "tts", "lang": TTS_VOICES[lang], "text": page.text(lang)}
            else:
                sources[(page.id, lang)] = {"type": "none"}
    return sources


def page_or_404(page_id, lang):
    """The page, or a 404 page if it doesn't exist or the language is unknown."""
    page = db.session.get(Page, page_id)
    if page is None or lang not in LANGUAGES:
        abort(404)
    return page


@bp.route("/narration")
@role_required("teacher")
def manage():
    """For teachers: every story page, with upload buttons for each language."""
    stories = Story.query.order_by(Story.position).all()
    # {(page id, language): track}, so the template can quickly check which recordings exist.
    tracks = {(t.page_id, t.language): t for t in AudioTrack.query.all()}
    return render_template("narration/manage.html", stories=stories, tracks=tracks, languages=LANGUAGES)


@bp.route("/narration/<int:page_id>/<lang>", methods=["POST"])
@role_required("teacher")
def upload(page_id, lang):
    """Save a teacher's recording for one page and language (replacing any old one)."""
    page = page_or_404(page_id, lang)
    file = request.files.get("file")
    ext = Path(file.filename).suffix.lower() if file and file.filename else ""
    # Check the file type by its extension; anything else is refused.
    if ext not in AUDIO_TYPES:
        flash("Please choose an MP3, M4A, OGG or WAV audio file.", "error")
        return redirect(url_for("narration.manage", _anchor=f"page-{page.id}"))

    old = AudioTrack.query.filter_by(page_id=page.id, language=lang).first()
    if old:
        db.session.delete(old)
        db.session.flush()  # remove the old one first, because each page+language may have only one
    # secure_filename strips anything unsafe, such as slashes, from the name.
    filename = secure_filename(f"{page.story.slug}-p{page.number}-{lang}{ext}")
    db.session.add(AudioTrack(page_id=page.id, language=lang, file_path=filename, audio=file.read(),
                              uploaded_by=current_user.id))
    db.session.commit()
    flash(f"Saved {LANGUAGES[lang]} narration for {page.story.title_en}, page {page.number}.", "success")
    return redirect(url_for("narration.manage", _anchor=f"page-{page.id}"))


@bp.route("/narration/<int:page_id>/<lang>/delete", methods=["POST"])
@role_required("teacher")
def delete(page_id, lang):
    """Remove a recording; the page goes back to text-to-speech."""
    page = page_or_404(page_id, lang)
    track = AudioTrack.query.filter_by(page_id=page.id, language=lang).first()
    if track:
        db.session.delete(track)
        db.session.commit()
        flash("Recording removed.", "success")
    return redirect(url_for("narration.manage", _anchor=f"page-{page.id}"))


@bp.route("/audio/<path:filename>")
@login_required
def audio(filename):
    """Play a recording: read it from the database and send it to the browser."""
    track = AudioTrack.query.filter_by(file_path=filename).first()
    if track is None or not track.audio:
        abort(404)
    mimetype = AUDIO_TYPES.get(Path(filename).suffix.lower(), "application/octet-stream")
    response = Response(track.audio, mimetype=mimetype)
    # The ETag changes when a new recording is uploaded, so browsers know when their copy is out of date.
    response.set_etag(f"{track.id}-{track.uploaded_at:%Y%m%d%H%M%S%f}")
    # Lets the browser ask for part of the file (Safari needs this to play audio) or reuse its copy.
    return response.make_conditional(request, accept_ranges=True, complete_length=len(track.audio))
