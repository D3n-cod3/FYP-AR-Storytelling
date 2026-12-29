from susuyan.models import CollectedTerm
from susuyan.services.progress import get_progress


def test_library_lists_stories(client, demo_story, pupil, login):
    login(client, pupil)
    r = client.get("/stories")
    assert r.status_code == 200 and b"Demo Story" in r.data


def test_reader_shows_page_and_records_progress(client, demo_story, pupil, login):
    login(client, pupil)
    r = client.get("/stories/demo/1")
    assert r.status_code == 200
    assert b"Page one about the" in r.data
    assert b'data-slug="t1"' in r.data  # term highlighted
    assert get_progress(pupil, demo_story).furthest_page == 1


def test_reader_redirects_when_skipping_ahead(client, demo_story, pupil, login):
    login(client, pupil)
    client.get("/stories/demo/1")
    r = client.get("/stories/demo/4")
    assert r.status_code == 302 and r.headers["Location"].endswith("/stories/demo/2")


def test_reader_blocks_page_past_checkpoint(client, demo_story, pupil, login):
    login(client, pupil)
    client.get("/stories/demo/1")
    client.get("/stories/demo/2")
    r = client.get("/stories/demo/3")
    assert r.status_code == 302 and r.headers["Location"].endswith("/stories/demo/2/checkpoint")
    assert get_progress(pupil, demo_story).furthest_page == 2


def test_reader_404_out_of_range(client, demo_story, pupil, login):
    login(client, pupil)
    assert client.get("/stories/demo/99").status_code == 404
    assert client.get("/stories/demo/0").status_code == 404
    assert client.get("/stories/nope/1").status_code == 404


def test_resume_redirects_to_furthest_page(client, demo_story, pupil, login):
    login(client, pupil)
    assert client.get("/stories/demo").headers["Location"].endswith("/stories/demo/1")
    client.get("/stories/demo/1")
    client.get("/stories/demo/2")
    assert client.get("/stories/demo").headers["Location"].endswith("/stories/demo/2")


def test_next_button_goes_to_checkpoint(client, demo_story, pupil, login):
    login(client, pupil)
    client.get("/stories/demo/1")
    r = client.get("/stories/demo/2")
    assert b'data-next-url="/stories/demo/2/checkpoint"' in r.data


def test_reader_shows_selected_language(client, demo_story, pupil, login):
    login(client, pupil)
    client.post("/api/reader-lang", json={"lang": "ms"})
    assert pupil.reader_lang == "ms"
    r = client.get("/stories/demo/1")
    assert b"Halaman satu tentang" in r.data


def test_reader_lang_rejects_unknown(client, demo_story, pupil, login):
    login(client, pupil)
    assert client.post("/api/reader-lang", json={"lang": "fr"}).status_code == 400
    assert pupil.reader_lang == "en"


def test_kd_missing_shows_notice(client, demo_story, pupil, login):
    login(client, pupil)
    client.post("/api/reader-lang", json={"lang": "kd"})
    r = client.get("/stories/demo/1")
    assert b"KadazanDusun text coming soon" in r.data
    assert b"Page one about the" in r.data


def test_collect_term_api(client, demo_story, pupil, login):
    login(client, pupil)
    assert client.post("/api/terms/t2/collect").get_json() == {"new": True}
    assert client.post("/api/terms/t2/collect").get_json() == {"new": False}
    assert CollectedTerm.query.count() == 1


def test_collect_term_api_unknown_term_404(client, demo_story, pupil, login):
    login(client, pupil)
    assert client.post("/api/terms/nope/collect").status_code == 404


def test_teacher_can_preview_any_page_without_recording(client, demo_story, make_teacher, login):
    t = make_teacher()
    login(client, t)
    assert client.get("/stories/demo/4").status_code == 200


def test_story_pages_require_login(client, demo_story):
    assert client.get("/stories/demo/1").status_code == 302


def test_finished_story_reads_again_from_page_1_without_quizzes(client, demo_story, pupil, login, finish_story):
    finish_story(pupil, demo_story)
    login(client, pupil)
    assert client.get("/stories/demo").headers["Location"].endswith("/stories/demo/1")
    assert b"Read again" in client.get("/stories").data
    r = client.get("/stories/demo/2")  # the checkpoint page: Next goes straight on
    assert b'data-next-url="/stories/demo/3"' in r.data and b"Quiz time" not in r.data
    # Still finished, and still starts from page 1 if they stop halfway through re-reading.
    assert get_progress(pupil, demo_story).furthest_page == 4
    assert client.get("/stories/demo").headers["Location"].endswith("/stories/demo/1")


def test_finished_story_still_asks_a_quiz_that_was_never_answered(client, demo_story, pupil, login, finish_story):
    finish_story(pupil, demo_story)
    get_progress(pupil, demo_story).checkpoints_passed = ""
    login(client, pupil)
    assert b'data-next-url="/stories/demo/2/checkpoint"' in client.get("/stories/demo/2").data
