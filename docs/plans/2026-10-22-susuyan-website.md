# Susuyan Storytelling Website Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the Susuyan storytelling website (Modules 1–6, 8, 9; AR placeholders only) as a Flask app that runs on a Windows laptop and works on phone browsers.

**Architecture:** A Flask app factory (`susuyan/__init__.py`) registers one blueprint per module. Business rules (progress, quiz grading, badges, SUS, reports) live in small `susuyan/services/*.py` modules with no Flask request code, so they can be unit-tested directly. Story content lives in JSON files under `content/` and is upserted into SQLite by `flask --app susuyan seed`.

**Tech Stack:** Python 3.14 (via `py` launcher), Flask 3.1, Flask-SQLAlchemy 3.1, Flask-Login 0.6, Flask-WTF 1.2, SQLite, Jinja templates, vanilla JS, Chart.js 4.4.1 (CDN), Web Speech API, pytest.

**Spec:** `docs/design/2026-10-22-susuyan-website-design.md`

## Global Constraints

- Roles are exactly `pupil` and `teacher`. Teachers act as administrators for feedback review.
- Pupils give only display name, username, password and class join code: **no email, photo, age, school or address**.
- Passwords are stored as hashes only (`werkzeug.security`).
- Every form posts with CSRF protection (Flask-WTF `CSRFProtect`); tests set `WTF_CSRF_ENABLED = False`.
- Pupil accounts start with `consent_status = "pending"`. **No activity data** (reading progress, collected terms, quiz attempts, badges, feedback, SUS) is recorded for a pending pupil. A teacher confirms consent.
- Story text languages are keyed `en`, `ms`, `kd`. KD text not yet provided is the exact string `"translation needed"`.
- Re-running `seed` must never drop tables or delete pupil data. It matches stories by `slug`, pages by (story, number), terms by `slug`, checkpoint questions by `id`.
- Scores, averages, stars and badges use the pupil's **best** attempt. The "most often answered wrong" report uses **first** attempts.
- CSV exports anonymise by default (names → `P01`, `P02`, … in table order).
- Tap targets are at least 44px. The layout is mobile first.
- Interface strings are in English, kept in templates (no hard-coded UI text in Python except flash messages).
- Run commands from the project root with the venv active: `py -m venv .venv`, then `.venv\Scripts\activate`.

## Review Focus

1. **Join code typed in lowercase or with spaces** (`" kdn4a7 "`) should still join the class. *Test in Task 2:* `test_pupil_register_join_code_normalised`.
2. **Pupil types a URL for a page past an unanswered checkpoint, or a page number out of range**: the reader redirects to the furthest allowed page (or returns 404 for a non-existent page), and never records progress past it. *Test in Task 4:* `test_reader_blocks_page_past_checkpoint`, `test_reader_404_out_of_range`.
3. **Teacher opens another teacher's class or quiz by ID** → 404. *Tests in Tasks 2 and 7:* `test_teacher_cannot_view_other_teachers_class`, `test_teacher_cannot_edit_other_teachers_quiz`.
4. **Quiz submitted with some questions unanswered** → those count as wrong, no crash. *Test in Task 6:* `test_grade_attempt_unanswered_counts_wrong`.
5. **Dashboard for a class with zero pupils or zero attempts** shows zeros, with no division-by-zero error. *Test in Task 9:* `test_class_summary_empty_class`.

---

## File Structure

```
Final Year Project/
  requirements.txt
  README.md
  .gitignore
  susuyan/
    __init__.py            create_app(), registers blueprints + CLI
    config.py              Config, TestConfig
    extensions.py          db, login_manager, csrf
    models.py              all SQLAlchemy models
    decorators.py          role_required()
    cli.py                 `seed` and `demo` commands
    services/
      codes.py             generate_join_code()
      seed.py              load_content(content_dir)
      progress.py          record_page_read(), collect_term(), allowed_page()
      quiz.py              grade_attempt(), stars_for(), best_attempt()
      badges.py            check_badges()
      reports.py           class_summary(), pupil_rows(), quiz_report(), to_csv()
      sus.py               sus_score()
    blueprints/
      main.py              landing page, pupil home ("My Journey"), teacher home
      auth.py              register/login/logout/profile
      classes.py           teacher class management, consent, reset, delete
      stories.py           library, reader, progress API, checkpoint
      encyclopedia.py      term grid + detail
      quizzes.py           teacher quiz CRUD/assign, pupil take/result
      dashboard.py         teacher analytics, reports, CSV
      narration.py         audio upload + lookup
      feedback.py          feedback form, teacher review, SUS
    templates/             base.html + one folder per blueprint
    static/
      css/app.css
      js/reader.js, narration.js, celebrate.js, charts.js
      img/avatars/*.svg, img/badges/*.svg
  content/
    stories/huminodun.json, stories/kinabalu.json
    terms.json
    badges.json
    images/huminodun/*.svg, images/kinabalu/*.svg, images/terms/*.svg
    SOURCES.md
  instance/                susuyan.db, uploads/audio/  (git-ignored)
  tests/
    conftest.py
    test_*.py              one file per task area
```

Content images under `content/images/` are served by a route `/content/<path>` (Task 3), so content and code stay separate.

---

### Task 1: Project skeleton, models and test harness

