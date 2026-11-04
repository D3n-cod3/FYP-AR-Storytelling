"""Module 4: one quiz engine for both checkpoint quizzes and teacher-assigned quizzes."""
from ..extensions import db
from ..models import AttemptAnswer, Quiz, QuizAssignment, QuizAttempt, utcnow


def stars_for(mistakes):
    """3 stars for no mistakes, 2 for one mistake, 1 for finishing."""
    # Every pupil who finishes gets at least one star, so nobody is left with nothing.
    if mistakes <= 0:
        return 3
    if mistakes == 1:
        return 2
    return 1


def grade_attempt(user, quiz, answers):
    """Mark a quiz. `answers` maps question id -> chosen choice id (or None when unanswered).

    Unanswered questions and choices that don't belong to the question count as wrong.
    For users whose progress is not saved, the attempt is returned without being stored.
    """
    now = utcnow()
    attempt = QuizAttempt(quiz_id=quiz.id, user_id=user.id, started_at=now, finished_at=now)
    score = 0
    for question in quiz.questions:
        chosen_id = answers.get(question.id)
        # Only accept a choice that really belongs to this question (stops a tampered form from cheating).
        choice = next((c for c in question.choices if c.id == chosen_id), None)
        correct = bool(choice and choice.is_correct)
        score += correct  # True counts as 1, False as 0
        attempt.answers.append(AttemptAnswer(question=question, choice=choice, is_correct=correct))

    attempt.score = score
    attempt.max_score = len(quiz.questions)
    attempt.stars = stars_for(attempt.max_score - score)

    # Save only for pupils with confirmed consent; others still see their result on screen.
    if user.can_be_tracked:
        user.last_active_at = now
        db.session.add(attempt)
        db.session.commit()
    return attempt


def _attempts(user, quiz):
    """All of this user's attempts at this quiz (a query, not yet run)."""
    return QuizAttempt.query.filter_by(user_id=user.id, quiz_id=quiz.id)


def best_attempt(user, quiz):
    """Highest score; ties go to the earliest attempt. None if never attempted."""
    return _attempts(user, quiz).order_by(QuizAttempt.score.desc(), QuizAttempt.id).first()


def first_attempt(user, quiz):
    """The pupil's first try (used for the "hardest questions" report, before any practice)."""
    return _attempts(user, quiz).order_by(QuizAttempt.id).first()


def parse_answers(form, quiz):
    """Read radio buttons named q<question id> from a submitted form into {question id: choice id}."""
    answers = {}
    for question in quiz.questions:
        raw = form.get(f"q{question.id}", "")
        answers[question.id] = int(raw) if raw.isdigit() else None  # blank or junk = unanswered
    return answers


def pupil_assigned_quizzes(user):
    """Teacher quizzes assigned to the pupil's class: [(quiz, assignment, best attempt or None)]."""
    if not user.is_pupil or not user.class_id:
        return []
    rows = (
        db.session.query(Quiz, QuizAssignment)
        .join(QuizAssignment, QuizAssignment.quiz_id == Quiz.id)
        .filter(QuizAssignment.class_id == user.class_id, Quiz.kind == "teacher")
        .order_by(QuizAssignment.assigned_at.desc())  # newest first
        .all()
    )
    bests = best_attempts(user, [quiz.id for quiz, _ in rows])
    return [(quiz, assignment, bests.get(quiz.id)) for quiz, assignment in rows]


def best_attempts(user, quiz_ids):
    """{quiz id: best attempt} for several quizzes in one query (same tie rule as best_attempt)."""
    if not quiz_ids:
        return {}
    bests = {}
    # Sorted best-first, so the first attempt seen for each quiz is its best one;
    # setdefault keeps that first one and ignores the rest.
    for a in (QuizAttempt.query.filter(QuizAttempt.user_id == user.id, QuizAttempt.quiz_id.in_(quiz_ids))
              .order_by(QuizAttempt.score.desc(), QuizAttempt.id)):
        bests.setdefault(a.quiz_id, a)
    return bests
