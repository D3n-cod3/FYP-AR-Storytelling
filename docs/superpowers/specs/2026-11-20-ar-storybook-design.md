# Module 7: AR Storybook — Design

**Date:** 2026-11-20 (semester week 8)
**Status:** Draft for approval
**Demo deadline:** week 13 (about five weeks from now). Aim to have it working on a real phone well before then, so there is time to practise.

---

## 1. Intent

Susuyan already lets pupils read the two KadazanDusun folktales page by page on the website (Modules 2–5, 8). Module 7 adds an **augmented-reality version of the same storybook**: the pupil points a phone at a special printed card, a little bookshelf appears on the card, they pick a story, and a 3D book opens on the card that they can read, page by page, exactly as on the website — including the checkpoint quizzes, cultural words, narration, stars and badges.

It is the last module of the Final Year Project and will be shown to the examiners in week 13. The website parts were already presented and approved.

## 2. How it works for the user (decided with the student)

1. **AR button.** Pupils and teachers see an **AR** button on the website. AR works on **phones** (and, our call, tablets). On a laptop or desktop the button opens a page explaining that AR needs a phone — no camera is started.
2. **Camera and prompt.** Tapping AR asks for camera permission and shows the camera view with a friendly prompt: **"Point your camera at your Susuyan AR card 📖"** (wording is ours, easy to change). Nothing else happens until the card is found.
3. **The special paper (the "Susuyan AR card").** One printed picture that only Susuyan recognises. **One card works for every story.** Teachers download and print it from the website.
4. **Choose a story in AR.** When the card is found, a small **bookshelf** appears on top of it showing both story covers. The pupil taps a cover; that book appears, closed, on the card.
5. **Read.** The pupil opens the book and turns pages forward and back. Same pictures and text as the website. Same as the website also means: EN / BM / KD language switch, cultural words that can be tapped (opens the word card and collects the word), narration (recording or text-to-speech), and progress saved under the **same rules** (one page at a time, checkpoints must be answered before the page after them, nothing saved for pupils without confirmed parental consent).
6. **Checkpoint quizzes.** When the pupil tries to turn past a page that has a checkpoint, a **quiz box pops up over the screen, with the book blurred behind it**. Same questions as the website, in the pupil's language (EN or BM; KD readers get English, as on the website). After answering, the box shows which answers were right or wrong, with the short explanations, and the stars earned. The pupil closes the box and the book comes back into focus on the next page.
7. **One set of progress.** Scores, stars, words and badges from AR go into the same records as the website. The teacher dashboard, "My Journey", badges and reports count AR and website reading together; there are no separate AR records. Leaving AR halfway and opening the website continues from the same place, and vice versa. Our call: "the same place" means the **furthest page reached**, the rule the website already uses, so no database change is needed.
8. **Teacher-assigned quizzes stay on the website.** Only the checkpoints that are part of a storybook appear in AR.
9. **Word cards and badge celebrations** use the same kind of pop-up box over the blurred book.
10. **When the card leaves the camera's view** while reading, the book **stays on screen where it last was**, with a small hint ("Point back at your card to move the book"). It does not vanish.
11. **Testing on phones.** Phones only allow the camera on https sites, so work-in-progress versions may be deployed to the live site (susuyan.vercel.app) for testing. The student agreed. Our call: until AR is ready, its buttons and menu entry stay **hidden behind a setting** (`SUSUYAN_AR_ENABLED`), while the `/ar` address itself works for testing. Phone tests use throwaway test accounts that are deleted afterwards (like `tools/smoke_check.py`), so test reading never shows up on a real teacher's dashboard.

## 3. Goals, non-goals, anti-goals

**Goals**
- A pupil can do everything the website reader offers, inside AR, on an ordinary iPhone or Android phone browser with no app to install.
- It looks and feels like a real picture book sitting on the card, in the same KadazanDusun picture-book style as the website.
- It is reliable enough for a live demo in front of examiners.
- The student can explain how it works in the viva (keep it simple; reuse the existing server rules).

**Non-goals**
- 3D animated scenes or models popping out of pages (the earlier `ar_scene` idea). Not in this module.
- A native app, offline mode, laptop-webcam AR, or several different cards.
- Teacher-assigned quizzes in AR.
- New content: the two stories, words and checkpoints are reused as they are.

