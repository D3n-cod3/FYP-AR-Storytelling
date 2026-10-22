from susuyan.models import Feedback, SusResponse


def sus_form(values):
    return {f"item{i + 1}": str(v) for i, v in enumerate(values)}


def test_pupil_feedback_attaches_story_page(client, demo_story, pupil, login):
    login(client, pupil)
    r = client.get("/feedback/new?story=demo&page=3")
    assert b"Demo Story" in r.data and b"page 3" in r.data
    client.post("/feedback/new?story=demo&page=3", data={"type": "content", "rating": "4", "message": "Typo here"})
    fb = Feedback.query.one()
    assert fb.story_id == demo_story.id and fb.page_number == 3 and fb.type == "content"
    assert fb.rating == 4 and fb.message == "Typo here" and fb.status == "new"


def test_pupil_feedback_message_optional(client, pupil, login):
    login(client, pupil)
    client.post("/feedback/new", data={"type": "comment", "rating": "5", "message": ""})
    assert Feedback.query.count() == 1


def test_teacher_feedback_message_required(client, make_teacher, login):
    login(client, make_teacher())
    r = client.post("/feedback/new", data={"type": "suggestion", "rating": "3", "message": ""})
    assert Feedback.query.count() == 0 and b"Please write your message" in r.data


def test_pupil_feedback_message_too_long_rejected(client, pupil, login):
    login(client, pupil)
    r = client.post("/feedback/new", data={"type": "comment", "rating": "5", "message": "x" * 501})
    assert Feedback.query.count() == 0 and b"500" in r.data


def test_feedback_bad_type_or_rating_rejected(client, pupil, login):
    login(client, pupil)
    client.post("/feedback/new", data={"type": "hack", "rating": "9"})
    assert Feedback.query.count() == 0


def test_pending_pupil_feedback_not_stored(client, make_teacher, make_class, make_pupil, login):
    login(client, make_pupil(make_class(make_teacher()), consent="pending"))
    r = client.post("/feedback/new", data={"type": "comment", "rating": "5"}, follow_redirects=True)
    assert b"Thank you" in r.data
    assert Feedback.query.count() == 0


def test_teacher_sees_all_feedback_and_filters(client, pupil, make_teacher, login, db_session):
    db_session.add(Feedback(user_id=pupil.id, type="technical", rating=2, message="Button broken"))
    db_session.add(Feedback(user_id=pupil.id, type="comment", rating=5, message="Love it", status="resolved"))
    db_session.commit()
    login(client, make_teacher())  # a different teacher still sees everything (one school)
    r = client.get("/feedback/review")
    assert b"Button broken" in r.data and b"Love it" in r.data
    r = client.get("/feedback/review?type=technical")
    assert b"Button broken" in r.data and b"Love it" not in r.data
    r = client.get("/feedback/review?status=resolved")
    assert b"Love it" in r.data and b"Button broken" not in r.data


def test_teacher_sets_status_and_response(client, pupil, make_teacher, login, db_session):
    fb = Feedback(user_id=pupil.id, type="technical", rating=2, message="Button broken")
    db_session.add(fb)
    db_session.commit()
    login(client, make_teacher())
    client.post(f"/feedback/{fb.id}/status", data={"status": "resolved", "response": "Fixed, thanks!"})
    assert fb.status == "resolved" and fb.response == "Fixed, thanks!"
    client.post(f"/feedback/{fb.id}/status", data={"status": "bogus"})
    assert fb.status == "resolved"


def test_pupil_cannot_open_review(client, pupil, login):
    login(client, pupil)
    assert client.get("/feedback/review").status_code == 403


def test_pupil_gets_child_friendly_sus(client, pupil, login):
    login(client, pupil)
    r = client.get("/sus")
    assert b"I would like to use Susuyan again." in r.data
    client.post("/sus", data=sus_form([5, 1] * 5))
    resp = SusResponse.query.one()
    assert resp.audience == "pupil" and resp.score == 100.0


def test_teacher_gets_standard_sus(client, make_teacher, login):
    login(client, make_teacher())
    assert b"I think that I would like to use this system frequently." in client.get("/sus").data
    client.post("/sus", data=sus_form([3] * 10))
    assert SusResponse.query.one().audience == "teacher"


def test_sus_resubmit_replaces(client, pupil, login):
    login(client, pupil)
    client.post("/sus", data=sus_form([3] * 10))
    client.post("/sus", data=sus_form([5, 1] * 5))
    assert SusResponse.query.count() == 1 and SusResponse.query.one().score == 100.0


def test_sus_incomplete_rejected(client, pupil, login):
    login(client, pupil)
    r = client.post("/sus", data=sus_form([3] * 9))
    assert SusResponse.query.count() == 0 and b"answer all 10" in r.data


def test_pending_pupil_sus_not_stored(client, make_teacher, make_class, make_pupil, login):
    login(client, make_pupil(make_class(make_teacher()), consent="pending"))
    client.post("/sus", data=sus_form([3] * 10))
    assert SusResponse.query.count() == 0


def test_sus_results_split_by_audience(client, pupil, make_teacher, login, db_session):
    t = make_teacher()
    db_session.add(SusResponse(user_id=pupil.id, audience="pupil", answers="5,1,5,1,5,1,5,1,5,1", score=100.0))
    db_session.add(SusResponse(user_id=t.id, audience="teacher", answers="3,3,3,3,3,3,3,3,3,3", score=50.0))
    db_session.commit()
    login(client, t)
    r = client.get("/sus/results")
    assert b"100.0" in r.data and b"50.0" in r.data
    csv = client.get("/sus/results.csv")
    assert csv.mimetype == "text/csv" and pupil.display_name.encode() not in csv.data
    assert b"audience,score" in csv.data


def test_reader_report_link(client, demo_story, pupil, login):
    login(client, pupil)
    r = client.get("/stories/demo/1")
    assert b"/feedback/new?story=demo&amp;page=1" in r.data
