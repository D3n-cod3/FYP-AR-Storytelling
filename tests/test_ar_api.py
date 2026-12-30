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


# ------------------------------------------------------------------ reading pages
def post(client, url, json=None):
    return client.post(url, json=json or {})


def test_reading_a_page_saves_progress_and_collects_its_words(client, login, pupil, demo_story):
    login(client, pupil)
    r = post(client, "/api/ar/stories/demo/pages/1/read")
    assert r.status_code == 200
    data = r.get_json()
    assert data["new_terms"] == ["t1"]
    assert data["allowed_page"] == 2
    assert ReadingProgress.query.filter_by(user_id=pupil.id).one().furthest_page == 1


def test_cannot_skip_ahead(client, login, pupil, demo_story):
    login(client, pupil)
    r = post(client, "/api/ar/stories/demo/pages/2/read")
    assert r.status_code == 409
    assert r.get_json() == {"error": "locked", "allowed_page": 1, "checkpoint": None}


def test_unanswered_checkpoint_blocks_the_next_page(client, login, pupil, demo_story):
    login(client, pupil)
    post(client, "/api/ar/stories/demo/pages/1/read")
    post(client, "/api/ar/stories/demo/pages/2/read")
    r = post(client, "/api/ar/stories/demo/pages/3/read")
    assert r.status_code == 409
    assert r.get_json()["checkpoint"] == 2


def test_reading_a_missing_page_is_404(client, login, pupil, demo_story):
    login(client, pupil)
    assert post(client, "/api/ar/stories/demo/pages/9/read").status_code == 404


# ------------------------------------------------------------------ checkpoints
def correct_answers(story):
    from susuyan.models import Quiz

    quiz = Quiz.query.filter_by(kind="checkpoint", story_id=story.id, after_page=2).one()
    return quiz, {str(q.id): q.correct_choice().id for q in quiz.questions}


def test_checkpoint_questions_match_the_website(app, client, login, pupil, demo_story):
    login(client, pupil)
    post(client, "/api/ar/stories/demo/pages/1/read")
    post(client, "/api/ar/stories/demo/pages/2/read")
    data = get_json(client, "/api/ar/stories/demo/checkpoints/2")
    assert data["page"] == 2
    assert [q["prompt"]["ms"] for q in data["questions"]] == ["S satu?", "S dua?"]
    # Choices come in the same shuffled order the website shows.
    quiz, _ = correct_answers(demo_story)
    shuffle = app.jinja_env.filters["shuffle_for"]
    for q, sent in zip(quiz.questions, data["questions"]):
        assert [c["id"] for c in sent["choices"]] == [c.id for c in shuffle(q.choices, q.id)]
        assert "correct" not in str(sent)  # the answers are never sent to the phone


def test_right_answers_give_three_stars_and_open_the_next_page(client, login, pupil, demo_story):
    login(client, pupil)
    post(client, "/api/ar/stories/demo/pages/1/read")
    post(client, "/api/ar/stories/demo/pages/2/read")
    _, answers = correct_answers(demo_story)
    data = post(client, "/api/ar/stories/demo/checkpoints/2", {"answers": answers}).get_json()
    assert data["score"] == 2 and data["max_score"] == 2 and data["stars"] == 3 and data["best_stars"] == 3
    assert all(r["correct"] for r in data["results"])
    assert data["results"][0]["explanation"] == {"en": "Because.", "ms": "Kerana."}
    assert data["allowed_page"] == 3
    assert post(client, "/api/ar/stories/demo/pages/3/read").status_code == 200


def test_wrong_answers_still_open_the_next_page(client, login, pupil, demo_story):
    login(client, pupil)
    post(client, "/api/ar/stories/demo/pages/1/read")
    post(client, "/api/ar/stories/demo/pages/2/read")
    data = post(client, "/api/ar/stories/demo/checkpoints/2", {"answers": {}}).get_json()
    assert data["score"] == 0 and data["stars"] == 1
    r = data["results"][0]
    assert r["correct"] is False and r["chosen_choice_id"] is None and r["correct_choice_id"]
    assert post(client, "/api/ar/stories/demo/pages/3/read").status_code == 200


def test_pupil_without_consent_reads_and_answers_but_nothing_is_saved(client, login, make_teacher, make_class,
                                                                     make_pupil, demo_story):
    pending = make_pupil(make_class(make_teacher()), consent="pending")
    login(client, pending)
    read = post(client, "/api/ar/stories/demo/pages/3/read")
    assert read.status_code == 200 and read.get_json()["new_terms"] == ["t2"]  # unlocked for this visit only
    _, answers = correct_answers(demo_story)
    data = post(client, "/api/ar/stories/demo/checkpoints/2", {"answers": answers}).get_json()
    assert data["score"] == 2 and data["celebrate"] is None
    assert QuizAttempt.query.filter_by(user_id=pending.id).count() == 0
    assert ReadingProgress.query.filter_by(user_id=pending.id).count() == 0


def test_page_without_checkpoint_is_404(client, login, pupil, demo_story):
    login(client, pupil)
    assert client.get("/api/ar/stories/demo/checkpoints/1").status_code == 404


def test_checkpoint_not_reached_yet(client, login, pupil, demo_story):
    login(client, pupil)
    r = client.get("/api/ar/stories/demo/checkpoints/2")
    assert r.status_code == 409 and r.get_json() == {"error": "not-reached"}


def test_finished_story_opens_at_the_beginning(client, login, pupil, demo_story):
    # A pupil who has finished the story starts again from page 1 instead of the last page.
    from susuyan.services.progress import get_progress
    from susuyan.extensions import db

    for n in (1, 2):
        record_page_read(pupil, demo_story, n)
    get_progress(pupil, demo_story).mark_passed(2)
    db.session.commit()
    for n in (3, 4):
        record_page_read(pupil, demo_story, n)
    assert get_progress(pupil, demo_story).completed_at is not None
    login(client, pupil)
    story = get_json(client, "/api/ar/stories/demo")
    assert story["start_page"] == 1
    assert story["allowed_page"] == 4  # every page can still be opened
    # The quizzes are already done, so they don't come up again.
    assert [p["number"] for p in story["pages"] if p["checkpoint"]] == []


def test_only_teachers_can_skip_a_checkpoint(client, login, pupil, demo_story, make_teacher):
    record_page_read(pupil, demo_story, 1)
    record_page_read(pupil, demo_story, 2)
    login(client, pupil)
    assert get_json(client, "/api/ar/stories/demo/checkpoints/2")["can_skip"] is False
    login(client, make_teacher())
    assert get_json(client, "/api/ar/stories/demo/checkpoints/2")["can_skip"] is True