**Files:**
- Create: `requirements.txt`, `.gitignore`, `susuyan/__init__.py`, `susuyan/config.py`, `susuyan/extensions.py`, `susuyan/models.py`, `susuyan/decorators.py`, `susuyan/blueprints/main.py`, `susuyan/templates/base.html`, `susuyan/templates/main/landing.html`, `susuyan/static/css/app.css`, `tests/conftest.py`, `tests/test_app.py`

**Interfaces:**
- Produces:
  - `create_app(config_class=Config) -> Flask`
  - `db`, `login_manager`, `csrf` in `susuyan.extensions`
  - Models (all in `susuyan.models`), with the columns from spec §7 plus:
    - `User`: `id, role, display_name, username (unique), email (nullable, unique), password_hash, avatar (default "a1"), class_id (nullable FK), consent_status ("pending"|"confirmed"|None for teachers), reader_lang (default "en"), created_at, last_active_at`; methods `set_password(pw)`, `check_password(pw) -> bool`; properties `is_teacher`, `is_pupil`, `can_be_tracked` (True for confirmed pupils only).
    - `SchoolClass` (table `classes`): `id, name, join_code (unique), teacher_id`; relationship `pupils`.
    - `Story, Page, Term, PageTerm, AudioTrack, Quiz, Question, Choice, QuizAssignment, QuizAttempt, AttemptAnswer, ReadingProgress, CollectedTerm, Badge, UserBadge, Feedback, SusResponse` as in spec §7. `Question` has `external_id` (string, nullable; the JSON `id` for checkpoint questions). `ReadingProgress` has `checkpoints_passed` stored as a comma-separated string of page numbers, with helper `passed(page_number) -> bool` and `mark_passed(page_number)`. `SusResponse` has `audience` ("pupil"|"teacher").
    - Deleting a `User` cascades to their progress, collected terms, attempts (and answers), badges, feedback and SUS responses.
  - `role_required(*roles)` decorator: login required, then 403 if `current_user.role not in roles`.
  - Fixtures in `tests/conftest.py`: `app`, `client`, `db_session`, `make_teacher(**kw) -> User`, `make_class(teacher, **kw) -> SchoolClass`, `make_pupil(school_class, consent="confirmed", **kw) -> User`, `login(client, user, password="pass1234")`.

- [ ] **Step 1: Set up environment and git**

```bash
git init
py -m venv .venv
.venv\Scripts\activate
```
`requirements.txt`: `Flask==3.1.*`, `Flask-SQLAlchemy==3.1.*`, `Flask-Login==0.6.*`, `Flask-WTF==1.2.*`, `pytest==8.*`. Run `pip install -r requirements.txt`. `.gitignore`: `.venv/`, `instance/`, `__pycache__/`, `.pytest_cache/`.

- [ ] **Step 2: Write failing tests** in `tests/test_app.py`

```python
def test_landing_page_loads(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"Susuyan" in r.data

def test_password_is_hashed(db_session, make_teacher):
    t = make_teacher(password="secret99")
    assert t.password_hash != "secret99"
    assert t.check_password("secret99") and not t.check_password("wrong")

def test_pending_pupil_cannot_be_tracked(make_teacher, make_class, make_pupil):
    c = make_class(make_teacher())
    assert make_pupil(c, consent="pending").can_be_tracked is False
    assert make_pupil(c, consent="confirmed", username="p2").can_be_tracked is True

def test_role_required_blocks_wrong_role(app, client, make_teacher, make_class, make_pupil, login):
    # register a throwaway route guarded by role_required("teacher") in the test
    ...
    assert client.get("/_teacher_only").status_code == 403
```

- [ ] **Step 3: Run tests, confirm they fail.** Run: `pytest tests/test_app.py -v`. Expected: errors (module not found).
- [ ] **Step 4: Implement** config (`SQLALCHEMY_DATABASE_URI = sqlite:///instance/susuyan.db`, `SECRET_KEY` from env with a dev default, `UPLOAD_FOLDER = instance/uploads`, `MAX_CONTENT_LENGTH = 10 MB`; `TestConfig` uses `sqlite://` and disables CSRF), extensions, models, decorator, `create_app` (creates the instance folder, `db.create_all()`), the `main` blueprint with `/` landing page, and `base.html` (header with logo text "Susuyan", nav changes by role, flash messages, `{% block content %}`). Base CSS: CSS variables for the theme (black `#1b1b1b`, gold `#d4a017`, red `#b22222`, paddy green `#4f8a3c`, warm yellow `#f6d36b`), a mobile-first layout, buttons with `min-height: 44px`.
- [ ] **Step 5: Run tests, confirm they pass.** Run: `pytest -v`. Expected: 4 passed.
- [ ] **Step 6: Commit** `git commit -m "feat: project skeleton, models, test harness"`

---

### Task 2: Module 1: authentication, roles, classes, consent

**Files:**
- Create: `susuyan/services/codes.py`, `susuyan/blueprints/auth.py`, `susuyan/blueprints/classes.py`, templates `auth/{register_teacher,register_pupil,login,profile}.html`, `classes/{list,detail}.html`, `static/img/avatars/a1..a6.svg`, `tests/test_auth.py`, `tests/test_classes.py`

