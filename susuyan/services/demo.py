"""Demo accounts and sample activity, so the dashboard has data during a presentation.

Run with:  flask --app susuyan demo     (running it again changes nothing)
"""
from datetime import timedelta

from ..extensions import db
from ..models import (
    Choice, CollectedTerm, Feedback, Question, Quiz, QuizAssignment, QuizAttempt, ReadingProgress, SchoolClass,
    Story, SusResponse, User, utcnow,
)
from .badges import check_badges
from .progress import record_page_read
from .quiz import grade_attempt
from .sus import sus_score

# Demo logins. Fine for a presentation; real classes should use their own accounts and passwords.
TEACHER = {"username": "cikgu", "password": "cikgu1234", "email": "cikgu@susuyan.edu.my", "name": "Cikgu Demo"}
CLASS = {"name": "4 Bestari", "join_code": "DEMO42"}
PUPIL_PASSWORD = "murid1234"

# name, how far they read in (Huminodun, Kinabalu), how well they answer checkpoints (0..1)
PUPILS = [
    ("Aina", 11, 6, 1.0),
    ("Boni", 7, 0, 0.6),
    ("Clara", 11, 10, 0.8),
    ("Danny", 0, 3, 0.5),
    ("Elin", 2, 0, 0.3),
]

# A sample teacher quiz: (question, choices, index of the correct choice).
TEACHER_QUIZ = {
    "title": "Kaamatan and Kinabalu quiz",
    "questions": [
        ("Kaamatan is celebrated after the rice harvest.", ["True", "False"], 0),
        ("What is a wakid?", ["A basket carried on the back", "A musical instrument", "A drink"], 0),
        ("Who leads the Magavau ceremony?", ["A Bobohizan", "A prince", "A dragon"], 0),
        ("Aki Nabalu is believed to be the resting place of...", ["the ancestors' spirits", "the rice", "the ship"], 0),
    ],
}


def _answers(quiz, accuracy, salt=0):
    """Answer a quiz with roughly `accuracy` of the questions right (deterministic, no randomness)."""
    answers = {}
    for i, q in enumerate(quiz.questions):
        # A fixed pattern instead of random(), so the demo data comes out the same every time.
        right = ((i * 3 + salt) % 10) / 10 < accuracy
        choice = q.correct_choice() if right else next(c for c in q.choices if not c.is_correct)
        answers[q.id] = choice.id
    return answers


def _read(pupil, story, upto, accuracy):
    """Read a story page by page, answering checkpoints on the way."""
    checkpoints = {q.after_page: q for q in Quiz.query.filter_by(kind="checkpoint", story_id=story.id)}
    for n in range(1, upto + 1):
        record_page_read(pupil, story, n)
        # Answer the checkpoint after this page, unless this is where the pupil stopped reading.
        if n in checkpoints and n < upto:
            grade_attempt(pupil, checkpoints[n], _answers(checkpoints[n], accuracy, salt=n))
            progress = db.session.get(ReadingProgress, (pupil.id, story.id))
            progress.mark_passed(n)
            db.session.commit()


def _spread_dates(pupil, days_ago):
    """Move the pupil's activity into the past so the activity chart shows several days."""
    when = utcnow() - timedelta(days=days_ago)
    for row in ReadingProgress.query.filter_by(user_id=pupil.id):
        row.last_read_at = when
    for row in CollectedTerm.query.filter_by(user_id=pupil.id):
        row.collected_at = when
    for row in QuizAttempt.query.filter_by(user_id=pupil.id):
        row.started_at = row.finished_at = when
    pupil.last_active_at = when


