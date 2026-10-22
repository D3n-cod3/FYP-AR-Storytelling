import json
import shutil
from pathlib import Path

from susuyan.extensions import db
from susuyan.models import (
    Badge, CollectedTerm, Page, Question, Quiz, QuizAttempt, ReadingProgress, Story, Term,
)
from susuyan.services.seed import load_content

FIXTURE = Path(__file__).parent / "fixtures" / "content"
REAL = Path(__file__).parent.parent / "content"


def test_seed_loads_content(app):
    counts = load_content(FIXTURE)
    assert counts == {"stories": 1, "pages": 4, "terms": 2, "questions": 2, "badges": 7}
    story = Story.query.one()
    assert story.slug == "demo" and story.page_count == 4 and story.title_ms == "Cerita Demo"
    assert [t.slug for t in story.page(1).terms] == ["t1"]
    assert story.page(2).ar_scene == "demo-scene"
    quiz = Quiz.query.filter_by(kind="checkpoint").one()
    assert quiz.story_id == story.id and quiz.after_page == 2
    assert [q.external_id for q in quiz.questions] == ["demo-cp2-q1", "demo-cp2-q2"]
    assert quiz.questions[1].correct_choice().text == "Yes"


def test_seed_is_idempotent(app):
    load_content(FIXTURE)
    load_content(FIXTURE)
    assert Story.query.count() == 1
    assert Page.query.count() == 4
    assert Term.query.count() == 2
    assert Question.query.count() == 2
    assert Badge.query.count() == 7


def test_reseed_keeps_pupil_progress_and_updates_text(app, db_session, tmp_path,
                                                       make_teacher, make_class, make_pupil):
    load_content(FIXTURE)
    pupil = make_pupil(make_class(make_teacher()))
    story = Story.query.one()
    page1_id = story.page(1).id
    quiz = Quiz.query.one()
    db_session.add(ReadingProgress(user_id=pupil.id, story_id=story.id, furthest_page=3))
    db_session.add(CollectedTerm(user_id=pupil.id, term_id=Term.query.filter_by(slug="t1").one().id))
    db_session.add(QuizAttempt(user_id=pupil.id, quiz_id=quiz.id, score=2, max_score=2, stars=3))
    db_session.commit()

    copy = tmp_path / "content"
    shutil.copytree(FIXTURE, copy)
    data = json.loads((copy / "stories" / "demo.json").read_text(encoding="utf-8"))
    data["pages"][0]["text"]["en"] = "Corrected page one."
    data["pages"][1]["checkpoint"]["questions"][0]["choices"][0]["text"]["en"] = "Right (fixed)"
    (copy / "stories" / "demo.json").write_text(json.dumps(data), encoding="utf-8")
    load_content(copy)

    story = Story.query.one()
    assert story.page(1).id == page1_id
    assert story.page(1).text_en == "Corrected page one."
    assert Question.query.filter_by(external_id="demo-cp2-q1").one().choices[0].text == "Right (fixed)"
    assert ReadingProgress.query.count() == 1
    assert CollectedTerm.query.count() == 1
    assert QuizAttempt.query.count() == 1


def test_real_content_is_valid(app):
    counts = load_content(REAL)
    assert counts["stories"] == 2
    assert Story.query.filter_by(slug="huminodun").one().page_count == 11
    assert Story.query.filter_by(slug="kinabalu").one().page_count == 10

    for story in Story.query.all():
        checkpoints = Quiz.query.filter_by(kind="checkpoint", story_id=story.id).all()
        assert len(checkpoints) == 3, story.slug
        for quiz in checkpoints:
            assert 2 <= len(quiz.questions) <= 3
            for q in quiz.questions:
                assert len(q.choices) == 3 and sum(c.is_correct for c in q.choices) == 1, q.external_id
        assert 8 <= Term.query.filter_by(story_id=story.id).count() <= 10, story.slug
        assert (REAL / "images" / story.cover).is_file(), story.cover
        for page in story.pages:
            assert page.text_en and page.text_ms and page.text_kd, (story.slug, page.number)
            assert (REAL / "images" / page.image).is_file(), page.image

    for term in Term.query.all():
        assert term.pronunciation and term.meaning_en and term.meaning_ms and term.explanation, term.slug
        assert term.category in {"food", "festival", "belief", "object", "place", "music", "people"}
        assert (REAL / "images" / term.image).is_file(), term.image
        # each term is introduced on the page it says it is
        page = db.session.get(Story, term.story_id).page(term.page_number)
        assert term in page.terms, term.slug


def test_content_route_serves_images(client, app):
    app.config["CONTENT_DIR"] = FIXTURE
    (FIXTURE / "images").mkdir(exist_ok=True)
    (FIXTURE / "images" / "x.svg").write_text("<svg/>")
    try:
        assert client.get("/content/x.svg").status_code == 200
        assert client.get("/content/../badges.json").status_code == 404
    finally:
        (FIXTURE / "images" / "x.svg").unlink()


def test_seed_cli_prints_counts(app, runner):
    app.config["CONTENT_DIR"] = FIXTURE
    result = runner.invoke(args=["seed"])
    assert "stories: 1" in result.output and "pages: 4" in result.output
