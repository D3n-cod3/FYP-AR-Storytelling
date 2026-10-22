import pytest

from susuyan.models import Quiz, QuizAssignment, QuizAttempt
from susuyan.services.quiz import pupil_assigned_quizzes

QUIZ_FORM = {
    "title": "Kaamatan quiz",
    "instructions": "Answer all questions.",
    "questions-0-type": "mcq",
    "questions-0-prompt": "What is tapai?",
    "questions-0-explanation": "Tapai is made from rice.",
    "questions-0-choice-0": "A drink made from rice",
    "questions-0-choice-1": "A dance",
    "questions-0-choice-2": "A mountain",
    "questions-0-choice-3": "",
    "questions-0-correct": "0",
    "questions-1-type": "truefalse",
    "questions-1-prompt": "Kaamatan is a harvest festival.",
    "questions-1-explanation": "",
    "questions-1-correct": "true",
}


@pytest.fixture
def teacher(make_teacher):
    return make_teacher()


@pytest.fixture
def school_class(teacher, make_class):
    return make_class(teacher)


@pytest.fixture
def quiz(client, teacher, login):
    login(client, teacher)
    client.post("/teach/quizzes/new", data=QUIZ_FORM)
    client.post("/logout")
    return Quiz.query.filter_by(kind="teacher").one()


def assign(client, teacher, quiz, school_class, login, allow_retake=False):
    login(client, teacher)
    data = {"class_id": str(school_class.id), "due_date": ""}
    if allow_retake:
        data["allow_retake"] = "y"
    client.post(f"/teach/quizzes/{quiz.id}/assign", data=data)
    client.post("/logout")


def correct_answers(quiz):
    return {f"q{q.id}": str(q.correct_choice().id) for q in quiz.questions}


def test_teacher_creates_quiz_with_mcq_and_truefalse(quiz, teacher):
    assert quiz.title == "Kaamatan quiz" and quiz.created_by == teacher.id
    q1, q2 = quiz.questions
    assert q1.type == "mcq" and [c.text for c in q1.choices] == ["A drink made from rice", "A dance", "A mountain"]
    assert q1.correct_choice().text == "A drink made from rice"
    assert q2.type == "truefalse" and [c.text for c in q2.choices] == ["True", "False"]
    assert q2.correct_choice().text == "True"


def test_quiz_validation_requires_one_correct_choice(client, teacher, login):
    login(client, teacher)
    data = {**QUIZ_FORM, "questions-0-correct": "3"}  # points at an empty choice
    r = client.post("/teach/quizzes/new", data=data)
    assert b"Choose which answer is correct" in r.data
    assert Quiz.query.count() == 0


def test_quiz_validation_needs_two_choices(client, teacher, login):
    login(client, teacher)
    data = {**QUIZ_FORM, "questions-0-choice-1": "", "questions-0-choice-2": ""}
    r = client.post("/teach/quizzes/new", data=data)
    assert b"at least 2 answers" in r.data
    assert Quiz.query.count() == 0


def test_quiz_validation_needs_a_question(client, teacher, login):
    login(client, teacher)
    r = client.post("/teach/quizzes/new", data={"title": "Empty"})
    assert b"Add at least one question" in r.data


def test_teacher_edits_quiz(client, quiz, teacher, login):
    login(client, teacher)
    client.post(f"/teach/quizzes/{quiz.id}/edit", data={**QUIZ_FORM, "title": "Renamed"})
    assert quiz.title == "Renamed" and len(quiz.questions) == 2


def test_teacher_cannot_edit_other_teachers_quiz(client, quiz, make_teacher, login):
    login(client, make_teacher())
    assert client.get(f"/teach/quizzes/{quiz.id}/edit").status_code == 404
    assert client.post(f"/teach/quizzes/{quiz.id}/delete").status_code == 404


def test_teacher_cannot_assign_to_other_teachers_class(client, quiz, teacher, make_teacher, make_class, login):
    other_class = make_class(make_teacher())
    login(client, teacher)
    client.post(f"/teach/quizzes/{quiz.id}/assign", data={"class_id": str(other_class.id)})
    assert QuizAssignment.query.count() == 0


def test_assign_quiz_to_class_shows_for_pupil(client, quiz, teacher, school_class, make_pupil, login):
    pupil = make_pupil(school_class)
    assign(client, teacher, quiz, school_class, login)
    assert [q.id for q, _, _ in pupil_assigned_quizzes(pupil)] == [quiz.id]
    login(client, pupil)
    assert b"Kaamatan quiz" in client.get("/quizzes").data


