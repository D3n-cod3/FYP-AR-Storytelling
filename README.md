# Susuyan: Educational Support Web-Based Storytelling System

Susuyan helps primary school pupils learn **KadazanDusun culture** through interactive folktales. Pupils read and listen to the stories, collect cultural words, answer quizzes and earn badges. Teachers follow their progress on a dashboard.

All nine modules are built, including the Augmented Reality storybook (Module 7). The website design is in [docs/design/](docs/design/2026-10-22-susuyan-website-design.md) and its build plan in [docs/plans/](docs/plans/2026-10-22-susuyan-website.md); the AR design is in [docs/superpowers/specs/](docs/superpowers/specs/2026-11-20-ar-storybook-design.md) and its plan in [docs/superpowers/plans/](docs/superpowers/plans/2026-11-20-ar-storybook.md).

## Technology

| Part | What it uses |
|---|---|
| Pages | HTML, CSS, JavaScript (no framework) |
| Server | Python 3 + Flask |
| Database | Supabase PostgreSQL online, or SQLite on a laptop (one file: `instance/susuyan.db`) |
| Charts | Chart.js |
| Narration | Recorded audio files, or the browser's built-in text-to-speech |
| AR storybook | MindAR (recognises the printed card, in the browser) + three.js (the 3D book) |
| Hosting | Vercel (https://susuyan.vercel.app) |
| Tests | pytest (server) and `node --test` (AR browser code) |

## Where each module lives (for the report and viva)

| Module | Server code (Python) | Pages (templates) | Browser code (JS) |
|---|---|---|---|
| 1. User management and role-based authentication | `susuyan/blueprints/auth.py`, `blueprints/classes.py`, `decorators.py`, `forms.py` | `templates/auth/`, `templates/classes/` | |
| 2. Interactive digital storybook | `blueprints/stories.py`, `services/progress.py`, `services/seed.py` | `templates/stories/` | `static/js/reader.js` |
| 3. Cultural encyclopedia and term collection | `blueprints/encyclopedia.py` | `templates/encyclopedia/` | |
| 4. Interactive assessment and quiz | `services/quiz.py`, `blueprints/quizzes.py`, checkpoint route in `blueprints/stories.py` | `templates/quizzes/`, `templates/stories/checkpoint*.html` | `static/js/quiz-editor.js` |
| 5. Learning progress tracking and gamification | `services/badges.py`, `services/progress.py` | `templates/main/home.html` | `static/js/celebrate.js` |
| 6. Teacher analytics and reporting dashboard | `services/reports.py`, `blueprints/dashboard.py` | `templates/dashboard/` | `static/js/charts.js` |
| 7. Augmented reality storybook | `blueprints/ar.py` (pages and JSON API, reusing the reader's rules) | `templates/ar/` | `static/ar/js/` (`ar-app.js` main flow, `book-3d.js` 3D book, `quiz-box.js`, `narrate.js`, `page-art.js`) |
| 8. Multilingual audio narration | `blueprints/narration.py` | `templates/narration/` | `static/js/narration.js` |
| 9. User feedback and issue reporting | `blueprints/feedback.py`, `services/sus.py` | `templates/feedback/` | |

Other important files:

- `susuyan/models.py`: all database tables.
- `susuyan/__init__.py`: creates the app.
- `content/`: the stories, terms, badges and pictures. Edit these files to change content without touching code.
- `content/SOURCES.md`: what needs to be checked for cultural accuracy.
- `tests/`: automated tests, one file per area.

## First-time setup (Windows)

Open a terminal in this folder and run these commands once.

Create the virtual environment:

```bash
py -m venv .venv
```

Activate it:

```bash
.venv\Scripts\activate
```

Install the libraries:

```bash
pip install -r requirements.txt
```

Load the stories and create the demo accounts:

```bash
flask --app susuyan demo
```

The `demo` command prints the demo logins:

| Who | Username | Password |
|---|---|---|
| Teacher | `cikgu` | `cikgu1234` |
| Pupils (consent confirmed) | `murid1` … `murid5` | `murid1234` |
| Pupil waiting for consent | `murid6` | `murid1234` |

Class **4 Bestari** has the join code **DEMO42**.

If you only want the stories without demo accounts, run `flask --app susuyan seed` instead.

## Database: SQLite or Supabase

Without a `.env` file, Susuyan uses a local SQLite file (`instance/susuyan.db`). For the online
version it uses **Supabase** (PostgreSQL), project `susuyan` in Singapore:

1. Copy `.env.example` to `.env`.
2. In the Supabase dashboard, open the project, click **Connect**, choose **Session pooler**,
   copy the connection string into `SUSUYAN_DATABASE_URL` and put your database password in it.
3. First time only, copy the local data across: `flask --app susuyan copy-data`

The tables were created from `tools/supabase/schema.sql`. Row Level Security is on with no
policies, so Supabase's public API cannot read pupils' data; the website connects directly.
Free Supabase projects pause after about a week without use; restore it from the dashboard
before a demo. The automated tests always use a temporary in-memory database.

## Running the website

Activate the virtual environment first (`.venv\Scripts\activate`), then start the server:

```bash
flask --app susuyan run --debug
```

Open **http://localhost:5000** in a browser.

### Opening it on a phone (same Wi-Fi)

1. Start the server so other devices can reach it:

   ```bash
   flask --app susuyan run --host 0.0.0.0
   ```

2. Find your laptop's IP address with `ipconfig`. Look for the "IPv4 Address", for example `192.168.1.23`.
3. On the phone, open `http://192.168.1.23:5000`.
4. If the phone cannot connect, allow Python through Windows Firewall for private networks.

The AR camera needs **https**, so test AR on the live site (see "Publishing online").

## Checking everything before a demo

Run an end-to-end check of modules 1-9 against the real database (Supabase when `.env` is set).
It signs up a throwaway pupil and quiz, uses every feature as a teacher and a pupil, then deletes
everything it created:

```bash
python tools/smoke_check.py
```

## Running the tests

```bash
python -m pytest -q
```

The AR storybook's browser code (page turning, text wrapping, quiz wording, voices, swipes) has its own tests:

```bash
node --test "tests/js/*.test.mjs"
```

## AR storybook (Module 7)

1. Print the Susuyan AR card: log in and open **/ar/card** (or **📱 AR → Print the AR card**). Print in colour on plain, not glossy, paper. One card works for every story.
2. On a phone, open **/ar** on the live site (it needs https), allow the camera and point it at the card.
3. Choose a story, then read it as a 3D book on the card: Back/Next or swipe, EN/BM/KD, 🔊 Listen, and word buttons. Checkpoint quizzes pop up over the book, and everything is saved in the same progress as the website.

The AR buttons are shown when the setting `SUSUYAN_AR_ENABLED=1` is set (on Vercel it is). The `/ar` page works either way. The card's artwork is made by `tools/ar/make_card.py`; after changing it, open `tools/ar/compile.html` (served from `tools/ar`) to make a new `card.png` and `card.mind`, and copy both into `susuyan/static/ar/`.

## Changing the content

- **Story text and checkpoint questions:** edit `content/stories/huminodun.json` or `kinabalu.json`.
- **Cultural words:** edit `content/terms.json`.
- **Pictures:** replace the files in `content/images/`. The current ones are placeholders made by `tools/make_placeholder_art.py`.

After editing, run `flask --app susuyan seed`. This updates the database **without deleting** pupils' progress.

**KadazanDusun text.** Each page's `"kd"` field currently says `"translation needed"`. Until it is filled in, the reader shows the English text with a notice.

**Narration recordings.** Log in as a teacher and go to **Narration** to upload a recording for any page and language. KadazanDusun narration only plays once a recording is uploaded. Recordings (up to 10 MB each) are saved in the database, so they last on the online version too.

## Notes on narration voices

English and Bahasa Melayu use the browser's text-to-speech when no recording exists. Which voices are available depends on the device:

- Chrome on Android and desktop Chrome usually have them.
- If a device has no Malay voice, Susuyan tries an Indonesian voice instead.
- If there is no voice at all, it shows "Bahasa Melayu voice not available on this device".

Uploaded recordings always work.

## Children's privacy (beta testing)

- **Pending until consent:** new pupils start as *waiting for consent*, and nothing they do is saved until a teacher presses **Consent received** on the class page. Words they unlock while reading are kept only in their browser's login cookie and are forgotten when they log out. Keep the signed parental consent forms on paper.
- **Minimal data:** pupils give only a nickname, a username and a password.
- **Deleting data:** teachers can delete a pupil, or a whole class, together with all of their data.
- **Anonymised exports:** CSV downloads replace names with codes (P01, P02…) unless you choose "with names".
- **SUS results:** **Feedback → SUS results** shows separate scores for pupils (child-friendly wording) and teachers (standard SUS), with a CSV download.

## Publishing online

The site runs on Vercel, in Singapore next to the Supabase database: https://susuyan.vercel.app.
Vercel's settings hold `SUSUYAN_DATABASE_URL`, `SUSUYAN_DB_PASSWORD`, `SUSUYAN_SECRET_KEY` and `SUSUYAN_AR_ENABLED`.
To publish the current code:

```bash
vercel deploy --prod
```

(If PowerShell says `vercel` isn't recognised, use `npx.cmd vercel deploy --prod`.)

## OneDrive note

This folder is inside OneDrive. OneDrive will try to sync the `.venv` folder, which holds thousands of small files. You can right-click `.venv` and choose **Free up space**, or pause syncing while you work. The `.venv`, `instance` and `.superpowers` folders are excluded from git.

## Still needs a human

- [ ] KadazanDusun story text from a fluent speaker or a published version
- [ ] KadazanDusun narration recordings
- [ ] Proofreading of the Bahasa Melayu text
- [ ] Checking the cultural content against published sources (`content/SOURCES.md`)
- [ ] Real illustrations to replace the placeholders
- [ ] The university's ethics and parental consent forms
