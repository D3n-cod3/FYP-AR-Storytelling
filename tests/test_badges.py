from susuyan.models import Choice, Question, Quiz, Term, UserBadge
from susuyan.services.badges import check_badges, journey_summary
from susuyan.services.progress import collect_term, get_progress, record_page_read
from susuyan.services.quiz import grade_attempt


def earned(user):
    return {ub.badge.slug for ub in UserBadge.query.filter_by(user_id=user.id)}


def finish_demo(pupil, story):
    record_page_read(pupil, story, 1)
    record_page_read(pupil, story, 2)
    get_progress(pupil, story).mark_passed(2)
    record_page_read(pupil, story, 3)
    record_page_read(pupil, story, 4)


def all_correct(quiz):
    return {q.id: q.correct_choice().id for q in quiz.questions}


def make_teacher_quiz(db_session, n_questions=1):
    quiz = Quiz(kind="teacher", title="T")
    for i in range(n_questions):
        q = Question(prompt=f"Q{i}", position=i)
        q.choices = [Choice(text="yes", is_correct=True), Choice(text="no", is_correct=False, position=1)]
        quiz.questions.append(q)
    db_session.add(quiz)
    db_session.commit()
    return quiz


def test_first_steps_awarded_once(demo_story, pupil):
    record_page_read(pupil, demo_story, 1)
    assert [b.slug for b in check_badges(pupil)] == ["first-steps"]
    assert check_badges(pupil) == []
    assert UserBadge.query.count() == 1


def test_story_finisher_and_culture_explorer(demo_story, pupil):
    finish_demo(pupil, demo_story)
    new = {b.slug for b in check_badges(pupil)}
    assert {"story-finisher-demo", "culture-explorer"} <= new


def test_word_collector_at_5_terms(app, db_session, demo_story, pupil):
    for i in range(3):
        db_session.add(Term(slug=f"x{i}", word=f"x{i}", category="food"))
    db_session.commit()
    for term in Term.query.limit(4):
        collect_term(pupil, term)
    assert "word-collector" not in {b.slug for b in check_badges(pupil)}
    collect_term(pupil, Term.query.filter_by(slug="x2").one())
    new = {b.slug for b in check_badges(pupil)}
    assert "word-collector" in new and "word-keeper" in new  # 5 of 5 terms


def test_word_keeper_needs_every_term(demo_story, pupil):
    collect_term(pupil, Term.query.filter_by(slug="t1").one())
    assert "word-keeper" not in {b.slug for b in check_badges(pupil)}
    collect_term(pupil, Term.query.filter_by(slug="t2").one())
    assert "word-keeper" in {b.slug for b in check_badges(pupil)}


def test_sharp_mind_on_three_stars(demo_story, pupil):
    quiz = Quiz.query.filter_by(kind="checkpoint").one()
    grade_attempt(pupil, quiz, {})
    assert "sharp-mind" not in {b.slug for b in check_badges(pupil)}
    grade_attempt(pupil, quiz, all_correct(quiz))
    assert "sharp-mind" in {b.slug for b in check_badges(pupil)}


def test_quiz_champion_on_perfect_teacher_quiz(db_session, demo_story, pupil):
    checkpoint = Quiz.query.filter_by(kind="checkpoint").one()
    grade_attempt(pupil, checkpoint, all_correct(checkpoint))
    assert "quiz-champion" not in {b.slug for b in check_badges(pupil)}
    quiz = make_teacher_quiz(db_session)
    grade_attempt(pupil, quiz, all_correct(quiz))
    assert "quiz-champion" in {b.slug for b in check_badges(pupil)}


def test_no_badges_for_pending_pupil(demo_story, make_teacher, make_class, make_pupil):
    pending = make_pupil(make_class(make_teacher()), consent="pending")
    record_page_read(pending, demo_story, 1)
    assert check_badges(pending) == []


def test_stars_use_best_attempt(demo_story, pupil):
    quiz = Quiz.query.filter_by(kind="checkpoint").one()
    grade_attempt(pupil, quiz, all_correct(quiz))
    grade_attempt(pupil, quiz, {})
    summary = journey_summary(pupil)
    assert summary["total_stars"] == 3
    assert summary["stories"][0]["stars"] == 3


def test_journey_summary_counts(demo_story, pupil):
    record_page_read(pupil, demo_story, 1)
    check_badges(pupil)
    s = journey_summary(pupil)
    assert s["terms_collected"] == 1 and s["terms_total"] == 2
    assert s["stories"][0]["furthest_page"] == 1 and s["stories"][0]["percent"] == 25
    assert [b.slug for b in s["badges_earned"]] == ["first-steps"]
    assert "word-keeper" in [b.slug for b in s["badges_locked"]]