def test_pupil_not_in_class_cannot_take_quiz(client, quiz, teacher, school_class, make_class, make_pupil, login):
    assign(client, teacher, quiz, school_class, login)
    outsider = make_pupil(make_class(teacher))
    login(client, outsider)
    assert client.get(f"/quizzes/{quiz.id}").status_code == 404


def test_pupil_takes_quiz_and_sees_result(client, quiz, teacher, school_class, make_pupil, login):
    pupil = make_pupil(school_class)
    assign(client, teacher, quiz, school_class, login)
    login(client, pupil)
    r = client.post(f"/quizzes/{quiz.id}", data=correct_answers(quiz), follow_redirects=True)
    assert b"2 out of 2" in r.data
    assert QuizAttempt.query.filter_by(user_id=pupil.id).count() == 1


def test_no_retake_when_not_allowed(client, quiz, teacher, school_class, make_pupil, login):
    pupil = make_pupil(school_class)
    assign(client, teacher, quiz, school_class, login)
    login(client, pupil)
    client.post(f"/quizzes/{quiz.id}", data=correct_answers(quiz))
    r = client.get(f"/quizzes/{quiz.id}")
    assert r.status_code == 302 and "/result/" in r.headers["Location"]
    client.post(f"/quizzes/{quiz.id}", data={})
    assert QuizAttempt.query.count() == 1


def test_retake_allowed_best_score_shown(client, quiz, teacher, school_class, make_pupil, login):
    pupil = make_pupil(school_class)
    assign(client, teacher, quiz, school_class, login, allow_retake=True)
    login(client, pupil)
    client.post(f"/quizzes/{quiz.id}", data=correct_answers(quiz))
    client.post(f"/quizzes/{quiz.id}", data={})
    assert QuizAttempt.query.count() == 2
    assert b"Best score: 2 / 2" in client.get("/quizzes").data


def test_result_shows_correct_answers_and_explanations(client, quiz, teacher, school_class, make_pupil, login):
    pupil = make_pupil(school_class)
    assign(client, teacher, quiz, school_class, login)
    login(client, pupil)
    r = client.post(f"/quizzes/{quiz.id}", data={}, follow_redirects=True)
    assert b"The answer is" in r.data and b"Tapai is made from rice." in r.data


def test_pupil_cannot_view_someone_elses_result(client, quiz, teacher, school_class, make_pupil, login):
    a, b = make_pupil(school_class), make_pupil(school_class)
    assign(client, teacher, quiz, school_class, login)
    login(client, a)
    client.post(f"/quizzes/{quiz.id}", data={})
    attempt = QuizAttempt.query.one()
    client.post("/logout")
    login(client, b)
    assert client.get(f"/quizzes/{quiz.id}/result/{attempt.id}").status_code == 404


def test_pending_pupil_gets_feedback_but_nothing_saved(client, quiz, teacher, school_class, make_pupil, login):
    pending = make_pupil(school_class, consent="pending")
    assign(client, teacher, quiz, school_class, login)
    login(client, pending)
    r = client.post(f"/quizzes/{quiz.id}", data=correct_answers(quiz))
    assert r.status_code == 200 and b"2 out of 2" in r.data
    assert QuizAttempt.query.count() == 0


def test_editing_quiz_with_attempts_is_blocked(client, quiz, teacher, school_class, make_pupil, login):
    pupil = make_pupil(school_class)
    assign(client, teacher, quiz, school_class, login)
    login(client, pupil)
    client.post(f"/quizzes/{quiz.id}", data={})
    client.post("/logout")

    login(client, teacher)
    r = client.get(f"/teach/quizzes/{quiz.id}/edit", follow_redirects=True)
    assert b"already has answers" in r.data
    client.post(f"/teach/quizzes/{quiz.id}/edit", data={**QUIZ_FORM, "title": "Changed"})
    assert quiz.title == "Kaamatan quiz"

    client.post(f"/teach/quizzes/{quiz.id}/duplicate")
    copy = Quiz.query.filter(Quiz.id != quiz.id).one()
    assert copy.title == "Kaamatan quiz (copy)" and len(copy.questions) == 2
    assert copy.questions[0].correct_choice().text == "A drink made from rice"


def test_delete_quiz(client, quiz, teacher, login):
    login(client, teacher)
    client.post(f"/teach/quizzes/{quiz.id}/delete")
    assert Quiz.query.filter_by(kind="teacher").count() == 0


def test_new_quiz_page_opens(client, teacher, login):
    login(client, teacher)
    r = client.get("/teach/quizzes/new")
    assert r.status_code == 200 and b'id="q-template"' in r.data
