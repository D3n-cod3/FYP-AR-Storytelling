import pytest

from susuyan.models import Quiz
from susuyan.services.progress import get_progress
from susuyan.services.quiz import best_attempt


@pytest.fixture
def at_checkpoint(client, demo_story, pupil, login):
    """Logged-in pupil who has read pages 1 and 2 (checkpoint after page 2 is next)."""
    login(client, pupil)
    client.get("/stories/demo/1")
    client.get("/stories/demo/2")
    return Quiz.query.filter_by(kind="checkpoint").one()


def answers(quiz, correct=True):
    data = {}
    for q in quiz.questions:
        choice = next(c for c in q.choices if c.is_correct == correct)
        data[f"q{q.id}"] = str(choice.id)
    return data


def test_checkpoint_page_shows_questions(client, at_checkpoint):
    r = client.get("/stories/demo/2/checkpoint")
    assert r.status_code == 200 and b"Q one?" in r.data and b"Also wrong" in r.data


def test_checkpoint_shows_malay_when_selected(client, at_checkpoint, pupil):
    client.post("/api/reader-lang", json={"lang": "ms"})
    r = client.get("/stories/demo/2/checkpoint")
    assert b"S satu?" in r.data


def test_checkpoint_not_on_this_page_404(client, at_checkpoint):
    assert client.get("/stories/demo/1/checkpoint").status_code == 404


def test_checkpoint_before_reaching_page_redirects(client, demo_story, pupil, login):
    login(client, pupil)
    r = client.get("/stories/demo/2/checkpoint")
    assert r.status_code == 302 and r.headers["Location"].endswith("/stories/demo/1")


def test_checkpoint_result_shows_feedback(client, at_checkpoint):
    r = client.post("/stories/demo/2/checkpoint", data=answers(at_checkpoint, correct=False))
    assert r.status_code == 200
    assert b"Because." in r.data  # explanation shown
    assert b"Try again" in r.data
    assert b"/stories/demo/3" in r.data  # continue link


def test_checkpoint_pass_unlocks_next_page(client, at_checkpoint, demo_story, pupil):
    client.post("/stories/demo/2/checkpoint", data=answers(at_checkpoint, correct=False))
    assert get_progress(pupil, demo_story).passed(2)
    assert client.get("/stories/demo/3").status_code == 200


def test_checkpoint_stars_keep_best(client, at_checkpoint, pupil):
    client.post("/stories/demo/2/checkpoint", data=answers(at_checkpoint, correct=True))
    client.post("/stories/demo/2/checkpoint", data=answers(at_checkpoint, correct=False))
    assert best_attempt(pupil, at_checkpoint).stars == 3


def test_three_stars_shown_for_all_correct(client, at_checkpoint):
    r = client.post("/stories/demo/2/checkpoint", data=answers(at_checkpoint, correct=True))
    assert b'aria-label="3 stars"' in r.data


def test_reader_asks_the_checkpoint_again_until_the_story_is_finished(client, at_checkpoint):
    # Going back in an unfinished story asks the quiz again (extra practice).
    client.post("/stories/demo/2/checkpoint", data=answers(at_checkpoint))
    r = client.get("/stories/demo/2")
    assert b'data-next-url="/stories/demo/2/checkpoint"' in r.data


def test_answered_checkpoint_still_lets_the_reader_jump_ahead(client, at_checkpoint):
    # Answering once is still what unlocks the pages after it.
    client.post("/stories/demo/2/checkpoint", data=answers(at_checkpoint))
    assert client.get("/stories/demo/3").status_code == 200


def test_garbage_form_values_do_not_crash(client, at_checkpoint):
    q = at_checkpoint.questions[0]
    r = client.post("/stories/demo/2/checkpoint", data={f"q{q.id}": "abc", "qxyz": "1"})
    assert r.status_code == 200


def test_teacher_can_skip_the_quiz(client, demo_story, make_teacher, login):
    login(client, make_teacher())
    r = client.get("/stories/demo/2/checkpoint")
    assert b"Skip quiz" in r.data and b'href="/stories/demo/3"' in r.data


def test_pupils_cannot_skip_the_quiz(client, at_checkpoint, make_teacher, make_class, make_pupil, login):
    assert b"Skip quiz" not in client.get("/stories/demo/2/checkpoint").data
    # Nor can a pupil who is still waiting for consent.
    login(client, make_pupil(make_class(make_teacher()), consent="pending"))
    assert b"Skip quiz" not in client.get("/stories/demo/2/checkpoint").data
