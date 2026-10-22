from susuyan.models import Term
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


def test_pending_pupil_sees_all_terms(client, demo_story, make_teacher, make_class, make_pupil, login):
    # Nothing is saved for pending pupils, so locking would hide every word forever.
    login(client, make_pupil(make_class(make_teacher()), consent="pending"))
    r = client.get("/encyclopedia")
    assert b"gong" in r.data and b"tapai" in r.data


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
