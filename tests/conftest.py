"""Shared test fixtures.

Every test gets a fresh in-memory database, so tests never affect each other
or the real database in instance/susuyan.db.
"""
import itertools

import pytest
from flask import g

from susuyan import create_app
from susuyan.config import TestConfig
from susuyan.extensions import db
from susuyan.models import SchoolClass, User

_counter = itertools.count(1)


@pytest.fixture(autouse=True)
def fast_password_hashing(monkeypatch):
    """Secure password hashing is deliberately slow; tests use a quick setting instead."""
    from werkzeug.security import generate_password_hash

    import susuyan.models

    monkeypatch.setattr(
        susuyan.models, "generate_password_hash",
        lambda pw: generate_password_hash(pw, method="pbkdf2:sha256:1000"),
    )


@pytest.fixture
def app():
    app = create_app(TestConfig)

    # Tests keep one app context open, so Flask's `g` would otherwise remember the
    # logged-in user from the previous request. Clear it so each request loads its own user.
    @app.before_request
    def _forget_cached_user():
        g.pop("_login_user", None)

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def runner(app):
    return app.test_cli_runner()


@pytest.fixture
def db_session(app):
    return db.session


@pytest.fixture
def demo_story(app):
    """Seeds tests/fixtures/content: one 4-page story 'demo', checkpoint after page 2,
    term t1 on page 1 and t2 on page 3."""
    from pathlib import Path

    from susuyan.models import Story
    from susuyan.services.seed import load_content

    load_content(Path(__file__).parent / "fixtures" / "content")
    return Story.query.filter_by(slug="demo").one()


@pytest.fixture
def pupil(make_teacher, make_class, make_pupil):
    """A confirmed (trackable) pupil."""
    return make_pupil(make_class(make_teacher()))


@pytest.fixture
def make_teacher(app):
    def _make(password="pass1234", **kw):
        n = next(_counter)
        kw.setdefault("display_name", f"Teacher {n}")
        kw.setdefault("username", f"teacher{n}")
        kw.setdefault("email", f"teacher{n}@school.test")
        user = User(role="teacher", **kw)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user

    return _make


@pytest.fixture
def make_class(app):
    def _make(teacher, **kw):
        n = next(_counter)
        kw.setdefault("name", f"Class {n}")
        kw.setdefault("join_code", f"C{n:05d}")
        school_class = SchoolClass(teacher_id=teacher.id, **kw)
        db.session.add(school_class)
        db.session.commit()
        return school_class

    return _make


@pytest.fixture
def make_pupil(app):
    def _make(school_class, consent="confirmed", password="pass1234", **kw):
        n = next(_counter)
        kw.setdefault("display_name", f"Pupil {n}")
        kw.setdefault("username", f"pupil{n}")
        user = User(role="pupil", class_id=school_class.id, consent_status=consent, **kw)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user

    return _make


@pytest.fixture
def login():
    def _login(client, user, password="pass1234"):
        return client.post("/login", data={"username": user.username, "password": password})

    return _login


@pytest.fixture
def finish_story():
    """Reads a whole story as a pupil, answering its checkpoints on the way."""
    from susuyan.services.progress import checkpoint_pages, get_progress, record_page_read

    def _finish(pupil, story):
        for n in range(1, story.page_count + 1):
            record_page_read(pupil, story, n)
            if n in checkpoint_pages(story):
                get_progress(pupil, story).mark_passed(n)
                db.session.commit()
        assert get_progress(pupil, story).completed_at is not None

    return _finish
