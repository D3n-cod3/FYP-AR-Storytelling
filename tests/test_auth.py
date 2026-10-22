from susuyan.models import User

PUPIL_FORM = {
    "display_name": "Ana", "username": "ana", "password": "pass1234",
    "confirm": "pass1234", "join_code": "KDN4A7", "assent": "y",
}


def test_teacher_register_then_login(client):
    r = client.post("/register/teacher", data={
        "display_name": "Cikgu Rina", "username": "rina", "email": "rina@school.edu.my",
        "password": "pass1234", "confirm": "pass1234",
    })
    assert r.status_code == 302
    t = User.query.filter_by(username="rina").one()
    assert t.role == "teacher" and t.consent_status is None

    client.post("/logout")
    r = client.post("/login", data={"username": "rina", "password": "pass1234"})
    assert r.status_code == 302 and r.headers["Location"].endswith("/teacher")


def test_pupil_register_with_join_code_is_pending(client, make_teacher, make_class):
    c = make_class(make_teacher(), join_code="KDN4A7")
    r = client.post("/register/pupil", data=PUPIL_FORM)
    assert r.status_code == 302
    u = User.query.filter_by(username="ana").one()
    assert u.role == "pupil"
    assert u.class_id == c.id
    assert u.consent_status == "pending"
    assert u.email is None


def test_pupil_register_join_code_normalised(client, make_teacher, make_class):
    c = make_class(make_teacher(), join_code="KDN4A7")
    client.post("/register/pupil", data={**PUPIL_FORM, "join_code": " kdn4a7 "})
    assert User.query.filter_by(username="ana").one().class_id == c.id


def test_pupil_register_bad_join_code_rejected(client, make_teacher, make_class):
    make_class(make_teacher(), join_code="KDN4A7")
    r = client.post("/register/pupil", data={**PUPIL_FORM, "join_code": "ZZZZZZ"})
    assert b"Class code not found" in r.data
    assert User.query.filter_by(username="ana").count() == 0


def test_pupil_register_requires_assent(client, make_teacher, make_class):
    make_class(make_teacher(), join_code="KDN4A7")
    data = {k: v for k, v in PUPIL_FORM.items() if k != "assent"}
    client.post("/register/pupil", data=data)
    assert User.query.filter_by(username="ana").count() == 0


def test_duplicate_username_rejected(client, make_teacher, make_class, make_pupil):
    c = make_class(make_teacher(), join_code="KDN4A7")
    make_pupil(c, username="ana")
    r = client.post("/register/pupil", data=PUPIL_FORM)
    assert b"already taken" in r.data
    assert User.query.filter_by(username="ana").count() == 1


def test_username_stored_lowercase_and_login_case_insensitive(client, make_teacher, make_class):
    make_class(make_teacher(), join_code="KDN4A7")
    client.post("/register/pupil", data={**PUPIL_FORM, "username": "Ana"})
    assert User.query.filter_by(username="ana").count() == 1
    client.post("/logout")
    r = client.post("/login", data={"username": "ANA", "password": "pass1234"})
    assert r.headers["Location"].endswith("/home")


def test_wrong_password_login_fails(client, make_teacher):
    t = make_teacher()
    r = client.post("/login", data={"username": t.username, "password": "nope"})
    assert r.status_code == 200
    assert b"Wrong username or password" in r.data


def test_not_logged_in_redirects_to_login(client):
    r = client.get("/classes")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_pupil_cannot_open_teacher_pages(client, make_teacher, make_class, make_pupil, login):
    pupil = make_pupil(make_class(make_teacher()))
    login(client, pupil)
    assert client.get("/classes").status_code == 403


def test_profile_change_display_name_and_avatar(client, make_teacher, make_class, make_pupil, login):
    pupil = make_pupil(make_class(make_teacher()))
    login(client, pupil)
    client.post("/profile", data={"display_name": "Bunga", "avatar": "a3"})
    assert pupil.display_name == "Bunga" and pupil.avatar == "a3"


def test_profile_change_password_needs_current(client, make_teacher, login):
    t = make_teacher()
    login(client, t)
    client.post("/profile", data={"display_name": t.display_name, "avatar": "a1",
                                  "current_password": "wrong", "new_password": "newpass99"})
    assert t.check_password("pass1234")
    client.post("/profile", data={"display_name": t.display_name, "avatar": "a1",
                                  "current_password": "pass1234", "new_password": "newpass99"})
    assert t.check_password("newpass99")


def test_pending_pupil_login_not_recorded(client, make_teacher, make_class, make_pupil, login):
    pending = make_pupil(make_class(make_teacher()), consent="pending")
    login(client, pending)
    assert pending.last_active_at is None


def test_join_code_with_space_inside(client, make_teacher, make_class):
    c = make_class(make_teacher(), join_code="KDN4A7")
    client.post("/register/pupil", data={**PUPIL_FORM, "join_code": "kdn 4a7"})
    assert User.query.filter_by(username="ana").one().class_id == c.id


def test_csrf_protection_is_on_outside_tests(make_teacher, make_class, make_pupil):
    """With CSRF switched on (as in the real app), posts without a token are refused."""
    from susuyan import create_app
    from susuyan.config import TestConfig

    class CsrfConfig(TestConfig):
        WTF_CSRF_ENABLED = True

    app = create_app(CsrfConfig)
    client = app.test_client()
    assert client.post("/login", data={"username": "x", "password": "y"}).status_code == 400
    assert client.post("/api/reader-lang", json={"lang": "ms"}).status_code == 400
    # With the token from the page, the login form works.
    import re
    page = client.get("/login").data.decode()
    token = re.search(r'name="csrf_token" type="hidden" value="([^"]+)"', page).group(1)
    assert client.post("/login", data={"username": "x", "password": "y", "csrf_token": token}).status_code == 200
