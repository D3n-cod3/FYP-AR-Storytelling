"""Load story content from the content/ folder into the database.

Running it again updates content in place (matched by slug / page number / question id)
and never deletes anything, so pupils' progress survives content corrections.
"""
import json
from pathlib import Path

from ..extensions import db
from ..models import Badge, Choice, Page, PageTerm, Question, Quiz, Story, Term


def _read_json(path):
    """Read a JSON file (UTF-8, so KadazanDusun and Malay letters come through correctly)."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _get_or_new(model, **match):
    """Find the row matching `match`, or create a new one. This is what makes seeding safe to repeat."""
    row = model.query.filter_by(**match).first()
    if row is None:
        row = model(**match)
        db.session.add(row)
    return row


def _load_badges(content_dir):
    """Load content/badges.json; the order in the file sets the order badges are shown in."""
    path = content_dir / "badges.json"
    if not path.exists():
        return 0
    rows = _read_json(path)
    for position, data in enumerate(rows):
        badge = _get_or_new(Badge, slug=data["slug"])
        badge.name = data["name"]
        badge.description = data["description"]
        badge.icon = data["icon"]
        badge.position = position
    return len(rows)


def _load_story(data):
    """Create or update one story and its pages from a content/stories/*.json file."""
    story = _get_or_new(Story, slug=data["slug"])
    story.title_en = data["title"]["en"]
    story.title_ms = data["title"]["ms"]
    story.title_kd = data["title"].get("kd") or data["title"]["en"]
    story.summary_en = data.get("summary", {}).get("en", "")
    story.summary_ms = data.get("summary", {}).get("ms", "")
    story.cover = data.get("cover")
    story.position = data.get("position", 0)
    story.page_count = len(data["pages"])
    db.session.flush()  # send it to the database now so story.id has a value for the pages below

    for page_data in data["pages"]:
        page = _get_or_new(Page, story_id=story.id, number=page_data["number"])
        page.image = page_data.get("image")
        page.text_en = page_data["text"]["en"]
        page.text_ms = page_data["text"]["ms"]
        # KadazanDusun text isn't ready for every page yet; the reader shows English with a note instead.
        page.text_kd = page_data["text"].get("kd") or "translation needed"
        page.ar_scene = page_data.get("ar_scene")
    db.session.flush()
    return story


def _load_checkpoint(story, page_number, checkpoint):
    """Create or update the checkpoint quiz that follows `page_number`. Returns its question count."""
    quiz = _get_or_new(Quiz, kind="checkpoint", story_id=story.id, after_page=page_number)
    quiz.title = f"{story.title_en}: checkpoint after page {page_number}"
    quiz.allow_retake = True  # checkpoints are for learning, so pupils may always try again
    db.session.flush()

    for position, q in enumerate(checkpoint["questions"]):
        # Questions are matched by their id in the JSON, so editing a question's wording updates it in place.
        question = Question.query.filter_by(external_id=q["id"]).first()
        if question is None:
            question = Question(external_id=q["id"])
            db.session.add(question)
        question.quiz_id = quiz.id
        question.type = "mcq"
        question.prompt = q["prompt"]["en"]
        question.prompt_ms = q["prompt"].get("ms", "")
        question.explanation = q.get("explanation", {}).get("en", "")
        question.explanation_ms = q.get("explanation", {}).get("ms", "")
        question.position = position
        db.session.flush()

        # Update choices in place by position, so pupils' saved answers still point at them.
        existing = list(question.choices)
        for i, c in enumerate(q["choices"]):
            choice = existing[i] if i < len(existing) else Choice(question_id=question.id)
            choice.text = c["text"]["en"]
            choice.text_ms = c["text"].get("ms", "")
            choice.is_correct = bool(c.get("correct"))
            choice.position = i
            if i >= len(existing):
                db.session.add(choice)
    return len(checkpoint["questions"])


def _load_terms(content_dir, story_ids):
    """Load the cultural words from content/terms.json. story_ids maps a story slug to its id."""
    rows = _read_json(content_dir / "terms.json")
    for data in rows:
        term = _get_or_new(Term, slug=data["slug"])
        term.word = data["word"]
        term.pronunciation = data.get("pronunciation", "")
        term.meaning_en = data.get("meaning_en", "")
        term.meaning_ms = data.get("meaning_ms", "")
        term.explanation = data.get("explanation", "")
        term.category = data["category"]
        term.image = data.get("image")
        term.audio = data.get("audio")
        term.story_id = story_ids.get(data.get("story"))
        term.page_number = data.get("page")
    db.session.flush()
    return len(rows)


def _link_page_terms(story, page_data):
    """Connect a page to the terms listed for it, so the reader can highlight those words."""
    page = Page.query.filter_by(story_id=story.id, number=page_data["number"]).one()
    for slug in page_data.get("terms", []):
        term = Term.query.filter_by(slug=slug).first()
        if term is None:
            # Stop with a clear message rather than silently skipping a typo in the content files.
            raise ValueError(f"Page {story.slug} {page.number} uses unknown term '{slug}'")
        if not db.session.get(PageTerm, (page.id, term.id)):
            db.session.add(PageTerm(page_id=page.id, term_id=term.id))


def load_content(content_dir):
    """Upsert badges, stories, pages, terms and checkpoint quizzes. Returns counts per kind."""
    content_dir = Path(content_dir)
    counts = {"stories": 0, "pages": 0, "terms": 0, "questions": 0, "badges": 0}
    counts["badges"] = _load_badges(content_dir)

    # Order matters: stories first (terms point at them), then terms, then links and checkpoints.
    story_files = sorted((content_dir / "stories").glob("*.json"))
    stories = [(_load_story(data), data) for data in map(_read_json, story_files)]
    counts["stories"] = len(stories)
    counts["pages"] = sum(len(data["pages"]) for _, data in stories)

    counts["terms"] = _load_terms(content_dir, {story.slug: story.id for story, _ in stories})

    for story, data in stories:
        for page_data in data["pages"]:
            _link_page_terms(story, page_data)
            if page_data.get("checkpoint"):
                counts["questions"] += _load_checkpoint(story, page_data["number"], page_data["checkpoint"])

    db.session.commit()  # save everything at once at the end
    return counts