**Interfaces:**
- Consumes: models, `role_required`, fixtures (Task 1).
- Produces:
  - `generate_join_code() -> str`: 6 characters from `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`, unique among existing classes.
  - `normalise_join_code(raw: str) -> str`: strip whitespace, uppercase.
  - Routes: `GET/POST /register/teacher`, `GET/POST /register/pupil`, `GET/POST /login`, `POST /logout`, `GET/POST /profile`, `GET/POST /classes` (list + create), `GET /classes/<id>`, `POST /classes/<id>/pupils/<pid>/consent`, `POST /classes/<id>/pupils/<pid>/reset-password`, `POST /classes/<id>/pupils/<pid>/delete`, `POST /classes/<id>/delete`.
  - After login, teachers go to `/teacher`, pupils go to `/home` (stub pages in `main.py` now, filled in by Tasks 8 and 9).

- [ ] **Step 1: Write failing tests**

```python
# test_auth.py
def test_teacher_register_then_login(client): ...  # POST register, then login → redirect to /teacher
def test_pupil_register_with_join_code_is_pending(client, make_teacher, make_class):
    c = make_class(make_teacher(), join_code="KDN4A7")
    client.post("/register/pupil", data={"display_name": "Ana", "username": "ana", "password": "pass1234",
                "confirm": "pass1234", "join_code": "KDN4A7", "assent": "y"})
    u = User.query.filter_by(username="ana").one()
    assert u.role == "pupil" and u.class_id == c.id and u.consent_status == "pending" and u.email is None
def test_pupil_register_join_code_normalised(...):   # join_code " kdn4a7 " joins the class
def test_pupil_register_bad_join_code_rejected(...): # no user created, form shows "Class code not found"
def test_pupil_register_requires_assent(...):        # no "assent" → no user created
def test_duplicate_username_rejected(...)
def test_wrong_password_login_fails(...)
def test_pupil_cannot_open_teacher_pages(...):       # GET /classes → 403
def test_profile_change_display_name_and_avatar(...)

# test_classes.py
def test_create_class_generates_join_code(...):     # 6 chars, all in the allowed alphabet
def test_teacher_confirms_consent(...):             # pending → confirmed
def test_teacher_resets_pupil_password(...):        # new password returned in flash, check_password works
def test_delete_pupil_removes_their_data(...):      # create ReadingProgress + Feedback rows, delete, rows gone
def test_teacher_cannot_view_other_teachers_class(...):  # → 404
```

- [ ] **Step 2: Run, confirm failures.** Run: `pytest tests/test_auth.py tests/test_classes.py -v`.
- [ ] **Step 3: Implement** forms with Flask-WTF (password minimum 8 characters; usernames 3–20 characters `[a-z0-9_]`, stored lowercase). The pupil form shows assent text: "I agree to try Susuyan and share what I think." The class detail page lists pupils with consent status, a "Consent received" button for pending pupils, reset password (generates an 8-character temporary password shown once in a flash message), and delete (with a JS `confirm()`). Delete-class deletes its pupils too. Profile: display name, avatar picker (6 built-in SVGs), change password (needs the current password). Login updates `last_active_at`.
- [ ] **Step 4: Run, confirm pass.** Run: `pytest -v`.
- [ ] **Step 5: Commit** `git commit -m "feat: auth, roles, classes and consent (Module 1)"`

---

### Task 3: Story content and seed command

**Files:**
- Create: `content/stories/huminodun.json`, `content/stories/kinabalu.json`, `content/terms.json`, `content/badges.json`, `content/images/**.svg`, `content/SOURCES.md`, `susuyan/services/seed.py`, `susuyan/cli.py`, `tests/test_seed.py`, `tests/fixtures/content/` (a tiny one-story copy for tests)
- Modify: `susuyan/__init__.py` (register CLI, add `/content/<path:filename>` route via `send_from_directory`)

**Interfaces:**
- Produces:
  - JSON shape as in spec §6 Module 2, plus checkpoints inline on the page they follow:
    ```json
    "checkpoint": {"questions": [{"id": "hum-cp1-q1", "prompt": {"en": "...", "ms": "..."},
       "choices": [{"text": {"en": "...", "ms": "..."}, "correct": true}, ...],
       "explanation": {"en": "...", "ms": "..."}}]}
    ```
  - `terms.json`: list of `{slug, word, pronunciation, meaning_en, meaning_ms, explanation, category, image, story, page}`. `category` is one of `food, festival, belief, object, place, music, people`.
  - `badges.json`: the badges from spec Module 5 with slugs `first-steps, story-finisher-huminodun, story-finisher-kinabalu, culture-explorer, word-collector, word-keeper, sharp-mind, quiz-champion` (8 rows; Story Finisher is one per story).
  - `load_content(content_dir: Path) -> dict` returning counts `{"stories": n, "pages": n, "terms": n, "questions": n, "badges": n}`; upserts and never deletes.
  - CLI: `flask --app susuyan seed` prints those counts.
- Content requirements:
  - Huminodun: 11 pages; Kinabalu: 10 pages. 2–4 short sentences per page, upper-primary level. EN and MS written in full; `kd` = `"translation needed"` (the title may use the KD name). Huminodun's sacrifice is told gently, as love and giving.
  - 3 checkpoints per story, 2–3 questions each, 3 choices per question.
  - 8–10 terms per story. Candidates for Huminodun: Kaamatan, Bambazon, Bobohizan, tapai, Unduk Ngadau, sumazau, Kinoingan, Suminundu, parai (rice plant), gong. Candidates for Kinabalu: Aki Nabalu, Kinabalu, sogit, sompoton, wakid, siga (woven headcloth), nunuk (banyan tree), kampung. Use only terms the builder is confident about. Spellings vary (e.g. Bambazon / Bambaazon / Bambarayon), so `SOURCES.md` lists every term whose spelling or meaning needs verification under "Needs verification".
  - SVG illustrations: one per page plus covers, 800×600 viewBox, flat shapes in the theme colours, with a consistent character look (Huminodun: girl in black dress with gold trim; widow: woman with a wakid; prince: figure in blue robe), and simple term icons. Keep each file under 15 KB.

