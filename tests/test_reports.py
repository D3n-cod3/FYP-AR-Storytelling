import pytest

from susuyan.models import Choice, Question, Quiz, QuizAssignment, ReadingProgress, Term, utcnow
from susuyan.services.progress import collect_term
from susuyan.services.quiz import grade_attempt
from susuyan.services.reports import chart_data, class_summary, pupil_rows, quiz_report, to_csv


def make_quiz(db_session, school_class, n_questions=2):
    quiz = Quiz(kind="teacher", title="Culture quiz", created_by=school_class.teacher_id)
    for i in range(n_questions):
        q = Question(prompt=f"Question {i + 1}", position=i)
        q.choices = [Choice(text="right", is_correct=True), Choice(text="wrong", position=1)]
        quiz.questions.append(q)
    db_session.add(quiz)
    db_session.flush()
    db_session.add(QuizAssignment(quiz_id=quiz.id, class_id=school_class.id))
    db_session.commit()
    return quiz


def answer(quiz, correct_flags):
    return {q.id: (q.correct_choice().id if ok else q.choices[1].id) for q, ok in zip(quiz.questions, correct_flags)}


@pytest.fixture
def scenario(db_session, demo_story, make_teacher, make_class, make_pupil):
    """Two confirmed pupils with known activity, plus one pending pupil."""
    teacher = make_teacher()
    c = make_class(teacher)
    p1 = make_pupil(c, display_name="Ana")
    p2 = make_pupil(c, display_name="Ben")
    make_pupil(c, display_name="Cai", consent="pending")

    db_session.add(ReadingProgress(user_id=p1.id, story_id=demo_story.id, furthest_page=4, completed_at=utcnow()))
    db_session.add(ReadingProgress(user_id=p2.id, story_id=demo_story.id, furthest_page=2))
    db_session.commit()
    t1, t2 = Term.query.filter_by(slug="t1").one(), Term.query.filter_by(slug="t2").one()
    collect_term(p1, t1)
    collect_term(p1, t2)
    collect_term(p2, t1)

    quiz = make_quiz(db_session, c)
    grade_attempt(p1, quiz, answer(quiz, [False, False]))  # first attempt 0/2
    grade_attempt(p1, quiz, answer(quiz, [True, True]))    # best 2/2
    grade_attempt(p2, quiz, answer(quiz, [True, False]))   # 1/2
    p1.last_active_at = p2.last_active_at = utcnow()
    db_session.commit()
    return {"class": c, "quiz": quiz, "p1": p1, "p2": p2, "teacher": teacher}


def test_class_summary_empty_class(make_teacher, make_class):
    s = class_summary(make_class(make_teacher()))
    assert s == {"pupil_count": 0, "confirmed_count": 0, "avg_completion_pct": 0.0, "avg_quiz_pct": 0.0,
                 "terms_collected_total": 0, "active_last_7_days": 0}


def test_class_summary_numbers(scenario):
    s = class_summary(scenario["class"])
    assert s["pupil_count"] == 3
    assert s["confirmed_count"] == 2
    assert s["avg_completion_pct"] == 75.0   # (4/4 + 2/4) / 2
    assert s["avg_quiz_pct"] == 75.0         # best attempts: 100% and 50%
    assert s["terms_collected_total"] == 3
    assert s["active_last_7_days"] == 2


def test_chart_data(scenario):
    data = chart_data(scenario["class"])
    assert data["story_completion"] == {"labels": ["Demo Story"], "values": [1]}
    assert data["quiz_averages"] == {"labels": ["Culture quiz"], "values": [75.0]}
    assert data["terms_per_pupil"] == {"labels": ["Ana", "Ben"], "values": [2, 1]}
    assert len(data["activity"]["labels"]) == 14 and data["activity"]["values"][-1] == 2


def test_chart_data_empty_class(make_teacher, make_class):
    data = chart_data(make_class(make_teacher()))
    assert data["terms_per_pupil"] == {"labels": [], "values": []}
    assert sum(data["activity"]["values"]) == 0


def test_pupil_rows(scenario):
    rows = pupil_rows(scenario["class"], anonymise=False)
    ana = rows[0]
    assert ana["name"] == "Ana" and ana["pages_read"] == 4 and ana["stories_completed"] == 1
    assert ana["terms"] == 2 and ana["avg_quiz_pct"] == 100.0
    assert [r["name"] for r in rows] == ["Ana", "Ben", "Cai"]


def test_pupil_rows_anonymised(scenario):
    rows = pupil_rows(scenario["class"], anonymise=True)
    assert [r["name"] for r in rows] == ["P01", "P02", "P03"]
    csv_text = to_csv(rows)
    assert "Ana" not in csv_text and "Ben" not in csv_text
    assert csv_text.splitlines()[0].startswith("name,pages_read")


def test_quiz_report_hardest_uses_first_attempts(scenario):
    report = quiz_report(scenario["quiz"], scenario["class"], anonymise=False)
    # First attempts: Ana got both wrong, Ben got Q2 wrong -> Q2 100% wrong, Q1 50% wrong.
    assert report["hardest"] == [{"prompt": "Question 2", "wrong_pct": 100.0},
                                 {"prompt": "Question 1", "wrong_pct": 50.0}]
    ana = next(r for r in report["rows"] if r["name"] == "Ana")
    assert ana["best_score"] == 2 and ana["attempts"] == 2


def test_quiz_report_no_attempts(db_session, make_teacher, make_class):
    c = make_class(make_teacher())
    report = quiz_report(make_quiz(db_session, c), c, anonymise=True)
    assert report["rows"] == [] and all(h["wrong_pct"] == 0.0 for h in report["hardest"])
