# Module 7: AR Storybook Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Pupils scan one printed Susuyan AR card with a phone, pick a story, and read it as a 3D book on the card, with words, narration, language switch, checkpoint quizzes and the same saved progress as the website.

**Architecture:** A new `ar` blueprint serves the camera page, the printable card page, and a small JSON API that wraps the existing services (`progress`, `quiz`, `badges`, `narration`), so AR and the website share one set of rules and records. The browser side is plain ES modules under `susuyan/static/ar/js/`: MindAR image tracking with three.js draws the book, and an HTML overlay holds the controls and pop-ups. Pure logic (device check, book navigation, text wrapping) lives in small modules tested with `node --test`.

**Tech Stack:** Flask 3, Jinja, pytest; three.js `0.160.0` and MindAR `1.2.5` (`mindar-image-three.prod.js`) from cdn.jsdelivr.net via an import map; Node 24 `node:test` for the pure JS modules.

**Spec:** `docs/superpowers/specs/2026-11-20-ar-storybook-design.md`

## Global Constraints

- Works in iPhone Safari (student's iPhone 16 Plus) and Android Chrome; no app install. Camera needs https, so phone testing happens on https://susuyan.vercel.app.
- All tracking runs in the browser; no camera frames are uploaded or stored.
- One card for every story. Prompt text exactly: `Point your camera at your Susuyan AR card 📖`. Lost-card hint exactly: `Point back at your card to move the book`.
- Same rules as the website: one page at a time, checkpoint before the page after it, nothing saved unless `user.can_be_tracked`. The server enforces them; the browser never decides on its own.
- AR progress, stars, words and badges go into the existing tables. No new tables or columns.
- Entry points (AR buttons, nav entry) show only when `SUSUYAN_AR_ENABLED=1`; the `/ar` address always works (login required).
- Teacher-assigned quizzes stay on the website.
- Pinned CDN versions only: `three@0.160.0`, `mind-ar@1.2.5`.
- Every new JSON endpoint: login required, CSRF header on POST (`X-CSRFToken`, as `static/js/reader.js` does), fixed small query count.
- Build must-haves (Tasks 1–9) before polish (Tasks 10–12). Polish may be cut if week 13 is close.
- Existing 202 tests keep passing; the website reader is unchanged except for the AR button replacing the "coming soon" badge.

## Review Focus

- **Pupil without consent** reads in AR: pages open freely and quizzes are marked, but nothing is saved and no badges appear. → test in Task 4 and Task 5.
- **Calling the API for a locked page** (page beyond `allowed_page`, or past an unanswered checkpoint) must be refused, not recorded. → test in Task 5.
- **Card lost mid-page** (hand moves, card covered): the book must stay visible and the hint must show; re-finding the card must not reset the page. → manual check in Task 7, pure state test in Task 6.
- **Camera denied or no camera / laptop:** a friendly message with a link to the normal reader, never a blank screen. → `device.js` test in Task 3, manual check on iPhone.
- **KadazanDusun page not translated** ("translation needed"): show English with the same notice as the website. → test in Task 4 (`kd_missing`), rendering check in Task 6.

---

### Task 1: AR switch, routes and entry points

**Files:**
- Modify: `susuyan/config.py` (add `AR_ENABLED`), `susuyan/__init__.py` (register blueprint, context processor)
- Create: `susuyan/blueprints/ar.py`, `susuyan/templates/ar/index.html` (placeholder body for now), `susuyan/templates/ar/card.html`
- Modify: `susuyan/templates/_nav.html`, `susuyan/templates/stories/library.html`, `susuyan/templates/stories/reader.html` (remove the `ar-badge` "coming soon" span), `susuyan/static/css/app.css` (remove `.ar-badge`, add `.btn-ar`)
- Test: `tests/test_ar_pages.py`

**Interfaces:**
- Produces: `Config.AR_ENABLED: bool` = `os.environ.get("SUSUYAN_AR_ENABLED") == "1"` (`TestConfig` inherits False); template variable `ar_enabled` on every page; blueprint `ar` with endpoints `ar.index` (`GET /ar`) and `ar.card` (`GET /ar/card`), both `@login_required`.

- [ ] **Step 1: Write the failing tests** in `tests/test_ar_pages.py`:
  - `test_ar_pages_need_login`: logged-out `GET /ar` and `GET /ar/card` → 302 to `/login`.
  - `test_ar_page_works_even_when_switch_is_off`: logged-in pupil, `app.config["AR_ENABLED"] = False`, `GET /ar` → 200 and body contains `Point your camera at your Susuyan AR card`.
  - `test_ar_buttons_hidden_when_switch_off` / `test_ar_buttons_shown_when_switch_on`: `GET /stories` and `GET /stories/demo/1` (with `demo_story`) contain `href="/ar"` only when `AR_ENABLED` is True.
  - `test_coming_soon_badge_is_gone`: reader page with `demo_story` (page 2 has an `ar_scene`) does not contain `coming soon`.
  - `test_card_page_links_printable_card`: `GET /ar/card` contains `/static/ar/card.png`.
- [ ] **Step 2: Run** `.venv/Scripts/python -m pytest tests/test_ar_pages.py -v` → all FAIL (404 / missing text).
- [ ] **Step 3: Implement.** Add the config line, `@app.context_processor` returning `{"ar_enabled": app.config["AR_ENABLED"]}`, the blueprint with the two routes, the templates (card page: heading "Susuyan AR card", the image, a Print button using `window.print()`, and the printing tips from the spec: print in colour, keep it flat, not glossy). AR link: in the nav for both roles (`📱 AR`), a big button on the library page and next to the language switch in the reader, all wrapped in `{% if ar_enabled %}`. Comments in the same plain style as the rest of the code.
- [ ] **Step 4: Run** the test file → PASS, then the full suite `.venv/Scripts/python -m pytest -q` → all pass.
- [ ] **Step 5: Commit** `feat(ar): AR switch, /ar and /ar/card pages, entry buttons`.

### Task 2: The Susuyan AR card and its tracking file

**Files:**
- Create: `tools/ar/card.svg` (artwork source), `tools/ar/compile.html` (one-off browser page that rasterises the SVG and compiles it), `susuyan/static/ar/card.png` (1600 × 1131 px, A5 landscape), `susuyan/static/ar/card.mind`
- Test: `tests/test_ar_pages.py` (add one test)

**Interfaces:**
- Produces: `/static/ar/card.png` (printable) and `/static/ar/card.mind` (MindAR target index 0).

- [ ] **Step 1: Write the failing test** `test_card_files_exist`: both files exist under `susuyan/static/ar/`, `card.mind` is larger than 10 kB, `card.png` starts with the PNG signature.
- [ ] **Step 2: Run** it → FAIL.
- [ ] **Step 3: Design `card.svg`.** Same palette and style as `static/css/app.css` and `tools/make_placeholder_art.py`: linangkit border, the three children in traditional clothes, Mount Kinabalu, rice paddies, the word "Susuyan" and "AR card". Tracking needs lots of uneven, high-contrast detail with no large flat areas and no repeating symmetric pattern in the middle; keep the border pattern to the edges.
- [ ] **Step 4: Build `compile.html`.** Loads `card.svg` into an `<img>`, draws it on a 1600 × 1131 canvas (white background), offers the PNG download, then runs `new MINDAR.IMAGE.Compiler()` from `https://cdn.jsdelivr.net/npm/mind-ar@1.2.5/dist/mindar-image.prod.js`: `compileImageTargets([img], progress => …)` then `exportData()` → download as `card.mind`. Show the compiler's feature-point preview so weak areas are visible.
- [ ] **Step 5: Run it** in the browser pane (serve the folder with `.venv/Scripts/python -m http.server 8765 --directory tools/ar`), save both downloads into `susuyan/static/ar/`. If the preview shows few points, add detail to the SVG and repeat.
- [ ] **Step 6: Run** the test → PASS. **Commit** `feat(ar): Susuyan AR card artwork and MindAR target`.

### Task 3: Camera page and card scanning on the iPhone (first milestone)

**Files:**
- Modify: `susuyan/templates/ar/index.html`
- Create: `susuyan/static/ar/js/device.js`, `susuyan/static/ar/js/ar-app.js`, `susuyan/static/ar/ar.css`
- Test: `tests/js/device.test.mjs`

**Interfaces:**
- Produces (`device.js`): `export function arSupport({ userAgent, maxTouchPoints, hasGetUserMedia }) -> "ok" | "not-phone" | "no-camera"`. Phone/tablet = mobile UA (`/Android|iPhone|iPad|iPod|Mobile/i`) **or** iPadOS (Macintosh UA with `maxTouchPoints > 1`).
- Produces (`ar-app.js`): `startTracking({ container, onFound, onLost }) -> Promise<{ anchorGroup, scene, camera, renderer, stop() }>` wrapping `MindARThree({ container, imageTargetSrc: "/static/ar/card.mind", filterMinCF: 0.0001, filterBeta: 0.001, uiScanning: "no", uiLoading: "no" })` with `addAnchor(0)`.
- Template: import map `three` → `https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js`, `three/addons/` → `.../three@0.160.0/examples/jsm/`, `mindar-image-three` → `https://cdn.jsdelivr.net/npm/mind-ar@1.2.5/dist/mindar-image-three.prod.js`; `<meta name="csrf-token">`; full-screen container; overlay with the prompt text from Global Constraints; hidden "needs a phone" and "camera blocked" panels, each with a link back to `/stories`.

- [ ] **Step 1: Write the failing test** `tests/js/device.test.mjs` (node:test): iPhone UA → `"ok"`; Android Chrome UA → `"ok"`; Windows Chrome UA with 0 touch points → `"not-phone"`; Macintosh UA with 5 touch points (iPad) → `"ok"`; iPhone UA with `hasGetUserMedia: false` → `"no-camera"`.
- [ ] **Step 2: Run** `node --test tests/js/` → FAIL (module missing).
- [ ] **Step 3: Implement `device.js`**, then `ar-app.js`: on load, check `arSupport`; show the matching panel or start tracking. While scanning, show the prompt. On first `onFound`, hide the prompt and put a test plane (card-sized, gold, 50% opacity) on the anchor. If `start()` rejects (permission denied), show the camera-blocked panel with "Allow the camera for this site in your browser settings, then reload."
- [ ] **Step 4: Run** `node --test tests/js/` → PASS; full pytest suite → pass.
- [ ] **Step 5: Deploy and test on the iPhone.** `vercel deploy --prod` (switch still off). The student opens https://susuyan.vercel.app/ar in Safari on the iPhone 16 Plus, allows the camera, points at the printed card (and at the card on a laptop screen). Expected: prompt shows, plane appears on the card and follows it. Also check a laptop shows the "needs a phone" panel. **Stop here and fix tracking before Task 6 if this fails.**
- [ ] **Step 6: Commit** `feat(ar): camera page with card tracking and device checks`.

### Task 4: AR API — stories and story content

**Files:**
- Modify: `susuyan/blueprints/ar.py`, `susuyan/blueprints/narration.py` (add batch helper)
- Test: `tests/test_ar_api.py`, `tests/test_query_counts.py`

**Interfaces:**
- Produces `narration_sources(pages) -> dict[(page_id, lang), dict]` in `narration.py`: one `AudioTrack` query for all pages; same dict shapes as `narration_source`.
- Produces `GET /api/ar/stories` →
  `{"stories": [{"slug", "title": {"en","ms","kd"}, "cover": url, "page_count", "furthest_page", "completed"}]}` in `Story.position` order.
- Produces `GET /api/ar/stories/<slug>` (404 for unknown slug) →
  ```json
  {"slug": "...", "title": {"en": "", "ms": "", "kd": ""}, "cover": "/content/...", "page_count": 4,
   "lang": "en", "tracked": true, "allowed_page": 1, "start_page": 1,
   "pages": [{"number": 1, "image": "/content/...", "text": {"en": "", "ms": "", "kd": ""}, "kd_missing": true,
              "terms": ["t1"], "checkpoint": false, "checkpoint_passed": false,
              "narration": {"en": {...}, "ms": {...}, "kd": {...}}}],
   "terms": {"t1": {"word": "", "pronunciation": "", "meaning": {"en": "", "ms": ""}, "image": null, "url": "/encyclopedia/t1"}}}
  ```
  `start_page` = furthest page reached (1 if none), the website's resume rule. `kd_missing` uses `stories.page_text`'s rule. `tracked` = `current_user.can_be_tracked`.

- [ ] **Step 1: Write the failing tests** in `tests/test_ar_api.py` (use `demo_story`, `login`, `pupil`): list returns `demo` with `page_count == 4`; content for a new pupil has `allowed_page == 1`, `start_page == 1`, page 2 `checkpoint == True`, page 1 `terms == ["t1"]`, page 1 `kd_missing == True`, `terms["t1"]["url"] == "/encyclopedia/t1"`; after `record_page_read` pages 1–2 → `start_page == 2`, `allowed_page == 2` (checkpoint blocks); pupil with `consent="pending"` → `tracked == False` and `allowed_page == 4`; unknown slug → 404; logged out → 302 to `/login` (Flask-Login's normal behaviour, same as the existing `/api/reader-lang`).
- [ ] **Step 2:** Add `("/api/ar/stories", 8)` and `("/api/ar/stories/demo", 12)` to `test_pupil_pages_make_few_queries`.
- [ ] **Step 3: Run** both files → FAIL.
- [ ] **Step 4: Implement** both endpoints and `narration_sources`, reusing `get_progress`, `checkpoint_pages`, `allowed_page`, `page_text` and loading pages with their terms in one go (`selectinload(Page.terms)`).
- [ ] **Step 5: Run** → PASS; full suite → pass. **Commit** `feat(ar): story list and story content API`.

### Task 5: AR API — reading pages and checkpoints

**Files:**
- Modify: `susuyan/blueprints/ar.py`
- Test: `tests/test_ar_api.py`

**Interfaces:**
- Produces `POST /api/ar/stories/<slug>/pages/<int:n>/read` → 200 `{"allowed_page", "new_terms": [slug], "celebrate": <celebration() dict or null>}`; if `n > allowed_page` → 409 `{"error": "locked", "allowed_page", "checkpoint": <blocking page or null>}`; nonexistent page → 404.
- Produces `GET /api/ar/stories/<slug>/checkpoints/<int:n>` → `{"page": n, "questions": [{"id", "prompt": {"en","ms"}, "choices": [{"id", "text": {"en","ms"}}]}]}`, choices in the same shuffled order as the website (`random.Random(question.id).shuffle`); 404 if no checkpoint after page n; 409 `{"error": "not-reached"}` if a tracked pupil's furthest page < n.
- Produces `POST /api/ar/stories/<slug>/checkpoints/<int:n>` with JSON `{"answers": {"<question id>": <choice id or null>}}` → `{"score", "max_score", "stars", "best_stars", "results": [{"question_id", "correct", "chosen_choice_id", "correct_choice_id", "explanation": {"en","ms"}}], "allowed_page", "celebrate"}`. Uses `grade_attempt`, then for tracked pupils `mark_passed(n)` + commit, `best_attempt`, `check_badges`, `celebration`.

- [ ] **Step 1: Write the failing tests:** reading page 1 returns `new_terms == ["t1"]` and saves progress; reading page 2 before page 1 → 409; after reading 1–2, reading 3 → 409 with `checkpoint == 2`; checkpoint GET returns 2 questions with `prompt.ms == "S satu?"` and choices in `shuffle_for` order (compare with the website's order); all-correct POST → `score == 2`, `stars == 3`, results all `correct`, then reading page 3 → 200; wrong answers → `stars == 1`, page 3 still opens (answered, as on the website); pending-consent pupil: read returns 200 with `new_terms == []`, checkpoint POST is marked but no `QuizAttempt` row and no `ReadingProgress` row exist; checkpoint GET for page 1 → 404; checkpoint for a tracked pupil who hasn't reached page 2 → 409. In `tests/test_query_counts.py` add `test_ar_read_makes_few_queries`: with `busy_class`, the first pupil posts to `/api/ar/stories/demo/pages/3/read`, counted with the same `before_cursor_execute` listener as `count_queries` (POST instead of GET) → at most 18 queries.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement** the three endpoints in `ar.py`, reusing `checkpoint_pages` once per request, `parse`-free JSON reading (`int` coercion, anything else → None), and the same services as `stories.read` / `stories.checkpoint`.
- [ ] **Step 4: Run** → PASS; full suite → pass. **Commit** `feat(ar): page reading and checkpoint API`.

### Task 6: Book navigation state and page textures (pure JS)

**Files:**
- Create: `susuyan/static/ar/js/book-state.js`, `susuyan/static/ar/js/page-art.js`
- Test: `tests/js/book-state.test.mjs`, `tests/js/page-art.test.mjs`

**Interfaces:**
- Produces (`book-state.js`): `export class BookState { constructor(story /* API content JSON */); page: number; closed: boolean; canGoBack(): boolean; nextAction(): "open" | "next" | "checkpoint" | "end" | "locked"; goTo(n): void; applyAllowed(n): void; markCheckpointPassed(n): void }`. `nextAction()` returns `"checkpoint"` when the current page has an unpassed checkpoint and `story.tracked` is true **or** when untracked (untracked pupils still see every quiz, as on the website), `"locked"` when `page + 1 > allowed_page`, `"end"` on the last page.
- Produces (`page-art.js`): `export function wrapText(measure /* (s) => width */, text, maxWidth) -> string[]` (word wrap, never splits a word unless it alone is wider than `maxWidth`); `export async function drawTextPage(ctx, { title, text, termWords, kdNotice, pageNumber, width, height })` drawing on a 1024 × 1448 canvas with Nunito body text ≥ 44 px (readable at arm's length), cultural words underlined in gold, the KD notice line "KadazanDusun text coming soon. Showing English for now." when `kdNotice`; `export async function drawPicturePage(ctx, imageUrl, width, height)`.

- [ ] **Step 1: Write the failing tests:** `BookState` with the demo-story shape: closed book → `"open"`; page 2 with unpassed checkpoint → `"checkpoint"`; after `markCheckpointPassed(2)` and `applyAllowed(3)` → `"next"`; page 4 → `"end"`; `goTo` never goes below 1 or above `allowed_page`; re-finding the card (no call) leaves `page` unchanged. `wrapText` with a fake measure (`s => s.length * 10`): wraps at the limit, keeps long single words whole, returns `[]` for empty text.
- [ ] **Step 2: Run** `node --test tests/js/` → FAIL.
- [ ] **Step 3: Implement** both modules (`page-art.js` waits for `document.fonts.load('44px Nunito')` before drawing; pictures are drawn from the same-origin SVG URL via `Image` + `drawImage` on a white background).
- [ ] **Step 4: Run** → PASS. **Commit** `feat(ar): book navigation state and page drawing helpers`.

### Task 7: The book on the card (must-have reading)

**Files:**
- Create: `susuyan/static/ar/js/book-3d.js`, `susuyan/static/ar/js/api.js`
- Modify: `susuyan/static/ar/js/ar-app.js`, `susuyan/templates/ar/index.html`, `susuyan/static/ar/ar.css`

**Interfaces:**
- Consumes: `startTracking` (Task 3), API JSON (Tasks 4–5), `BookState`, `drawTextPage`, `drawPicturePage` (Task 6).
- Produces (`api.js`): `getStories()`, `getStory(slug)`, `readPage(slug, n)`, `getCheckpoint(slug, n)`, `submitCheckpoint(slug, n, answers)`, `setLang(lang)` (posts `/api/reader-lang`), `collectTerm(slug)` (posts `/api/terms/<slug>/collect`); all send `X-CSRFToken` from the meta tag and reject on non-2xx with the parsed JSON.
- Produces (`book-3d.js`): `export class Book3D { constructor(anchorGroup, scene); showClosed(coverUrl); showSpread(pictureCanvas, textCanvas); holdInPlace(); followCard(); dispose() }`. The book is a group: a cover plane, a left page and a right page, sized so the open spread is about 1.6 × the card width, slightly raised above it. `holdInPlace()` re-parents the book group from the anchor to the scene keeping its world matrix; `followCard()` re-parents it back to the anchor with its original local transform.

- [ ] **Step 1: Implement the flow in `ar-app.js`:** after the card is first found, show an **on-screen story picker** (two big cover buttons in the overlay; the must-have fallback for the 3D shelf) → `getStory` → `Book3D.showClosed`; overlay bar with big **Back**, **Next / Open**, and **Exit** (Exit returns to `/stories`). Next calls `BookState.nextAction()`: `"open"` → show page `start_page`; `"next"` → `readPage` then show it; `"checkpoint"` → hand over to Task 9's quiz box (until then, show "Quiz time!" text); `"end"` → "The End ✓" panel with "Back to stories". Always call `readPage` for the page being shown; on 409 jump to the returned `allowed_page`. On `onLost` → `holdInPlace()` + show the hint text from Global Constraints; on `onFound` → `followCard()` + hide the hint.
- [ ] **Step 2: Run** `node --test tests/js/` and the pytest suite → pass.
- [ ] **Step 3: Deploy and test on the iPhone** (`vercel deploy --prod`, switch still off): pick each story, open, read to the end with Back/Next, text readable at arm's length, move the card out of view (book stays, hint shows) and back (book follows, same page). Check on the teacher dashboard (test accounts) that pages read in AR show up.
- [ ] **Step 4: Commit** `feat(ar): read the storybook on the card`.

### Task 8: Language, narration and word cards in AR

**Files:**
- Create: `susuyan/static/ar/js/overlay.js`
- Modify: `susuyan/static/ar/js/ar-app.js`, `susuyan/templates/ar/index.html`, `susuyan/static/ar/ar.css`

**Interfaces:**
- Consumes: `api.setLang`, `api.collectTerm`, page `narration` sources (Task 4), `celebrate` objects (Task 5).
- Produces (`overlay.js`): `showModal(contentEl, { blurBook: true }) -> Promise<void>` (resolves when closed; adds class `ar-blur` to the camera/canvas container: `filter: blur(6px)`), `showWordCard(term, lang)`, `showCelebration(celebrate)` (same content as `static/js/celebrate.js`, inside `showModal`).

- [ ] **Step 1: Implement:** EN / BM / KD buttons in the overlay bar (`setLang`, then redraw the text page in the new language; KD falls back to English with the notice when `kd_missing`); **Play narration** using the page's source for the current language (recording via `Audio`, else `speechSynthesis` with the same voice-picking rules as `static/js/narration.js`; disabled with "KadazanDusun recording not available yet." for `type: "none"`), stopped when the page changes; a "Words on this page" row of chips from `page.terms`; tapping a chip opens `showWordCard` (word, "Say it: …", meaning in EN/BM, picture, link "Open in the Encyclopedia") and calls `collectTerm`, showing "⭐ New word added to your collection!" when `new` is true; `new_terms` / `celebrate` from `readPage` open `showCelebration`.
- [ ] **Step 2: Run** JS and pytest suites → pass.
- [ ] **Step 3: Deploy and check on the iPhone:** switch languages, play narration in EN and BM (recording if one exists, else voice), open a word card, see the celebration when a new word or badge is earned.
- [ ] **Step 4: Commit** `feat(ar): language switch, narration and word cards in AR`.

### Task 9: Checkpoint quiz pop-up

**Files:**
- Create: `susuyan/static/ar/js/quiz-box.js`
- Modify: `susuyan/static/ar/js/ar-app.js`, `susuyan/static/ar/ar.css`

**Interfaces:**
- Consumes: `api.getCheckpoint`, `api.submitCheckpoint` (Task 5), `showModal`, `showCelebration` (Task 8), `BookState.markCheckpointPassed`, `applyAllowed`.
- Produces (`quiz-box.js`): `export async function runCheckpoint(slug, page, lang) -> Promise<result JSON>`.

- [ ] **Step 1: Implement:** `nextAction() === "checkpoint"` opens the quiz box with the book blurred behind it: title "Quiz time!", each question with big tappable answer cards in the pupil's language (MS if `lang === "ms"`, else EN), a "Check my answers" button (enabled when every question has an answer). After submitting, the same box shows ✅/❌ per question with "The answer is: …" and the explanation (same wording as `templates/quizzes/_question.html` `result_list`), the stars, and a "Continue reading" button. Closing it calls `markCheckpointPassed`, `applyAllowed(result.allowed_page)`, shows `celebrate` if present, then turns to the next page.
- [ ] **Step 2: Run** suites → pass.
- [ ] **Step 3: Deploy and check on the iPhone:** both stories' checkpoints, right and wrong answers, stars shown, the dashboard and "My Journey" show the stars. Pending-consent test pupil: quiz marked, nothing saved.
- [ ] **Step 4: Commit** `feat(ar): checkpoint quiz pop-up over the blurred book`.

**Must-haves are complete here.** Turn the switch on only after Task 13's checks.

### Task 10 (polish): 3D bookshelf on the card

**Files:** Modify `susuyan/static/ar/js/book-3d.js` (add `export class Shelf3D { constructor(anchorGroup, stories); onPick(callback); dispose() }`), `ar-app.js`.

- [ ] **Step 1:** Two standing cover planes on a small wooden shelf on the card; tapping a cover (three.js `Raycaster` from the tap position) picks the story; keep the on-screen picker as a fallback button "Pick from a list".
- [ ] **Step 2:** Deploy, check on the iPhone that tapping each cover opens the right story. **Commit** `feat(ar): 3D bookshelf`.

### Task 11 (polish): Opening and page-flip animations

**Files:** Modify `susuyan/static/ar/js/book-3d.js` (add `openAnimated(): Promise<void>`, `flipTo(pictureCanvas, textCanvas, direction /* 1 | -1 */): Promise<void>`).

- [ ] **Step 1:** Cover swings open around the spine (~600 ms); page turn rotates a page plane 180° around the spine (~500 ms, ease-in-out) showing the new spread underneath. Buttons are disabled during an animation; reduced-motion users (`prefers-reduced-motion`) get an instant change.
- [ ] **Step 2:** Deploy, check smoothness on the iPhone. **Commit** `feat(ar): book opening and page-flip animations`.

### Task 12 (polish): Swipe to turn pages

**Files:** Modify `susuyan/static/ar/js/ar-app.js`.

- [ ] **Step 1:** Same swipe rule as `static/js/reader.js` (more than 60 px sideways and 1.5× more sideways than vertical; left = next). Ignored while a modal is open. (Words are already highlighted in the page texture from Task 6.)
- [ ] **Step 2:** Check on the iPhone. **Commit** `feat(ar): swipe to turn pages`.

### Task 13: Smoke check, docs and switching AR on

**Files:**
- Modify: `tools/smoke_check.py` (Module 7 checks), `README.md` (AR section: printing the card, the `SUSUYAN_AR_ENABLED` switch, testing on a phone), `docs/superpowers/specs/2026-11-20-ar-storybook-design.md` (no change unless behaviour differs)

- [ ] **Step 1:** Add smoke checks on the real database with a throwaway pupil: `GET /ar` 200, story list, story content, reading pages 1–2, checkpoint GET + POST, then page 3 opens; clean up the pupil as the existing checks do.
- [ ] **Step 2: Run** `.venv/Scripts/python tools/smoke_check.py` → all checks pass; `node --test tests/js/` and pytest → pass.
- [ ] **Step 3: Final phone checklist on the iPhone** (and an Android phone if available): every item in the spec's "Manual on real phones" list, in classroom-like lighting, with the card printed on paper.
- [ ] **Step 4:** With the student's OK, set `SUSUYAN_AR_ENABLED=1` on Vercel (`vercel env add SUSUYAN_AR_ENABLED production`, value `1`) and deploy; check the AR buttons appear.
- [ ] **Step 5: Commit** `docs(ar): smoke checks, README and switch-on`.
