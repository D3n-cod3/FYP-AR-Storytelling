import pytest

from susuyan.models import Quiz, QuizAttempt
from susuyan.services.quiz import best_attempt, first_attempt, grade_attempt, stars_for


@pytest.fixture
def checkpoint_quiz(demo_story):
    return Quiz.query.filter_by(kind="checkpoint", story_id=demo_story.id).one()


def right(question):
    return question.correct_choice().id


def wrong(question):
    return next(c.id for c in question.choices if not c.is_correct)


@pytest.mark.parametrize("mistakes,stars", [(0, 3), (1, 2), (2, 1), (5, 1)])
def test_stars_for(mistakes, stars):
    assert stars_for(mistakes) == stars


def test_grade_attempt_scores_correctly(checkpoint_quiz, pupil):
    q1, q2 = checkpoint_quiz.questions
    attempt = grade_attempt(pupil, checkpoint_quiz, {q1.id: right(q1), q2.id: wrong(q2)})
    assert (attempt.score, attempt.max_score, attempt.stars) == (1, 2, 2)
    assert attempt.finished_at is not None
    assert QuizAttempt.query.count() == 1
    assert sorted(a.is_correct for a in attempt.answers) == [False, True]


def test_grade_attempt_unanswered_counts_wrong(checkpoint_quiz, pupil):
    q1, q2 = checkpoint_quiz.questions
    attempt = grade_attempt(pupil, checkpoint_quiz, {q1.id: right(q1)})
    assert (attempt.score, attempt.max_score, attempt.stars) == (1, 2, 2)
    unanswered = next(a for a in attempt.answers if a.question_id == q2.id)
    assert unanswered.choice_id is None and unanswered.is_correct is False


def test_grade_attempt_all_unanswered(checkpoint_quiz, pupil):
    attempt = grade_attempt(pupil, checkpoint_quiz, {})
    assert (attempt.score, attempt.stars) == (0, 1)


def test_grade_attempt_rejects_choice_from_other_question(checkpoint_quiz, pupil):
    q1, q2 = checkpoint_quiz.questions
    attempt = grade_attempt(pupil, checkpoint_quiz, {q1.id: right(q2), q2.id: right(q2)})
    assert attempt.score == 1


def test_grade_attempt_ignores_garbage_ids(checkpoint_quiz, pupil):
    q1, q2 = checkpoint_quiz.questions
    attempt = grade_attempt(pupil, checkpoint_quiz, {q1.id: 999999, 424242: right(q2)})
    assert attempt.score == 0 and len(attempt.answers) == 2


def test_best_attempt_picks_highest(checkpoint_quiz, pupil):
    q1, q2 = checkpoint_quiz.questions
    grade_attempt(pupil, checkpoint_quiz, {q1.id: wrong(q1)})
    best = grade_attempt(pupil, checkpoint_quiz, {q1.id: right(q1), q2.id: right(q2)})
    grade_attempt(pupil, checkpoint_quiz, {q1.id: right(q1)})
    assert best_attempt(pupil, checkpoint_quiz).id == best.id
    assert first_attempt(pupil, checkpoint_quiz).score == 0


def test_best_attempt_none_when_no_attempts(checkpoint_quiz, pupil):
    assert best_attempt(pupil, checkpoint_quiz) is None


def test_untracked_pupil_attempt_not_saved(checkpoint_quiz, make_teacher, make_class, make_pupil):
    pending = make_pupil(make_class(make_teacher()), consent="pending")
    q1, q2 = checkpoint_quiz.questions
    attempt = grade_attempt(pending, checkpoint_quiz, {q1.id: right(q1), q2.id: right(q2)})
    assert (attempt.score, attempt.stars) == (2, 3)
    assert QuizAttempt.query.count() == 0
