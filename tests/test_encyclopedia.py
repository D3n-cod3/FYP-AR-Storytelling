import pytest

from susuyan.models import CollectedTerm, ReadingProgress, Term
from susuyan.services.progress import collect_term


def test_locked_terms_show_as_locked(client, demo_story, pupil, login):
    login(client, pupil)
    r = client.get("/encyclopedia")
    assert r.status_code == 200
    assert b"Find me in" in r.data
    assert b"tapai" not in r.data  # locked words are hidden
    assert b"You have collected 0 of 2 words" in r.data


def test_collected_term_visible(client, demo_story, pupil, login):
    collect_term(pupil, Term.query.filter_by(slug="t2").one())
    login(client, pupil)
    r = client.get("/encyclopedia")
    assert b"tapai" in r.data
    assert b"You have collected 1 of 2 words" in r.data


def test_collected_term_detail(client, demo_story, pupil, login):
    collect_term(pupil, Term.query.filter_by(slug="t2").one())
    login(client, pupil)
    r = client.get("/encyclopedia/t2")
    assert r.status_code == 200
    assert b"Served at Kaamatan." in r.data and b"ta-pai" in r.data
    assert b"/stories/demo/3" in r.data  # link back to the story page


def test_locked_term_detail_redirects_for_pupil(client, demo_story, pupil, login):
    login(client, pupil)
    r = client.get("/encyclopedia/t2")
    assert r.status_code == 302 and r.headers["Location"].endswith("/encyclopedia")


def test_unknown_term_404(client, demo_story, pupil, login):
    login(client, pupil)
    assert client.get("/encyclopedia/nope").status_code == 404


def test_teacher_sees_all_terms_unlocked(client, demo_story, make_teacher, login):
    login(client, make_teacher())
    r = client.get("/encyclopedia")
    assert b"gong" in r.data and b"tapai" in r.data and b"Find me in" not in r.data


@pytest.fixture
def pending(make_teacher, make_class, make_pupil):
    """A pupil whose parental consent hasn't been confirmed yet: nothing may be saved about them."""
    return make_pupil(make_class(make_teacher()), consent="pending")


def test_pending_pupil_starts_with_all_words_locked(client, demo_story, pending, login):
    login(client, pending)
    r = client.get("/encyclopedia")
    assert b"gong" not in r.data and b"tapai" not in r.data
    assert b"You have collected 0 of 2 words" in r.data
    assert client.get("/encyclopedia/t1").status_code == 302


def test_pending_pupil_unlocks_words_by_reading_without_saving(client, demo_story, pending, login):
    login(client, pending)
    client.get("/stories/demo/1")
    r = client.get("/encyclopedia")
    assert b"gong" in r.data and b"tapai" not in r.data
    assert b"You have collected 1 of 2 words" in r.data
    assert client.get("/encyclopedia/t1").status_code == 200
    assert b"1 of 2" in client.get("/home").data
    # Privacy rule: nothing goes into the database before consent.
    assert CollectedTerm.query.count() == 0 and ReadingProgress.query.count() == 0


def test_pending_pupil_unlocks_words_in_ar_and_by_tapping(client, demo_story, pending, login):
    login(client, pending)
    assert client.post("/api/ar/stories/demo/pages/1/read").get_json()["new_terms"] == ["t1"]
    assert client.post("/api/ar/stories/demo/pages/1/read").get_json()["new_terms"] == []
    assert client.post("/api/terms/t2/collect").get_json() == {"new": True}
    assert client.post("/api/terms/t2/collect").get_json() == {"new": False}
    assert b"You have collected 2 of 2 words" in client.get("/encyclopedia").data
    assert CollectedTerm.query.count() == 0


def test_pending_words_are_forgotten_on_logout_and_not_shared(client, demo_story, pending, make_pupil, login):
    login(client, pending)
    client.get("/stories/demo/1")
    # Another pupil logging in on the same browser doesn't get the first pupil's words.
    login(client, make_pupil(pending.school_class, consent="pending"))
    assert b"You have collected 0 of 2 words" in client.get("/encyclopedia").data
    client.get("/stories/demo/1")
    client.post("/logout")
    with client.session_transaction() as s:
        assert "visit_words" not in s


def test_filter_by_category_and_search(client, demo_story, make_teacher, login):
    login(client, make_teacher())
    r = client.get("/encyclopedia?category=food")
    assert b"tapai" in r.data and b">gong<" not in r.data
    r = client.get("/encyclopedia?q=gon")
    assert b"gong" in r.data and b"tapai" not in r.data
    r = client.get("/encyclopedia?story=demo")
    assert b"gong" in r.data and b"tapai" in r.data


def test_term_who_lists_only_own_pupils(client, demo_story, make_teacher, make_class, make_pupil, login):
    term = Term.query.filter_by(slug="t1").one()
    me = make_teacher()
    mine = make_pupil(make_class(me), display_name="Mine")
    theirs = make_pupil(make_class(make_teacher()), display_name="Theirs")
    collect_term(mine, term)
    collect_term(theirs, term)
    login(client, me)
    r = client.get("/encyclopedia/t1/who")
    assert b"Mine" in r.data and b"Theirs" not in r.data


def test_term_who_teacher_only(client, demo_story, pupil, login):
    login(client, pupil)
    assert client.get("/encyclopedia/t1/who").status_code == 403
