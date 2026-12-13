"""Pages must not make one database query per pupil, quiz or badge.

On Supabase every query is a round trip to Singapore (about 0.1 s), so a page that makes 100+
queries takes over 10 seconds and looks broken. These limits keep each page to a small, fixed
number of queries however many pupils a class has.
"""
import pytest
from sqlalchemy import event

from susuyan.extensions import db
from susuyan.models import Choice, Question, Quiz, QuizAssignment
from susuyan.services.progress import get_progress, record_page_read
from susuyan.services.quiz import grade_attempt


@pytest.fixture
def busy_class(db_session, demo_story, make_teacher, make_class, make_pupil):
    """A class of 8 pupils who have read, collected words and answered two quizzes."""
    teacher = make_teacher()
    c = make_class(teacher)
    quiz = Quiz(kind="teacher", title="Quiz", created_by=teacher.id)
    for i in range(3):
        q = Question(prompt=f"Q{i}", position=i)
        q.choices = [Choice(text="yes", is_correct=True), Choice(text="no", position=1)]
        quiz.questions.append(q)
    db_session.add(quiz)
    db_session.flush()
    db_session.add(QuizAssignment(quiz_id=quiz.id, class_id=c.id))
    db_session.commit()
    checkpoint = Quiz.query.filter_by(kind="checkpoint").one()
    pupils = []
    for _ in range(8):
        p = make_pupil(c)
        for n in (1, 2):
            record_page_read(p, demo_story, n)
        get_progress(p, demo_story).mark_passed(2)
        record_page_read(p, demo_story, 3)
        grade_attempt(p, checkpoint, {q.id: q.correct_choice().id for q in checkpoint.questions})
        grade_attempt(p, quiz, {q.id: q.correct_choice().id for q in quiz.questions})
        grade_attempt(p, quiz, {})
        pupils.append(p)
    return {"teacher": teacher, "class": c, "quiz": quiz, "pupils": pupils}


@pytest.fixture
def count_queries(app):
    counter = {"n": 0}

    def on_execute(*_args, **_kw):
        counter["n"] += 1

    event.listen(db.engine, "before_cursor_execute", on_execute)

    def run(client, url):
        counter["n"] = 0
        r = client.get(url)
        assert r.status_code == 200, (url, r.status_code)
        return counter["n"]

    yield run
    event.remove(db.engine, "before_cursor_execute", on_execute)


@pytest.mark.parametrize("path,limit", [
    ("/dashboard/{cid}", 15),
    ("/dashboard/{cid}/export/pupils.csv", 12),
    ("/dashboard/{cid}/pupil/{pid}", 15),
    ("/dashboard/{cid}/quiz/{qid}", 12),
])
def test_teacher_pages_make_few_queries(client, login, busy_class, count_queries, path, limit):
    login(client, busy_class["teacher"])
    url = path.format(cid=busy_class["class"].id, pid=busy_class["pupils"][0].id, qid=busy_class["quiz"].id)
    assert count_queries(client, url) <= limit


@pytest.mark.parametrize("path,limit", [
    ("/home", 12),
    ("/stories/demo/3", 18),
    ("/api/ar/stories", 8),
    ("/api/ar/stories/demo", 12),
])
def test_pupil_pages_make_few_queries(client, login, busy_class, count_queries, path, limit):
    login(client, busy_class["pupils"][0])
    assert count_queries(client, path) <= limit


def test_ar_read_makes_few_queries(client, login, busy_class):
    """Turning a page in AR (pupil already on page 3) stays a small, fixed number of queries."""
    login(client, busy_class["pupils"][0])
    counter = {"n": 0}

    def on_execute(*_args, **_kw):
        counter["n"] += 1

    event.listen(db.engine, "before_cursor_execute", on_execute)
    try:
        r = client.post("/api/ar/stories/demo/pages/3/read", json={})
    finally:
        event.remove(db.engine, "before_cursor_execute", on_execute)
    assert r.status_code == 200
    assert counter["n"] <= 18
