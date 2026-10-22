# Susuyan — Storytelling Website Design (Phase 1, no AR)

**Date:** 2026-10-22
**Status:** Draft for approval
**Scope of this document:** the web-based storytelling system covering Modules 1–6, 8 and 9. Module 7 (AR) is out of scope for this phase, but the design leaves room for it.

---

## 1. Intent — what this is and why

Susuyan ("story" in KadazanDusun) is a Final Year Project: an educational website that helps **primary school pupils** learn **KadazanDusun culture** by reading and listening to folktales, and helps **teachers** monitor that learning.

The supervisor has asked for a working website that delivers every module's functionality **except AR** first. AR (Module 7) will be added later, viewed on a phone camera.

Success for this phase:
- A pupil can sign up, read both storybooks page by page on a laptop or phone, hear narration, collect cultural terms, answer checkpoint and teacher quizzes, and see stars, badges and progress.
- A teacher can create a class, write and assign quizzes, see class and individual progress in charts, and review feedback.
- The student (the developer) can explain every part of the code in a viva. Simplicity beats cleverness.

## 2. Goals, non-goals, anti-goals

**Goals**
- All functionality of Modules 1, 2, 3, 4, 5, 6, 8, 9.
- Works well on phones as well as laptops (responsive). Phones matter because AR will later run on them.
- Runs on the student's laptop for the demo; can be published online later.
- Content (stories, terms, checkpoint quizzes) lives in editable data files, so it can be corrected without changing code.

**Non-goals (this phase)**
- AR / 3D (Module 7). Only placeholders and a "coming soon" entry point.
- Building a teacher tool for *writing storybooks*. The two stories are pre-developed content.
- Professional illustrations or recorded voices. Placeholders are used until real assets exist.
- Multi-school / multi-admin management.

**Anti-goals (would be failure even if it "works")**
- Code too complex for the student to explain or maintain.
- Cultural details presented as authoritative when they have not been checked. Content must be easy to correct.
- Interfaces too small or text-heavy for primary school children.

## 3. Constraints

- Student knows: C++, C#, HTML, CSS, JavaScript, Python. Stack must stay within (or very close to) this.
- Must run locally on Windows for the demo.
- Must be reachable from a phone browser (same Wi-Fi now; online hosting later). Camera/AR later requires HTTPS, which hosting provides.
- No budget assumed: free libraries and free hosting only.

## 4. Decisions made with the student

- **Stack:** HTML, CSS, JavaScript front end; **Python + Flask** back end; **SQLite** database; **Chart.js** for charts.
- **Users:** primary school pupils and teachers.
- **Stories:** (1) *The Legend of Huminodun* — origin of rice and the Kaamatan festival; (2) *The Legend of Mount Kinabalu* — the waiting widow. Character design and storyline writing are delegated to the builder (Claude), based on well-known versions.
- **Narration languages:** Bahasa Melayu, KadazanDusun, English.
- **AR (later):** phone camera, image-based tracking — scanning a printed book cover/page shows the matching storybook or 3D scene.

## 5. System overview

```
Browser (laptop / phone)
   │  HTML pages (Jinja templates) + CSS + vanilla JS
   ▼
Flask app (Python)
   ├── auth        — register / login / logout / profile, role checks
   ├── stories     — library, page reader, term unlocks, checkpoint quizzes
   ├── encyclopedia— term list, term detail, locked/unlocked state
   ├── quizzes     — teacher create/assign, pupil take, instant feedback
   ├── progress    — progress, stars, badges (pupil home)
   ├── teacher     — dashboard, class + pupil reports, charts, CSV export
   ├── narration   — audio upload (teacher), audio lookup per page/language
   └── feedback    — submit feedback / issue reports, teacher review
   ▼
SQLite database (one file)   +   content/ folder (story JSON, images, audio)
```

Flask "blueprints" give one Python file per module, which maps directly onto the nine modules in the report.

Libraries (all free, all standard for Flask):
- `Flask`, `Flask-SQLAlchemy` (database), `Flask-Login` (sessions), `Flask-WTF` (forms + CSRF protection), `Werkzeug` (password hashing — ships with Flask).
- Front end: no framework. Chart.js from a CDN. Browser Web Speech API for English and Bahasa Melayu text-to-speech.

## 6. Module designs

