from susuyan.models import Quiz, UserBadge


def test_home_shows_progress_and_locked_badges(client, demo_story, pupil, login):
    login(client, pupil)
    client.get("/stories/demo/1")
    r = client.get("/home")
    assert r.status_code == 200
    assert b"Demo Story" in r.data
    assert b"First Steps" in r.data
    assert b"How to earn" in r.data
    assert b"1 of 2" in r.data  # words collected


def test_reading_first_page_awards_badge_and_celebrates(client, demo_story, pupil, login):
    login(client, pupil)
    r = client.get("/stories/demo/1")
    assert UserBadge.query.count() == 1
    assert b"First Steps" in r.data  # passed to the celebration pop-up


def test_checkpoint_result_celebrates_sharp_mind(client, demo_story, pupil, login):
    login(client, pupil)
    client.get("/stories/demo/1")
    client.get("/stories/demo/2")
    quiz = Quiz.query.filter_by(kind="checkpoint").one()
    data = {f"q{q.id}": str(q.correct_choice().id) for q in quiz.questions}
    r = client.post("/stories/demo/2/checkpoint", data=data)
    assert b"Sharp Mind" in r.data


def test_pending_pupil_home_banner(client, demo_story, make_teacher, make_class, make_pupil, login):
    login(client, make_pupil(make_class(make_teacher()), consent="pending"))
    r = client.get("/home")
    assert b"Your teacher will turn on progress saving soon" in r.data