def create_demo_data():
    """Create the demo teacher, class, pupils and activity. Returns a printable summary of the logins."""
    if User.query.filter_by(username=TEACHER["username"]).first():
        return _credentials()  # already created: don't make duplicates

    teacher = User(role="teacher", display_name=TEACHER["name"], username=TEACHER["username"], email=TEACHER["email"])
    teacher.set_password(TEACHER["password"])
    db.session.add(teacher)
    db.session.flush()
    school_class = SchoolClass(name=CLASS["name"], join_code=CLASS["join_code"], teacher_id=teacher.id)
    db.session.add(school_class)
    db.session.flush()

    pupils = []
    # Five pupils with consent, plus Fikri (murid6) still waiting for consent, to show that case too.
    for i, (name, *_rest) in enumerate(PUPILS + [("Fikri", 0, 0, 0)], start=1):
        pupil = User(role="pupil", display_name=name, username=f"murid{i}", class_id=school_class.id,
                     consent_status="confirmed" if i <= len(PUPILS) else "pending", avatar=f"a{(i - 1) % 6 + 1}")
        pupil.set_password(PUPIL_PASSWORD)
        db.session.add(pupil)
        pupils.append(pupil)
    db.session.commit()

    quiz = Quiz(kind="teacher", title=TEACHER_QUIZ["title"], created_by=teacher.id, allow_retake=True,
                instructions="Read both stories first!")
    for position, (prompt, choices, correct) in enumerate(TEACHER_QUIZ["questions"]):
        q = Question(type="truefalse" if choices == ["True", "False"] else "mcq", prompt=prompt, position=position)
        q.choices = [Choice(text=t, is_correct=(j == correct), position=j) for j, t in enumerate(choices)]
        quiz.questions.append(q)
    db.session.add(quiz)
    db.session.flush()
    db.session.add(QuizAssignment(quiz_id=quiz.id, class_id=school_class.id))
    db.session.commit()

    huminodun = Story.query.filter_by(slug="huminodun").one()
    kinabalu = Story.query.filter_by(slug="kinabalu").one()
    # Each pupil reads a different amount, on a different day, so the charts have something to show.
    for days_ago, (pupil, (_name, hum, kin, accuracy)) in enumerate(zip(pupils, PUPILS)):
        _read(pupil, huminodun, hum, accuracy)
        _read(pupil, kinabalu, kin, accuracy)
        if hum or kin:
            grade_attempt(pupil, quiz, _answers(quiz, accuracy))
        check_badges(pupil)
        _spread_dates(pupil, days_ago * 2)
    db.session.commit()

    # Sample feedback and SUS questionnaires for the Module 9 pages.
    feedback = [
        (pupils[0], "comment", 5, "I like the story about Huminodun!", None, None),
        (pupils[1], "technical", 3, "The sound did not play on my tablet.", huminodun, 4),
        (pupils[2], "content", 4, "Is it Bambazon or Bambarayon?", huminodun, 8),
    ]
    for user, fb_type, rating, message, story, page in feedback:
        db.session.add(Feedback(user_id=user.id, type=fb_type, rating=rating, message=message,
                                story_id=story.id if story else None, page_number=page))

    sus = [
        (pupils[0], "pupil", [5, 1, 5, 2, 4, 1, 5, 1, 5, 2]),
        (pupils[1], "pupil", [4, 2, 4, 3, 4, 2, 4, 2, 4, 3]),
        (pupils[2], "pupil", [5, 2, 4, 2, 5, 2, 4, 1, 5, 1]),
        (teacher, "teacher", [4, 2, 4, 2, 4, 2, 4, 2, 4, 2]),
    ]
    for user, audience, answers in sus:
        db.session.add(SusResponse(user_id=user.id, audience=audience, answers=",".join(map(str, answers)),
                                   score=sus_score(answers)))
    db.session.commit()
    return _credentials()


def _credentials():
    """The demo logins as text, printed in the terminal after `flask --app susuyan demo`."""
    lines = [
        f"Teacher:  username {TEACHER['username']}  password {TEACHER['password']}",
        f"Class:    {CLASS['name']}  join code {CLASS['join_code']}",
        f"Pupils:   murid1 ... murid5 (consent confirmed), murid6 (waiting for consent)  password {PUPIL_PASSWORD}",
    ]
    return "\n".join(lines)