### Module 1 — User management and role-based authentication
- **Roles:** `pupil`, `teacher`. Teachers also act as administrators for feedback review.
- **Teacher registration:** name, email, password. After login, a teacher creates one or more **classes**; each class gets a short **join code** (e.g. `KDN4A7`).
- **Pupil registration:** display name, username (no email — young children), password, class join code. A pupil belongs to one class.
- **Login / logout** for both. Passwords stored as hashes only.
- **Profile:** change display name, password, and an avatar chosen from a small set of built-in pictures (no photo uploads for children). Pupils can also see their class; teachers can see their classes.
- **Access control:** every route declares which role may use it. Pupils never see teacher pages; teachers see pupil-facing pages in a read-only "preview" so they know what pupils see.
- **Teacher can reset a pupil's password** from the class page (children forget passwords).

### Module 2 — Interactive digital storybook
- **Library page:** two story cards with cover, title, short summary, progress bar and stars earned.
- **Reader:** one page at a time — illustration on top, text below on phones; side by side on wide screens. Previous / Next buttons, page dots, keyboard arrows, swipe on phones.
- **Language switch** (EN / BM / KD) for the page text, remembered per pupil.
- **Highlighted cultural terms** in the text. Tapping one shows a popup (word, meaning, pronunciation) and unlocks it in the pupil's collection (Module 3).
- **Checkpoints:** some pages are followed by a short quiz (Module 4). The pupil answers before moving on.
- **Resume:** the reader reopens at the pupil's furthest page.
- **Story length:** about 10–12 pages each, 2–4 short sentences per page, written for upper primary reading level.
- **AR hook:** pages may carry an `ar_scene` id; for now these show a disabled "View in AR — coming soon" badge.

**Content format:** each story is one JSON file in `content/stories/`, loaded into the database by a seed command. Example shape:

```json
{
  "slug": "huminodun",
  "title": {"en": "...", "ms": "...", "kd": "..."},
  "cover": "huminodun/cover.svg",
  "pages": [
    {
      "number": 1,
      "image": "huminodun/p1.svg",
      "text": {"en": "...", "ms": "...", "kd": "..."},
      "terms": ["kaamatan"],
      "checkpoint": null,
      "ar_scene": null
    }
  ]
}
```

### Module 3 — Cultural encyclopedia and term collection
- **Term record:** KadazanDusun word, pronunciation guide (simple syllables, e.g. "ka-a-ma-tan"), meaning in EN and BM, cultural explanation, category (food, festival, belief, object, place, music, people), picture, optional audio, and which story/page introduces it.
- **Unlocking:** a term unlocks when the pupil reaches the page that introduces it (or taps it). Collected terms are stored per pupil with the date.
- **Encyclopedia page:** grid of term cards. Locked terms show as silhouettes with "Find me in *story name*". Filter by category and story; search by word.
- **Term detail:** full explanation, "Listen" button (recorded audio if present, otherwise text-to-speech of the pronunciation guide), and a link back to the story page.
- **Teacher view** sees all terms unlocked and can see which pupils have collected them.
- Target: about 8–10 terms per story.

### Module 4 — Interactive assessment and quiz
Two kinds, sharing one quiz engine:

1. **Checkpoint quizzes** (built into stories, from the JSON): 2–3 multiple-choice questions after selected pages (about 3 checkpoints per story). Instant right/wrong feedback with a short explanation; the pupil can retry wrong answers. Stars: 3 for all correct first time, 2 for one mistake, 1 for completing.
2. **Teacher-assigned quizzes:** a teacher creates a quiz (title, instructions, questions), assigns it to a class with an optional due date. Question types: multiple choice (single answer) and true/false. Each question can have an explanation shown after answering. Pupils see assigned quizzes on their home page, take them once (teacher can allow retakes), and get the score plus correct answers and explanations immediately.

Scores, answers and attempt times are stored for Modules 5 and 6.

### Module 5 — Learning progress tracking and gamification
- **Tracked:** pages read per story, story completion, terms collected, checkpoint stars, teacher-quiz scores, time of last activity.
- **Pupil home ("My Journey"):** progress bar per story, total stars, terms collected (x / total), badges earned and locked badges with how to earn them, and assigned quizzes still to do.
- **Badges** (rule-based, checked after each activity):
  - *First Steps* — read your first page
  - *Story Finisher* — finish a story (one per story)
  - *Culture Explorer* — finish both stories
  - *Word Collector* — collect 5 terms; *Word Keeper* — collect all terms
  - *Sharp Mind* — get 3 stars on a checkpoint
  - *Quiz Champion* — score 100% on a teacher quiz
