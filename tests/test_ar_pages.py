"""Module 7: the AR pages (/ar, /ar/card) and the AR buttons controlled by the AR_ENABLED switch."""
import pytest


@pytest.fixture
def logged_in_pupil(client, login, pupil):
    login(client, pupil)
    return pupil


def test_ar_pages_need_login(client):
    for url in ("/ar", "/ar/card"):
        r = client.get(url)
        assert r.status_code == 302
        assert "/login" in r.headers["Location"]


def test_ar_page_works_even_when_switch_is_off(app, client, logged_in_pupil):
    app.config["AR_ENABLED"] = False
    r = client.get("/ar")
    assert r.status_code == 200
    assert "Point your camera at your Susuyan AR card" in r.get_data(as_text=True)


def test_ar_buttons_hidden_when_switch_off(app, client, logged_in_pupil, demo_story):
    app.config["AR_ENABLED"] = False
    for url in ("/stories", "/stories/demo/1"):
        assert 'href="/ar"' not in client.get(url).get_data(as_text=True), url


def test_ar_buttons_shown_when_switch_on(app, client, logged_in_pupil, demo_story):
    app.config["AR_ENABLED"] = True
    for url in ("/stories", "/stories/demo/1"):
        assert 'href="/ar"' in client.get(url).get_data(as_text=True), url


def test_coming_soon_badge_is_gone(client, login, make_teacher, demo_story):
    # A teacher may open page 2 directly (it has an ar_scene, which used to show the badge).
    login(client, make_teacher())
    html = client.get("/stories/demo/2").get_data(as_text=True)
    assert "coming soon" not in html.lower()


def test_card_page_links_printable_card(client, logged_in_pupil):
    html = client.get("/ar/card").get_data(as_text=True)
    assert "/static/ar/card.png" in html


def test_card_files_exist():
    from pathlib import Path

    folder = Path(__file__).parent.parent / "susuyan" / "static" / "ar"
    mind, png = folder / "card.mind", folder / "card.png"
    assert mind.exists() and mind.stat().st_size > 10_000
    assert png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_ar_camera_screen_links_to_the_card(client, logged_in_pupil):
    # The link must be on the camera screen phones see, not only on the laptop message.
    html = client.get("/ar").get_data(as_text=True)
    camera_screen = html.split('id="ar-overlay"')[1].split('id="ar-not-phone"')[0]
    assert 'href="/ar/card"' in camera_screen
