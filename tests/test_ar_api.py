"""Module 7: the JSON API used by the AR storybook. It must follow exactly the same rules as the website reader."""
from susuyan.models import QuizAttempt, ReadingProgress
from susuyan.services.progress import record_page_read


def get_json(client, url):
    r = client.get(url)
    assert r.status_code == 200, (url, r.status_code)
    return r.get_json()


# ------------------------------------------------------------------ story list and story content
def test_story_list(client, login, pupil, demo_story):
    login(client, pupil)
    stories = get_json(client, "/api/ar/stories")["stories"]
    assert [s["slug"] for s in stories] == ["demo"]
    assert stories[0]["page_count"] == 4
    assert stories[0]["title"]["ms"] == "Cerita Demo"
    assert stories[0]["furthest_page"] == 0 and stories[0]["completed"] is False


def test_story_content_for_a_new_pupil(client, login, pupil, demo_story):
    login(client, pupil)
    story = get_json(client, "/api/ar/stories/demo")
    assert story["tracked"] is True
    assert story["allowed_page"] == 1 and story["start_page"] == 1
    pages = {p["number"]: p for p in story["pages"]}
    assert len(pages) == 4
    assert pages[2]["checkpoint"] is True and pages[1]["checkpoint"] is False
    assert pages[1]["terms"] == ["t1"]
    assert pages[1]["kd_missing"] is True
    assert pages[1]["text"]["ms"] == "Halaman satu tentang gong."
    assert pages[1]["narration"]["en"]["type"] == "tts"
    assert pages[1]["narration"]["kd"]["type"] == "none"
    assert story["terms"]["t1"]["url"] == "/encyclopedia/t1"
    assert story["terms"]["t1"]["meaning"] == {"en": "A metal drum", "ms": "Alat muzik logam"}


def test_story_content_resumes_at_the_furthest_page(client, login, pupil, demo_story):
    record_page_read(pupil, demo_story, 1)
    record_page_read(pupil, demo_story, 2)
    login(client, pupil)
    story = get_json(client, "/api/ar/stories/demo")
    assert story["start_page"] == 2
    assert story["allowed_page"] == 2  # the checkpoint after page 2 is still unanswered


def test_pupil_without_consent_can_open_every_page(client, login, make_teacher, make_class, make_pupil, demo_story):
    pending = make_pupil(make_class(make_teacher()), consent="pending")
    login(client, pending)
    story = get_json(client, "/api/ar/stories/demo")
    assert story["tracked"] is False
    assert story["allowed_page"] == 4


def test_unknown_story_is_404(client, login, pupil, demo_story):
    login(client, pupil)
    assert client.get("/api/ar/stories/nope").status_code == 404


def test_api_needs_login(client, demo_story):
    for url in ("/api/ar/stories", "/api/ar/stories/demo"):
        r = client.get(url)
        assert r.status_code == 302 and "/login" in r.headers["Location"]