**Anti-goals** (would count as failure even if it technically works)
- Text too small or blurry to read on a phone at arm's length.
- The book jittering or jumping so much it's hard to read.
- AR keeping its own separate progress, or letting pupils skip checkpoints or record data without consent.
- Breaking or slowing down the existing website.
- Camera images leaving the phone. All image recognition must happen in the browser; no camera frames are uploaded or stored (children's privacy).

## 4. Constraints

- Existing stack: Flask 3 app (`susuyan/`), Jinja templates, vanilla JavaScript, Supabase PostgreSQL, deployed on Vercel (Singapore). No build step for JavaScript today.
- Free libraries and free hosting only.
- Must work on Safari (iPhone) and Chrome (Android). Camera requires https (Vercel provides it).
- Database round trips to Supabase are slow-ish; new endpoints must not make one query per page/word (see `tests/test_query_counts.py`).
- Story pictures are SVG files in `content/images/<story>/` (`cover.svg`, `p1.svg`…); story text and checkpoints come from the database (loaded from `content/stories/*.json`).
- Pupils are children: big touch targets, simple words, no reading of tiny 3D text needed to operate the controls.

## 5. Technical approach (our calls, open to the builder's judgment where noted)

- **Image tracking in the browser:** MindAR (image-tracking build for three.js) with three.js, loaded from a CDN with exact pinned versions. MindAR recognises one target image compiled into a `.mind` file. Works on iOS Safari and Android Chrome; all processing stays on the device.
- **The Susuyan AR card:** we design a printable A4/A5 card in the Susuyan style (pattern-rich artwork, e.g. linangkit border, characters, title) so it has plenty of visual detail for reliable tracking. It is compiled once to `static/ar/card.mind`. A printable page/PDF is available to teachers (and pupils) from the website, with short printing tips (print in colour, flat, not glossy).
- **Rendering the book:** pages are flat planes in three.js anchored to the card. Each opened spread shows the **picture on the left page and the text on the right page**, like a real book. Page textures are drawn on a `<canvas>` (SVG picture drawn into the canvas; text laid out with the site's fonts at high resolution so it stays sharp). Turning a page plays a short page-flip animation. Opening the book from the closed cover is also animated.
- **Controls live in an on-screen bar (HTML over the camera view),** not in 3D: Back / Next, language switch, Play narration, a "Words on this page" row of word chips, and Exit. Our call: tapping a word chip is the reliable way to open a word card on a phone; words are also highlighted in the page texture so pupils can see them in the text. Swiping left/right on the screen also turns pages. Tapping a cover on the bookshelf is done by tapping it in 3D.
- **Holding the book when tracking is lost:** keep the book at its last known position when the card is lost and show the hint; when the card is found again, the book follows it. Use MindAR's smoothing settings so the book doesn't jitter.
- **Server side reuses the existing rules.** New JSON endpoints in a new `ar` blueprint, built on the existing services:
  - story list for the bookshelf (titles, covers, the pupil's progress);
  - one story's content for AR (pages with text in EN/MS/KD, picture URLs, words per page, which pages have checkpoints, the page the pupil may go to, where they left off);
  - "page read" (calls `record_page_read` + `check_badges`, returns newly collected words and any celebration);
  - checkpoint questions and answer submission (calls `grade_attempt`, `mark_passed`, `check_badges`; returns the marked result and stars);
  - language choice reuses the existing `/api/reader-lang`; word collecting reuses `/api/terms/<slug>/collect`; narration reuses `narration_source` (recording or text-to-speech).
  All endpoints are login-only, use CSRF like the existing API calls, and enforce the same page-locking rules on the server (the client cannot skip ahead by calling the API).
- **Pages and entry points:** an `/ar` page (camera experience), a "needs a phone" page/message for laptops, and the printable card page. Add **AR** buttons on the storybook library and the reader, and an entry in the navigation. Replace the old "View in AR · coming soon" badges.
- **Device check:** treat it as a phone/tablet when the browser has a touch screen and camera access (`navigator.mediaDevices.getUserMedia`) and a mobile user agent; otherwise show the laptop message. Our call: the laptop message also shows the site address (a QR code is a nice-to-have, builder's choice).
- **Camera permission denied / camera unavailable:** show a friendly explanation and how to allow the camera, plus a link back to the normal reader.

## 6. Devices and build order (decided with the student)

- **The student's phone is an iPhone 16 Plus**, used for testing and the week 13 demo. Safari is the target. Chrome on iPhone is acceptable too, but note it uses the same WebKit engine as Safari on iOS, so it is not a workaround for Safari problems. Because iOS is the biggest risk, the **first milestone is a bare card-scanning test on this iPhone** (camera opens, card recognised, a simple object stays on the card) before any book rendering is built. Android Chrome is a secondary check.
- **Build order: must-haves first, polish last.** Must-haves: scanning the card, a readable book with pages turned by Back/Next buttons, server-checked progress, word cards, language switch, narration, and the checkpoint quiz pop-up. Polish, built only after the must-haves work and simplified or dropped if time runs short: the 3D bookshelf (fallback: an on-screen story picker shown after the card is found), the book-opening and page-flip animations, swiping, and highlighting words inside the page picture. Further extras are added later, after the demo.

## 7. Quality bar and testing

- **Automated (pytest):** the new AR endpoints — login required; returns correct content; enforces page locking and checkpoints; records progress only for consented pupils; grading matches the website; small fixed number of queries per request (add to `tests/test_query_counts.py`). All existing tests keep passing.
- **Manual on real phones:** at least one iPhone (Safari) and one Android phone (Chrome), on the deployed site: scan the printed card, pick each story, read to the end, pass each checkpoint, switch languages, play narration, open word cards, lose and re-find the card, deny camera permission. Check the teacher dashboard shows the AR reading.
- **Demo readiness:** works in normal classroom lighting; text readable at arm's length; recovers if the card is moved.
- `tools/smoke_check.py` should also cover the AR endpoints on the real database.

## 8. Left to the builder

- Exact library versions (pinned), how the card artwork is made and compiled to `.mind`, the 3D proportions of the book and shelf, the page-flip animation, and canvas text layout details.
- Exact endpoint URLs and JSON shapes.
- How the "needs a phone" detection is tuned, and whether to show a QR code.
- Visual styling of the overlay bar and quiz box, consistent with `static/css/app.css`.

## 9. Follow-ups after this module (not part of this work)

- Update the Module 7 diagrams in `docs/new-design/` (Activity 04, Sequence 04, use case) to the AR storybook described here, and the report/slides.
- The unused `ar_scene` field on pages can stay for possible future 3D scenes.