- [ ] **Step 1: Write failing tests** (using `tests/fixtures/content/`)

```python
def test_seed_loads_content(app, db_session): counts = load_content(FIXTURE); assert counts["stories"] == 1 and Story.query.count() == 1
def test_seed_is_idempotent(...): load twice → same row counts
def test_reseed_keeps_pupil_progress_and_updates_text(...):
    # seed, create ReadingProgress + CollectedTerm + QuizAttempt for a pupil,
    # edit the page text in a temp copy of the fixture, reseed
    # → page text updated, Page.id unchanged, progress/term/attempt rows still present
def test_real_content_is_valid(app, db_session):
    counts = load_content(Path("content"))
    assert counts["stories"] == 2
    assert Story.query.filter_by(slug="huminodun").one().page_count == 11
    assert Story.query.filter_by(slug="kinabalu").one().page_count == 10
    # every page term slug exists in terms.json; each story has 3 checkpoints and 8–10 terms; every image file exists
```

- [ ] **Step 2: Run, confirm failures.**
- [ ] **Step 3: Write content files and `load_content`.** Upsert order: badges → stories → pages → terms → page_terms → checkpoint quizzes (`Quiz(kind="checkpoint", story_id, after_page)`, questions matched by `external_id`; choices are replaced only when the question has no answers yet, otherwise their text is updated in place by position).
- [ ] **Step 4: Run, confirm pass.** Then run `flask --app susuyan seed` and expect `stories: 2, pages: 21, ...`.
- [ ] **Step 5: Commit** `git commit -m "feat: story content, terms and upsert seed"`

---

### Task 4: Module 2: library and page reader

**Files:**
- Create: `susuyan/services/progress.py`, `susuyan/blueprints/stories.py`, templates `stories/{library,reader}.html`, `static/js/reader.js`, `tests/test_progress.py`, `tests/test_reader.py`

**Interfaces:**
- Consumes: models, seeded content (tests seed `tests/fixtures/content`, which has one story, 4 pages, a checkpoint after page 2, and terms on pages 1 and 3).
- Produces:
  - `allowed_page(user, story) -> int`: the highest page number the user may open. This is `furthest_page + 1` (capped at `page_count`), but not beyond the first page that follows an unpassed checkpoint. Teachers always get `page_count`. A new pupil gets 1.
  - `record_page_read(user, story, page_number) -> list[Term]`: if `user.can_be_tracked` and `page_number <= allowed_page`, updates `furthest_page`, `last_read_at` and `completed_at` (set when the last page is reached), unlocks that page's terms, and returns the newly collected ones. Otherwise returns `[]` and writes nothing.
  - `collect_term(user, term) -> bool`: True if newly collected; no-op for untracked users.
  - Routes: `GET /stories` (library), `GET /stories/<slug>` → redirect to the resume page, `GET /stories/<slug>/<int:n>` (reader; renders the page and calls `record_page_read`), `POST /api/terms/<slug>/collect` (JSON `{"new": bool}`), `GET /content/...` (from Task 3).
  - The reader page carries `data-` attributes for later JS: `data-story`, `data-page`, `data-lang`, `data-has-checkpoint`, `data-next-url`.
  - `POST /api/reader-lang` sets `User.reader_lang` (column from Task 1).

- [ ] **Step 1: Write failing tests**

```python
def test_new_pupil_allowed_page_is_1(...)
def test_record_page_unlocks_terms(...): new = record_page_read(p, s, 1); assert [t.slug for t in new] == ["t1"]; again → []
def test_pending_pupil_reads_but_nothing_recorded(...): record_page_read → []; ReadingProgress.query.count() == 0
def test_reader_blocks_page_past_checkpoint(...):  # read 1, 2; GET /stories/demo/3 → redirect to checkpoint for page 2
def test_reader_404_out_of_range(...): GET /stories/demo/99 → 404
def test_story_completed_on_last_page(...)
def test_resume_redirects_to_furthest_page(...)
def test_reader_shows_selected_language(...): reader_lang="ms" → page shows text_ms
def test_kd_missing_shows_notice(...): lang kd and text "translation needed" → shows "KadazanDusun text coming soon" + EN text
def test_ar_badge_shown_when_page_has_ar_scene(...): b"View in AR" in data and b"coming soon" in data
```

- [ ] **Step 2: Run, confirm failures.**
- [ ] **Step 3: Implement.** Library: two cover cards with a progress bar (`furthest_page / page_count`) and stars total. Reader: illustration on top on phones, side by side at ≥ 900px; large text (`1.35rem`); terms in the text wrapped as `<button class="term" data-slug>`. The template uses a Jinja filter `highlight_terms(text, terms)` that replaces whole-word, case-insensitive matches of `term.word`. Previous/Next buttons, page dots, keyboard arrows and swipe live in `reader.js`. When the current page has a checkpoint that hasn't been passed, Next goes to `/stories/<slug>/<n>/checkpoint` (built in Task 6; a stub route for now). Term tap opens a popup with word, pronunciation and meaning, then POSTs collect. There's an EN / BM / KD language switch, and a "Report a problem with this page" link to `/feedback/new?story=<slug>&page=<n>` (Task 11).
- [ ] **Step 4: Run, confirm pass.** Then check manually: `flask --app susuyan run`, log in as a pupil, read through to the checkpoint stub.
- [ ] **Step 5: Commit** `git commit -m "feat: storybook library and reader (Module 2)"`

