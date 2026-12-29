from susuyan.decorators import role_required


def test_landing_page_loads(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"Susuyan" in r.data


def test_password_is_hashed(db_session, make_teacher):
    t = make_teacher(password="secret99")
    assert t.password_hash != "secret99"
    assert t.check_password("secret99")
    assert not t.check_password("wrong")


def test_pending_pupil_cannot_be_tracked(make_teacher, make_class, make_pupil):
    c = make_class(make_teacher())
    assert make_pupil(c, consent="pending").can_be_tracked is False
    assert make_pupil(c, consent="confirmed").can_be_tracked is True


def test_teacher_is_never_tracked(make_teacher):
    assert make_teacher().can_be_tracked is False


def test_role_required_blocks_wrong_role(app, make_teacher, make_class, make_pupil):
    @app.route("/_teacher_only")
    @role_required("teacher")
    def teacher_only():
        return "ok"

    client = app.test_client()
    teacher = make_teacher()
    pupil = make_pupil(make_class(teacher))

    with client.session_transaction() as sess:  # log in as the pupil
        sess["_user_id"] = str(pupil.id)
    assert client.get("/_teacher_only").status_code == 403

    with client.session_transaction() as sess:  # now as the teacher
        sess["_user_id"] = str(teacher.id)
    assert client.get("/_teacher_only").status_code == 200


def test_deleting_user_cascades_to_their_data(db_session, make_teacher, make_class, make_pupil):
    from susuyan.models import Feedback, Story, ReadingProgress, User

    pupil = make_pupil(make_class(make_teacher()))
    story = Story(slug="s", title_en="S", title_ms="S", title_kd="S", page_count=1)
    db_session.add(story)
    db_session.flush()
    db_session.add(ReadingProgress(user_id=pupil.id, story_id=story.id, furthest_page=1))
    db_session.add(Feedback(user_id=pupil.id, type="comment", rating=5, message="hi"))
    db_session.commit()

    db_session.delete(pupil)
    db_session.commit()

    assert User.query.filter_by(role="pupil").count() == 0
    assert ReadingProgress.query.count() == 0
    assert Feedback.query.count() == 0


def test_picture_changes_are_noticed_even_with_the_same_date_and_size(client, app, tmp_path):
    """Vercel gives every file the same date, so a same-size edit must still reach browsers with an old copy."""
    import os

    app.config["CONTENT_DIR"] = tmp_path
    (tmp_path / "images").mkdir()
    picture = tmp_path / "images" / "a.svg"

    def save(text):
        picture.write_text(text)
        os.utime(picture, (1540000000, 1540000000))

    save("<svg>blue</svg>")
    old = client.get("/content/a.svg").headers["ETag"]
    assert client.get("/content/a.svg", headers={"If-None-Match": old}).status_code == 304  # unchanged
    save("<svg>pink</svg>")
    r = client.get("/content/a.svg", headers={"If-None-Match": old})
    assert r.status_code == 200 and b"pink" in r.data
    assert client.get("/content/nope.svg").status_code == 404
    assert client.get("/static/js/reader.js").headers["ETag"].count("-") == 0  # code files too
