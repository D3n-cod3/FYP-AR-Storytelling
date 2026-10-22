import io

import pytest

from susuyan.extensions import db
from susuyan.models import AudioTrack
from susuyan.blueprints.narration import narration_source


@pytest.fixture
def uploads(app, tmp_path):
    app.config["UPLOAD_FOLDER"] = tmp_path
    return tmp_path


def upload(client, page, lang, name="voice.mp3", data=b"ID3fake-mp3"):
    return client.post(f"/narration/{page.id}/{lang}",
                       data={"file": (io.BytesIO(data), name)}, content_type="multipart/form-data")


def test_narration_source_prefers_recording(app, demo_story):
    page = demo_story.page(1)
    db.session.add(AudioTrack(page_id=page.id, language="en", file_path="demo-p1-en.mp3"))
    db.session.commit()
    with app.test_request_context():
        src = narration_source(page, "en")
    assert src == {"type": "audio", "url": "/audio/demo-p1-en.mp3"}


def test_narration_source_tts_for_en_ms(app, demo_story):
    page = demo_story.page(1)
    assert narration_source(page, "en") == {"type": "tts", "lang": "en-GB", "text": page.text_en}
    assert narration_source(page, "ms") == {"type": "tts", "lang": "ms-MY", "text": page.text_ms}


def test_narration_source_none_for_kd_without_audio(app, demo_story):
    assert narration_source(demo_story.page(1), "kd") == {"type": "none"}


def test_reader_includes_narration_source(client, demo_story, pupil, login):
    login(client, pupil)
    r = client.get("/stories/demo/1")
    assert b'id="narration-data"' in r.data and b"en-GB" in r.data


def test_upload_audio_creates_track_and_replaces_old(client, demo_story, make_teacher, login, uploads):
    login(client, make_teacher())
    page = demo_story.page(1)
    upload(client, page, "kd", "first.mp3")
    first = AudioTrack.query.one()
    assert (uploads / "audio" / first.file_path).exists()
    upload(client, page, "kd", "second.m4a")
    assert AudioTrack.query.count() == 1
    track = AudioTrack.query.one()
    assert track.file_path == "demo-p1-kd.m4a"
    assert not (uploads / "audio" / "demo-p1-kd.mp3").exists()
    assert (uploads / "audio" / "demo-p1-kd.m4a").exists()


def test_uploaded_audio_is_served(client, demo_story, make_teacher, login, uploads):
    login(client, make_teacher())
    upload(client, demo_story.page(1), "kd")
    r = client.get("/audio/demo-p1-kd.mp3")
    assert r.status_code == 200 and r.data == b"ID3fake-mp3"


def test_upload_rejects_bad_extension(client, demo_story, make_teacher, login, uploads):
    login(client, make_teacher())
    upload(client, demo_story.page(1), "en", "virus.exe")
    assert AudioTrack.query.count() == 0


def test_upload_rejects_unknown_language(client, demo_story, make_teacher, login, uploads):
    login(client, make_teacher())
    assert upload(client, demo_story.page(1), "fr").status_code == 404


def test_delete_audio(client, demo_story, make_teacher, login, uploads):
    login(client, make_teacher())
    page = demo_story.page(1)
    upload(client, page, "en")
    client.post(f"/narration/{page.id}/en/delete")
    assert AudioTrack.query.count() == 0
    assert not (uploads / "audio" / "demo-p1-en.mp3").exists()


def test_pupil_cannot_upload(client, demo_story, pupil, login, uploads):
    login(client, pupil)
    assert upload(client, demo_story.page(1), "kd").status_code == 403
    assert client.get("/narration").status_code == 403


def test_manage_page_lists_pages(client, demo_story, make_teacher, login):
    login(client, make_teacher())
    r = client.get("/narration")
    assert r.status_code == 200 and b"Demo Story" in r.data