---

### Task 5: Module 3: cultural encyclopedia

**Files:**
- Create: `susuyan/blueprints/encyclopedia.py`, templates `encyclopedia/{index,detail}.html`, `tests/test_encyclopedia.py`

**Interfaces:**
- Consumes: `collect_term`, `CollectedTerm`, `Term`.
- Produces: `GET /encyclopedia?category=&story=&q=`, `GET /encyclopedia/<slug>`, and `GET /encyclopedia/<slug>/who` (teachers only: the list of their pupils who collected it).

- [ ] **Step 1: Write failing tests**

```python
def test_locked_terms_show_as_locked(...): pupil with nothing collected → b"Find me in" in data, word not shown
def test_collected_term_visible(...)
def test_locked_term_detail_redirects_for_pupil(...)  # → /encyclopedia with flash
def test_teacher_sees_all_terms_unlocked(...)
def test_filter_by_category_and_search(...)
def test_term_who_lists_only_own_pupils(...)
```

- [ ] **Step 2: Run, confirm failures.**
- [ ] **Step 3: Implement.** Show a grid of cards. Locked cards show a grey silhouette icon, the text "Find me in *<story title>*" and a link to the story. A counter at the top reads "You have collected X of Y words". The detail page has a Listen button (`data-audio` if `term.audio`, otherwise `data-tts` with the pronunciation; wired up in Task 10) and a "Read it in the story" link to the term's page. Don't allow that link to bypass the `allowed_page` rule; the reader enforces it.
- [ ] **Step 4: Run, confirm pass.**
- [ ] **Step 5: Commit** `git commit -m "feat: cultural encyclopedia and term collection (Module 3)"`

---

### Task 6: Module 4a: quiz engine and checkpoint quizzes

**Files:**
- Create: `susuyan/services/quiz.py`, templates `quizzes/_question.html` (shared partial), `stories/checkpoint.html`, `tests/test_quiz_engine.py`, `tests/test_checkpoint.py`
- Modify: `susuyan/blueprints/stories.py` (replace the checkpoint stub)

**Interfaces:**
- Produces:
  - `stars_for(mistakes: int) -> int`: 0 → 3, 1 → 2, ≥ 2 → 1.
  - `grade_attempt(user, quiz, answers: dict[int, int | None]) -> QuizAttempt`: `answers` maps question id → choice id. It creates the attempt and its answers (unanswered and invalid choice ids count wrong), sets `score`, `max_score`, `stars = stars_for(max_score - score)` and `finished_at`. If `not user.can_be_tracked`, it returns an *unsaved* `QuizAttempt` with the same fields, so feedback still works.
  - `best_attempt(user, quiz) -> QuizAttempt | None`: highest score, ties broken by the earliest attempt.
  - `first_attempt(user, quiz) -> QuizAttempt | None`.
  - Routes: `GET /stories/<slug>/<n>/checkpoint` (the form), `POST` (grades, then renders the result page with right/wrong per question plus the explanation, a "Try again" button for wrong ones, and "Continue the story"). A checkpoint counts as passed after any completed attempt (`ReadingProgress.mark_passed(n)`), so pupils are never stuck.
  - The result page includes `data-new-badges` JSON for Task 8 (an empty list for now).

- [ ] **Step 1: Write failing tests**

```python
@pytest.mark.parametrize("mistakes,stars", [(0, 3), (1, 2), (2, 1), (5, 1)])
def test_stars_for(mistakes, stars): assert stars_for(mistakes) == stars
def test_grade_attempt_scores_correctly(...)
def test_grade_attempt_unanswered_counts_wrong(...): answers={q1: correct} on a 3-question quiz → score 1, stars 1
def test_grade_attempt_rejects_choice_from_other_question(...): counted wrong
def test_best_attempt_picks_highest(...)
def test_untracked_pupil_attempt_not_saved(...): QuizAttempt.query.count() == 0, result still has score
def test_checkpoint_pass_unlocks_next_page(...): after POST, GET /stories/demo/3 → 200
def test_checkpoint_stars_keep_best(...): attempt with 3 stars, then 1 star → best_attempt.stars == 3
```

- [ ] **Step 2: Run, confirm failures.**
- [ ] **Step 3: Implement.** The question partial renders each choice as a large radio-button card. Choice order is shuffled on display (by question id) but stored by id.
- [ ] **Step 4: Run, confirm pass.**
- [ ] **Step 5: Commit** `git commit -m "feat: quiz engine and checkpoint quizzes (Module 4a)"`

---

### Task 7: Module 4b: teacher-assigned quizzes

**Files:**
- Create: `susuyan/blueprints/quizzes.py`, templates `quizzes/{teacher_list,edit,assign,pupil_list,take,result}.html`, `static/js/quiz-editor.js`, `tests/test_teacher_quizzes.py`

