import re

from susuyan.models import Feedback, ReadingProgress, SchoolClass, Story, User
from susuyan.services.codes import JOIN_CODE_ALPHABET, generate_join_code, normalise_join_code


def test_generate_join_code_format(app):
    code = generate_join_code()
    assert len(code) == 6 and all(ch in JOIN_CODE_ALPHABET for ch in code)


def test_normalise_join_code():
    assert normalise_join_code("  kdn4a7 ") == "KDN4A7"
    assert normalise_join_code(None) == ""


def test_create_class_generates_join_code(client, make_teacher, login):
    t = make_teacher()
    login(client, t)
    client.post("/classes", data={"name": "4 Bestari"})
    c = SchoolClass.query.filter_by(name="4 Bestari").one()
    assert c.teacher_id == t.id
    assert re.fullmatch(f"[{JOIN_CODE_ALPHABET}]{{6}}", c.join_code)


def test_class_detail_lists_pupils(client, make_teacher, make_class, make_pupil, login):
    t = make_teacher()
    c = make_class(t)
    make_pupil(c, display_name="Ana", consent="pending")
    login(client, t)
    r = client.get(f"/classes/{c.id}")
    assert b"Ana" in r.data and b"Consent received" in r.data


def test_teacher_confirms_consent(client, make_teacher, make_class, make_pupil, login):
    t = make_teacher()
    c = make_class(t)
    p = make_pupil(c, consent="pending")
    login(client, t)
    client.post(f"/classes/{c.id}/pupils/{p.id}/consent")
    assert p.consent_status == "confirmed"


def test_teacher_resets_pupil_password(client, make_teacher, make_class, make_pupil, login):
    t = make_teacher()
    c = make_class(t)
    p = make_pupil(c)
    login(client, t)
    r = client.post(f"/classes/{c.id}/pupils/{p.id}/reset-password", follow_redirects=True)
    new_pw = re.search(rb"New password for .*?: <strong>(\w{8})</strong>", r.data).group(1).decode()
    assert p.check_password(new_pw)
    assert not p.check_password("pass1234")


def test_delete_pupil_removes_their_data(client, db_session, make_teacher, make_class, make_pupil, login):
    t = make_teacher()
    c = make_class(t)
    p = make_pupil(c)
    story = Story(slug="s", title_en="S", title_ms="S", title_kd="S", page_count=1)
    db_session.add(story)
    db_session.flush()
    db_session.add(ReadingProgress(user_id=p.id, story_id=story.id, furthest_page=1))
    db_session.add(Feedback(user_id=p.id, type="comment", rating=4))
    db_session.commit()
    pid = p.id

    login(client, t)
    client.post(f"/classes/{c.id}/pupils/{pid}/delete")

    assert db_session.get(User, pid) is None
    assert ReadingProgress.query.count() == 0
    assert Feedback.query.count() == 0


def test_delete_class_deletes_its_pupils(client, db_session, make_teacher, make_class, make_pupil, login):
    t = make_teacher()
    c = make_class(t)
    make_pupil(c)
    make_pupil(c)
    login(client, t)
    client.post(f"/classes/{c.id}/delete")
    assert SchoolClass.query.count() == 0
    assert User.query.filter_by(role="pupil").count() == 0


def test_teacher_cannot_view_other_teachers_class(client, make_teacher, make_class, make_pupil, login):
    owner = make_teacher()
    c = make_class(owner)
    p = make_pupil(c, consent="pending")
    login(client, make_teacher())
    assert client.get(f"/classes/{c.id}").status_code == 404
    assert client.post(f"/classes/{c.id}/pupils/{p.id}/consent").status_code == 404
    assert p.consent_status == "pending"


def test_teacher_cannot_act_on_pupil_from_other_class(client, make_teacher, make_class, make_pupil, login):
    t = make_teacher()
    mine = make_class(t)
    other_pupil = make_pupil(make_class(make_teacher()), consent="pending")
    login(client, t)
    assert client.post(f"/classes/{mine.id}/pupils/{other_pupil.id}/consent").status_code == 404


def test_delete_pupil_with_quiz_attempts(client, demo_story, make_teacher, make_class, make_pupil, login):
    from susuyan.models import AttemptAnswer, Quiz, QuizAttempt
    from susuyan.services.quiz import grade_attempt

    t = make_teacher()
    c = make_class(t)
    p = make_pupil(c)
    grade_attempt(p, Quiz.query.filter_by(kind="checkpoint").one(), {})
    pid = p.id
    login(client, t)
    r = client.post(f"/classes/{c.id}/pupils/{pid}/delete")
    assert r.status_code == 302
    assert QuizAttempt.query.count() == 0 and AttemptAnswer.query.count() == 0


def test_delete_class_with_quiz_attempts(client, demo_story, make_teacher, make_class, make_pupil, login):
    from susuyan.models import AttemptAnswer, Quiz
    from susuyan.services.quiz import grade_attempt

    t = make_teacher()
    c = make_class(t)
    grade_attempt(make_pupil(c), Quiz.query.filter_by(kind="checkpoint").one(), {})
    login(client, t)
    assert client.post(f"/classes/{c.id}/delete").status_code == 302
    assert SchoolClass.query.count() == 0 and AttemptAnswer.query.count() == 0