- New badges and stars show a small celebration popup.

### Module 6 — Teacher analytics and reporting dashboard
- **Class overview:** number of pupils, average story completion, average quiz score, total terms collected, active pupils in the last 7 days.
- **Charts (Chart.js):** story completion per story (bar), quiz average per quiz (bar), terms collected per pupil (bar), activity over time (line).
- **Pupil table:** each pupil's pages read, stories completed, stars, terms, average quiz score, last active. Sortable; click a pupil for an individual report.
- **Quiz report:** per quiz, each pupil's score and the questions most often answered wrong.
- **Export:** download the pupil table or a quiz report as CSV (for the report and for teachers).

### Module 8 — Multilingual audio narration
- Each page has a **Play narration** button and uses the language currently selected in the reader.
- **Audio source, in order:**
  1. A recorded audio file for that page and language, if one exists.
  2. Otherwise, for English and Bahasa Melayu, the browser's built-in text-to-speech.
  3. For KadazanDusun there is no computer voice, so pages without a recording show "KadazanDusun recording not available yet".
- **Teacher upload page:** for each story page and language, upload or replace an MP3/M4A file. This is how real KadazanDusun recordings get added.
- Play / pause, plus auto-play the next page when the narration ends (on/off).

### Module 9 — User feedback and issue reporting
- **Form** (pupils and teachers): type (comment, suggestion, technical problem, content error), satisfaction rating 1–5 shown as faces for children, message, and automatically attached page/story if sent from the reader ("Report a problem with this page").
- **Teacher review page:** list with filters by type and status; status can be set to New, Reviewed or Resolved; teachers can add a response note.
- **SUS questionnaire (supports Objective 3):** an optional page with the standard 10 System Usability Scale questions; the system calculates each response's SUS score and shows the average to teachers. Small to build, and saves manual work during beta testing.

## 7. Data model (tables)

- `users` — id, role, display_name, username, email (teachers), password_hash, avatar, class_id (pupils), created_at
- `classes` — id, name, join_code, teacher_id
- `stories` — id, slug, titles (en/ms/kd), summary, cover, page_count
- `pages` — id, story_id, number, image, text_en, text_ms, text_kd, ar_scene
- `terms` — id, slug, word, pronunciation, meaning_en, meaning_ms, explanation, category, image, audio, story_id, page_number
- `page_terms` — page_id, term_id
- `audio_tracks` — id, page_id, language, file_path, uploaded_by, uploaded_at
- `quizzes` — id, kind (`checkpoint`/`teacher`), title, story_id + after_page (checkpoint), created_by, allow_retake
- `questions` — id, quiz_id, type, prompt, explanation, position
- `choices` — id, question_id, text, is_correct
- `quiz_assignments` — id, quiz_id, class_id, due_date
- `quiz_attempts` — id, quiz_id, user_id, score, max_score, stars, started_at, finished_at
- `attempt_answers` — id, attempt_id, question_id, choice_id, is_correct
- `reading_progress` — user_id, story_id, furthest_page, completed_at, last_read_at
- `collected_terms` — user_id, term_id, collected_at
- `badges` — id, slug, name, description, icon; `user_badges` — user_id, badge_id, earned_at
- `feedback` — id, user_id, type, rating, message, story_id, page_number, status, response, created_at
- `sus_responses` — id, user_id, answers (10 values), score, created_at

## 8. Look and feel

- Mobile first. Large tap targets (≥ 44 px), large readable font for the story text, few words per screen for pupils.
- Visual theme inspired by KadazanDusun traditional dress (black with gold and red trim) and the paddy field (greens and warm yellows). Cheerful but not cluttered.
- The pupil interface is playful (stars, badges, celebrations). The teacher interface is plain and data-focused.
- Interface labels in English for now, with labels kept in one place so a Bahasa Melayu interface can be added later.

## 9. Content and assets