**Interfaces:**
- Consumes: `grade_attempt`, `best_attempt`, `Quiz(kind="teacher")`, `QuizAssignment`.
- Produces routes:
  - Teacher: `GET /teach/quizzes`, `GET/POST /teach/quizzes/new`, `GET/POST /teach/quizzes/<id>/edit`, `POST /teach/quizzes/<id>/delete`, `GET/POST /teach/quizzes/<id>/assign` (class + optional due date + allow_retake).
  - Pupil: `GET /quizzes` (assigned to my class: to do / done, with best score), `GET/POST /quizzes/<id>` (take), `GET /quizzes/<id>/result/<attempt_id>`.
  - `pupil_assigned_quizzes(user) -> list[tuple[Quiz, QuizAssignment, QuizAttempt | None]]` in `susuyan/services/quiz.py` (Task 8 uses it on the home page).
- Editor: a single form; JS adds or removes question blocks. Each question has a type (`mcq` with 2–4 choices and exactly one correct, or `truefalse`), a prompt and an optional explanation. Server-side validation: at least 1 question, each MCQ has exactly one correct choice and no empty choice text.

- [ ] **Step 1: Write failing tests**

```python
def test_teacher_creates_quiz_with_mcq_and_truefalse(...)
def test_quiz_validation_requires_one_correct_choice(...)
def test_teacher_cannot_edit_other_teachers_quiz(...): → 404
def test_assign_quiz_to_class_shows_for_pupil(...)
def test_pupil_not_in_class_cannot_take_quiz(...): → 404
def test_no_retake_when_not_allowed(...): second GET /quizzes/<id> after an attempt → redirect to result with flash
def test_retake_allowed_best_score_shown(...)
def test_result_shows_correct_answers_and_explanations(...)
def test_editing_quiz_with_attempts_is_blocked(...): flash "This quiz already has answers; duplicate it to change questions", plus a working POST /teach/quizzes/<id>/duplicate
```

- [ ] **Step 2: Run, confirm failures.**
- [ ] **Step 3: Implement.** A pending pupil can take a quiz and see feedback, but nothing is stored (handled by `grade_attempt`). Past-due quizzes stay takeable and are labelled "Late".
- [ ] **Step 4: Run, confirm pass.**
- [ ] **Step 5: Commit** `git commit -m "feat: teacher-assigned quizzes (Module 4b)"`

---

### Task 8: Module 5: badges, stars and "My Journey" home

**Files:**
- Create: `susuyan/services/badges.py`, `static/js/celebrate.js`, `static/img/badges/*.svg`, template `main/home.html`, `tests/test_badges.py`, `tests/test_home.py`
- Modify: `stories.py` (reader and checkpoint result call `check_badges`), `quizzes.py` (result calls it), `main.py` (`/home`)

**Interfaces:**
- Produces:
  - `check_badges(user) -> list[Badge]`: awards any badge whose rule is now met and returns the newly earned ones. Returns `[]` for untracked users. Rules by slug:
    - `first-steps`: any ReadingProgress with furthest_page ≥ 1
    - `story-finisher-<slug>`: that story's completed_at is set
    - `culture-explorer`: both stories completed
    - `word-collector`: ≥ 5 collected terms
    - `word-keeper`: collected terms == total terms
    - `sharp-mind`: any checkpoint attempt with 3 stars
    - `quiz-champion`: any teacher-quiz attempt with score == max_score
  - `journey_summary(user) -> dict` with keys `stories: [{story, furthest_page, page_count, percent, completed, stars}]`, `total_stars`, `terms_collected`, `terms_total`, `badges_earned: [Badge]`, `badges_locked: [Badge]`, `quizzes_todo: [...]`. Stars per story = the sum of best-attempt stars over that story's checkpoints.
  - Pages that award badges or unlock terms pass `new_badges` and `new_terms` (lists of `{name, icon}` / `{word}`) into the template. `celebrate.js` shows a popup with simple CSS confetti, and can be dismissed by tap or Escape.

- [ ] **Step 1: Write failing tests**

```python
def test_first_steps_awarded_once(...)
def test_story_finisher_and_culture_explorer(...)
def test_word_collector_at_5_terms(...)
def test_sharp_mind_on_three_stars(...)
def test_quiz_champion_on_perfect_teacher_quiz(...)  # perfect checkpoint does NOT award it
def test_no_badges_for_pending_pupil(...)
def test_home_shows_progress_and_locked_badges(...): b"How to earn" in data
def test_stars_use_best_attempt(...)
```

- [ ] **Step 2: Run, confirm failures.**
- [ ] **Step 3: Implement.** Home: a greeting with avatar, story progress cards with a "Continue" button, a stars counter, a terms counter linking to the encyclopedia, a badge shelf (locked badges greyed out with their description), and a list of quizzes to do. A pending pupil sees a friendly banner: "Your teacher will turn on progress saving soon."
- [ ] **Step 4: Run, confirm pass.**
- [ ] **Step 5: Commit** `git commit -m "feat: progress tracking, stars and badges (Module 5)"`

---

### Task 9: Module 6: teacher dashboard and reports

**Files:**
- Create: `susuyan/services/reports.py`, `susuyan/blueprints/dashboard.py`, templates `dashboard/{index,pupil,quiz}.html`, `static/js/charts.js`, `tests/test_reports.py`, `tests/test_dashboard.py`
- Modify: `main.py` (`/teacher` → redirect to the dashboard for the first class, or to `/classes` if there is none)

