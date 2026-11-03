import io

from sqlalchemy import create_engine, inspect, text

from susuyan.extensions import db
from susuyan.models import AudioTrack, add_missing_columns
from susuyan.blueprints.narration import narration_source


def upload(client, page, lang, name="voice.mp3", data=b"ID3fake-mp3"):
    return client.post(f"/narration/{page.id}/{lang}",
                       data={"file": (io.BytesIO(data), name)}, content_type="multipart/form-data")


def test_narration_source_prefers_recording(app, demo_story):
    page = demo_story.page(1)
    db.session.add(AudioTrack(page_id=page.id, language="en", file_path="demo-p1-en.mp3", audio=b"x"))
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


def test_upload_audio_is_stored_in_the_database_and_replaces_old(client, demo_story, make_teacher, login):
    # Vercel's disk is wiped, so recordings live in the database rather than in files
    login(client, make_teacher())
    page = demo_story.page(1)
    upload(client, page, "kd", "first.mp3", b"first")
    assert AudioTrack.query.one().audio == b"first"
    upload(client, page, "kd", "second.m4a", b"second")
    track = AudioTrack.query.one()
    assert track.file_path == "demo-p1-kd.m4a" and track.audio == b"second"


def test_uploaded_audio_is_served(client, demo_story, make_teacher, login):
    login(client, make_teacher())
    upload(client, demo_story.page(1), "kd")
    r = client.get("/audio/demo-p1-kd.mp3")
    assert r.status_code == 200 and r.data == b"ID3fake-mp3" and r.mimetype == "audio/mpeg"


def test_served_audio_supports_range_requests(client, demo_story, make_teacher, login):
    # Safari only plays audio from servers that can send part of a file
    login(client, make_teacher())
    upload(client, demo_story.page(1), "kd", "v.m4a", b"0123456789")
    r = client.get("/audio/demo-p1-kd.m4a", headers={"Range": "bytes=2-5"})
    assert r.status_code == 206 and r.data == b"2345" and r.mimetype == "audio/mp4"


def test_missing_audio_is_404(client, pupil, login):
    login(client, pupil)
    assert client.get("/audio/nothing-here.mp3").status_code == 404


def test_track_lists_do_not_load_the_audio(app, demo_story):
    page = demo_story.page(1)
    db.session.add(AudioTrack(page_id=page.id, language="kd", file_path="demo-p1-kd.mp3", audio=b"big"))
    db.session.commit()
    db.session.expunge_all()
    track = AudioTrack.query.one()
    assert "audio" not in track.__dict__  # loaded only when someone actually plays it


def test_old_sqlite_database_gets_the_audio_column(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'old.db'}")
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE audio_tracks (id INTEGER PRIMARY KEY, file_path VARCHAR(200))"))
    add_missing_columns(engine)
    add_missing_columns(engine)  # safe to run on every start-up
    assert "audio" in {c["name"] for c in inspect(engine).get_columns("audio_tracks")}


def test_upload_rejects_bad_extension(client, demo_story, make_teacher, login):
    login(client, make_teacher())
    upload(client, demo_story.page(1), "en", "virus.exe")
    assert AudioTrack.query.count() == 0


def test_upload_rejects_unknown_language(client, demo_story, make_teacher, login):
    login(client, make_teacher())
    assert upload(client, demo_story.page(1), "fr").status_code == 404


def test_delete_audio(client, demo_story, make_teacher, login):
    login(client, make_teacher())
    page = demo_story.page(1)
    upload(client, page, "en")
    client.post(f"/narration/{page.id}/en/delete")
    assert AudioTrack.query.count() == 0
    assert client.get("/audio/demo-p1-en.mp3").status_code == 404


def test_pupil_cannot_upload(client, demo_story, pupil, login):
    login(client, pupil)
    assert upload(client, demo_story.page(1), "kd").status_code == 403
    assert client.get("/narration").status_code == 403


def test_manage_page_lists_pages(client, demo_story, make_teacher, login):
    login(client, make_teacher())
    r = client.get("/narration")
    assert r.status_code == 200 and b"Demo Story" in r.data