- **Story text:** written in English by the builder, based on well-known versions of both legends; Huminodun's sacrifice told gently, as love and giving.
- **Bahasa Melayu text:** translated by the builder; the student should proofread.
- **KadazanDusun text:** the builder cannot write reliable KadazanDusun. Pages keep a KD field marked *"translation needed"*, with KD terms used inside the English/BM text where natural. The student needs a fluent speaker (or a published KD version) for the KD text and the KD audio recordings.
- **Illustrations:** simple, consistent SVG scene illustrations made by the builder as placeholders, easy to replace with drawn art later.
- **Cultural accuracy:** a `content/SOURCES.md` file lists what each story and term is based on and what still needs verification, so the student can check it against published sources before submission.

## 10. Running and publishing

- **Local:** install Python, run `pip install -r requirements.txt`, then `flask --app susuyan seed` (creates the database and loads content plus demo accounts), then `flask --app susuyan run`.
- **Phone on the same Wi-Fi:** run with `--host 0.0.0.0` and open the laptop's IP address on the phone.
- **Demo accounts:** one teacher, one class, and a few pupils with some progress, so the dashboard has data during the demo.
- **Online (later):** PythonAnywhere free tier (it keeps the SQLite file between restarts, unlike some free hosts). Gives HTTPS, which the AR camera will need.

## 11. Quality

- Automated tests with `pytest` for the important rules: role access, registration with a class code, term unlocking, quiz scoring and stars, and badge awarding.
- Manual check on a laptop browser and a phone browser for each module.

## 12. Build order (step by step)

1. Project setup, database, base layout, Module 1 (auth, roles, classes, profile).
2. Story content (both stories, terms, illustrations) + Module 2 reader.
3. Module 3 encyclopedia and term unlocking.
4. Module 4a checkpoint quizzes, then 4b teacher quizzes.
5. Module 5 progress, stars, badges, pupil home.
6. Module 6 teacher dashboard and reports.
7. Module 8 narration (text-to-speech + teacher audio upload).
8. Module 9 feedback, issue reports, SUS.
9. Polish, demo data, phone testing, README with run instructions.

Each step ends with something the student can open and try.

## 12a. Children's privacy and consent (real pupils in beta testing)

Real primary school pupils will use the system during beta testing, so:
- **Consent on sign-up:** pupil registration includes a simple child-friendly assent step ("I agree to try Susuyan and share what I think"). The account starts as *pending* until the teacher confirms that **parental consent** has been received (the paper consent form itself stays outside the system). Pending pupils can log in but no activity data is recorded until confirmed. The teacher sees pending pupils on the class page with a "Consent received" button.
- **Minimal personal data:** pupils give only a display name (first name or nickname), a username and a password. No email, photo, age, school or address is collected.
- **Deleting data:** a teacher can delete a pupil, which removes the account and all their progress, attempts, badges, feedback and SUS responses. A teacher can also delete a whole class after the study.
- **Anonymised exports:** CSV exports offer an "anonymise" option (on by default) that replaces names with codes (P01, P02…), suitable for the thesis.
- **Children's free text:** pupils' feedback messages are visible only to teachers and are limited in length; pupils choose from simple feedback types and face ratings first, with free text optional.
- **SUS for two audiences:** teachers answer the standard 10-question SUS. Pupils answer a child-friendly version of the same 10 items (simpler wording, face scale mapped to the 1–5 scale), scored the same way. Results are reported separately for pupils and teachers.

The student should confirm with their supervisor what the university's ethics process requires (e.g. consent form wording) — the system supports it but does not replace it.

## 13. Builder's calls (settled after review — student to check)

- **Re-seeding keeps pupil data.** The seed command updates stories, pages, terms and checkpoint questions in place, matching them by stable slugs/ids in the JSON (stories by `slug`, pages by story + number, terms by `slug`, checkpoint questions by an `id` field). It never drops tables, so reading progress, collected terms, attempts, badges and uploaded audio survive content corrections.
- **Which attempt counts:** every attempt is stored. Scores, averages, stars and badges use the pupil's **best** attempt. The "most often answered wrong" report uses **first** attempts, because that reflects real understanding. Checkpoint stars keep the best result when a story is re-read.
- **Multiple teachers:** this prototype assumes one school. Any teacher can see all feedback and SUS results. Narration audio and story content are shared by everyone, because they belong to the story rather than to a class. Quizzes and classes belong to the teacher who created them, and other teachers can't see them.

## 14. Left to the builder

- Exact page layouts, colours, icons and illustration style within section 8.
- Wording of stories, quiz questions, term explanations (subject to the student's later verification).
- Folder structure and code organisation within the Flask-blueprint approach above.
- Exact star thresholds and badge icons.