**Interfaces:**
- Produces:
  - `class_summary(school_class) -> dict`: `pupil_count`, `confirmed_count`, `avg_completion_pct` (mean over pupils and stories of `furthest_page / page_count * 100`, 1 decimal), `avg_quiz_pct` (mean of best-attempt percentages over teacher quizzes assigned to the class; `0.0` if none), `terms_collected_total`, `active_last_7_days`.
  - `chart_data(school_class) -> dict`: `story_completion: {labels, values}` (number of pupils who completed each story), `quiz_averages: {labels, values}`, `terms_per_pupil: {labels, values}`, `activity: {labels (last 14 days, ISO dates), values (count of distinct pupils active per day, from `CollectedTerm.collected_at`, `QuizAttempt.finished_at` and `ReadingProgress.last_read_at`)}`.
  - `pupil_rows(school_class, anonymise: bool) -> list[dict]` with keys `name, pages_read, stories_completed, stars, terms, avg_quiz_pct, last_active`, sorted by display name; when anonymised, names are `P01…` in that order.
  - `quiz_report(quiz, school_class, anonymise) -> dict`: `rows` (pupil → best score, attempts count) and `hardest: [{prompt, wrong_pct}]` from **first** attempts, sorted by most wrong first.
  - `to_csv(rows: list[dict]) -> str`.
  - Routes: `GET /dashboard/<class_id>`, `GET /dashboard/<class_id>/pupil/<pid>`, `GET /dashboard/<class_id>/quiz/<qid>`, `GET /dashboard/<class_id>/export/pupils.csv?anonymise=1`, `GET /dashboard/<class_id>/export/quiz-<qid>.csv?anonymise=1`. Charts receive JSON via `<script type="application/json" id="chart-data">`. Load Chart.js from `https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js`.

- [ ] **Step 1: Write failing tests**

```python
def test_class_summary_empty_class(...): all numeric values 0 / 0.0, no exception
def test_class_summary_numbers(...): hand-built fixture data → exact expected averages
def test_quiz_report_hardest_uses_first_attempts(...)
def test_pupil_rows_anonymised(...): names == ["P01", "P02"], no real names in to_csv output
def test_csv_export_default_anonymised(...): GET without param → no display names in body
def test_dashboard_other_teacher_404(...)
def test_individual_pupil_report(...)
```

- [ ] **Step 2: Run, confirm failures.**
- [ ] **Step 3: Implement.** Use stat cards at the top, four charts in a responsive grid, then a sortable pupil table (sorted by clicking headers with a small JS function). Include a class switcher when the teacher has more than one class. The page should stay plain and readable.
- [ ] **Step 4: Run, confirm pass.**
- [ ] **Step 5: Commit** `git commit -m "feat: teacher analytics dashboard and CSV reports (Module 6)"`

---

### Task 10: Module 8: multilingual narration

**Files:**
- Create: `susuyan/blueprints/narration.py`, template `narration/manage.html`, `static/js/narration.js`, `tests/test_narration.py`
- Modify: `stories/reader.html` (play button + data), `encyclopedia/detail.html` (listen button)

**Interfaces:**
- Produces:
  - `narration_source(page, lang) -> dict`: returns `{"type": "audio", "url": ...}` if an `AudioTrack` exists for that page and language; `{"type": "tts", "lang": "en-GB" | "ms-MY", "text": ...}` for `en` / `ms`; and `{"type": "none"}` for `kd` without a recording.
  - Routes: `GET /narration` (teacher: a table of stories × pages × 3 languages, with upload or replace per cell and a preview player), `POST /narration/<page_id>/<lang>` (file upload; allowed extensions `.mp3`, `.m4a`, `.ogg`, `.wav`; saved as `instance/uploads/audio/<story>-p<n>-<lang>.<ext>`), `POST /narration/<page_id>/<lang>/delete`, `GET /audio/<filename>` (serves uploads).
- `narration.js`: Play/Pause button. TTS uses `speechSynthesis`. For `ms` it picks a voice whose `lang` starts with `ms`, falls back to `id`, and failing that shows "Bahasa Melayu voice not available on this device". For `type: none` it shows "KadazanDusun recording not available yet". The auto-play-next toggle is stored in `localStorage` (wrapped in try/catch); when on, the end of narration goes to the next page (or the checkpoint).

- [ ] **Step 1: Write failing tests**

```python
def test_narration_source_prefers_recording(...)
def test_narration_source_tts_for_en_ms(...)
def test_narration_source_none_for_kd_without_audio(...)
def test_upload_audio_creates_track_and_replaces_old(...): second upload → still 1 AudioTrack, old file removed
def test_upload_rejects_bad_extension(...): .exe → no AudioTrack
def test_pupil_cannot_upload(...): → 403
```

- [ ] **Step 2: Run, confirm failures.**
- [ ] **Step 3: Implement.** Use `werkzeug.utils.secure_filename` to build filenames. The size limit comes from `MAX_CONTENT_LENGTH` (Task 1).
- [ ] **Step 4: Run, confirm pass.** Manual check: play EN and BM narration in Chrome on the laptop, and on a phone if possible.
- [ ] **Step 5: Commit** `git commit -m "feat: multilingual narration with TTS fallback and uploads (Module 8)"`

---

### Task 11: Module 9: feedback, issue reports and SUS

**Files:**
- Create: `susuyan/services/sus.py`, `susuyan/blueprints/feedback.py`, templates `feedback/{new,thanks,review,sus,sus_results}.html`, `tests/test_sus.py`, `tests/test_feedback.py`

**Interfaces:**
- Produces:
  - `sus_score(answers: list[int]) -> float`: exactly 10 values in 1–5, otherwise `ValueError`. Odd-numbered items (1st, 3rd, …) contribute `answer - 1`; even-numbered items contribute `5 - answer`; the sum is multiplied by 2.5.
  - `SUS_TEACHER_ITEMS`: the 10 standard SUS statements, verbatim. `SUS_PUPIL_ITEMS`: 10 child-friendly rewordings in the same order and polarity:
    1. "I would like to use Susuyan again."
    2. "Susuyan was confusing."
    3. "Susuyan was easy to use."
    4. "I needed help from a grown-up to use Susuyan."
    5. "All the parts of Susuyan worked well together."
    6. "Some things in Susuyan did not make sense."
    7. "My friends could learn to use Susuyan quickly."
    8. "Susuyan was hard to use."
    9. "I felt good using Susuyan."
    10. "I had to learn a lot before I could use Susuyan."
    The pupil form shows 5 faces mapped to 1–5; the teacher form shows "Strongly disagree" to "Strongly agree".
  - Routes: `GET/POST /feedback/new?story=&page=` (type: `comment|suggestion|technical|content`, rating 1–5 as faces, message optional for pupils / max 500 chars, required for teachers), `GET /feedback/review?type=&status=` (teachers: all feedback), `POST /feedback/<id>/status` (status `new|reviewed|resolved` + response note), `GET/POST /sus` (form picked by role, one response per user, a resubmit replaces it), `GET /sus/results` (teachers: mean, count and per-item averages, shown separately for pupils and teachers, plus a CSV export anonymised by default).
  - Pending pupils can see the forms, but on submit they get a "Thank you!" page and nothing is stored.

- [ ] **Step 1: Write failing tests**

```python
def test_sus_score_all_neutral(): assert sus_score([3]*10) == 50.0
def test_sus_score_best(): assert sus_score([5,1]*5) == 100.0
def test_sus_score_worst(): assert sus_score([1,5]*5) == 0.0
def test_sus_score_rejects_bad_input(): with pytest.raises(ValueError): sus_score([3]*9)
def test_pupil_feedback_attaches_story_page(...)
def test_pupil_feedback_message_too_long_rejected(...)
def test_teacher_sets_status_and_response(...)
def test_pupil_cannot_open_review(...): → 403
def test_pending_pupil_feedback_not_stored(...)
def test_sus_results_split_by_audience(...)
```

- [ ] **Step 2: Run, confirm failures.**
- [ ] **Step 3: Implement.** Add a "Feedback" link in the nav for both roles, and a "Tell us what you think" (SUS) link on the pupil home after they finish a story.
- [ ] **Step 4: Run, confirm pass.**
- [ ] **Step 5: Commit** `git commit -m "feat: feedback, issue reports and SUS questionnaire (Module 9)"`

---

### Task 12: Demo data, README and device check

**Files:**
- Create: `README.md`
- Modify: `susuyan/cli.py` (add `demo` command), `susuyan/templates/main/landing.html` (final landing page)
- Test: `tests/test_demo.py`

**Interfaces:**
- Produces: `flask --app susuyan demo`, which runs the seed, then creates (if missing) teacher `cikgu@susuyan.edu.my` / password `cikgu1234`, class "4 Bestari" with join code `DEMO42`, 5 confirmed pupils `murid1`…`murid5` / `murid1234`, and 1 pending pupil `murid6`, with varied progress, collected terms, checkpoint attempts, one teacher quiz with attempts, 3 feedback items and 4 SUS responses. Running it a second time changes nothing. It prints the credentials.

- [ ] **Step 1: Write failing test**

```python
def test_demo_command_idempotent(app, runner):
    runner.invoke(args=["demo"]); runner.invoke(args=["demo"])
    assert User.query.filter_by(role="pupil").count() == 6
    assert class_summary(SchoolClass.query.filter_by(join_code="DEMO42").one())["pupil_count"] == 6
```

- [ ] **Step 2: Run, confirm failure; implement; run, confirm pass.**
- [ ] **Step 3: Landing page.** Show the Susuyan name, a one-line description, "I'm a pupil" and "I'm a teacher" buttons (to login/register), and the two story covers.
- [ ] **Step 4: README.** Cover what Susuyan is, the module → file map (for the report and viva), setup commands, `seed` / `demo` / `run`, how to open it on a phone on the same Wi-Fi (`flask --app susuyan run --host 0.0.0.0`, then `http://<laptop-IP>:5000`; find the IP with `ipconfig`), how to run tests, and what still needs a human (KD translation, KD recordings, cultural verification, real illustrations). Note that OneDrive syncs `.venv`; the student may want to pause OneDrive syncing for it.
- [ ] **Step 5: Device check.** Run the full test suite. Then, in the in-app browser at 375px and desktop widths, walk through: register a pupil → teacher confirms consent → read Huminodun to the end, including checkpoints → see badges → encyclopedia → take the teacher quiz → feedback → SUS → teacher dashboard → CSV export. Fix layout problems found.
- [ ] **Step 6: Commit** `git commit -m "feat: demo data, landing page and README"`
