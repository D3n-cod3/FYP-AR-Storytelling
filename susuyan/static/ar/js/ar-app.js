// Module 7: the AR storybook page.
// Checks the device, starts the camera, watches for the Susuyan AR card, then lets the pupil pick a
// story and read it as a 3D book on the card. All image recognition happens here in the browser
// (MindAR); camera pictures are never uploaded. Every page turn is checked and saved by the server.
import { MindARThree } from "mindar-image-three";
import * as api from "./api.js";
import { Book3D } from "./book-3d.js";
import { BookState } from "./book-state.js";
import { currentArSupport } from "./device.js";
import { friendlyMessage } from "./errors.js";
import { stopNarration, playNarration } from "./narrate.js";
import { showCelebration, showWordCard } from "./overlay.js";
import { PAGE_HEIGHT, PAGE_WIDTH, drawCoverPage, drawPicturePage, drawTextPage } from "./page-art.js";
import { runCheckpoint as runQuizBox } from "./quiz-box.js";
import { listenForSwipes } from "./swipe.js";

const $ = (id) => document.getElementById(id);
const show = (id, visible) => { $(id).hidden = !visible; };

// Start the camera and track the card. onFound / onLost are called when the card appears or disappears.
export async function startTracking({ container, onFound, onLost }) {
  const mindar = new MindARThree({
    container,
    imageTargetSrc: "/static/ar/card.mind",
    // Smoothing: lower values = steadier book, a little slower to follow quick movements.
    filterMinCF: 0.0001,
    filterBeta: 0.001,
    uiScanning: "no",  // we show our own friendly messages instead of MindAR's
    uiLoading: "no",
    uiError: "no",
  });
  const { renderer, scene, camera } = mindar;
  const anchor = mindar.addAnchor(0);  // target 0 = the only picture in card.mind
  anchor.onTargetFound = onFound;
  anchor.onTargetLost = onLost;
  await mindar.start();  // asks for camera permission; rejects if it's refused
  // iPhones have a 3x screen; drawing the 3D view at 2x still looks sharp and leaves enough time
  // in each frame for the animations to run smoothly at the screen's full frame rate.
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setAnimationLoop(() => renderer.render(scene, camera));
  return {
    anchorGroup: anchor.group, scene, camera, renderer,
    stop() { renderer.setAnimationLoop(null); mindar.stop(); },
  };
}

// ------------------------------------------------------------------ what the page is doing right now
const app = {
  tracking: null,   // from startTracking()
  cardSeen: false,  // has the card been found at least once?
  story: null,      // JSON from /api/ar/stories/<slug>
  state: null,      // BookState
  book: null,       // Book3D
  lang: "en",
  busy: false,      // true while a page is loading, so double taps don't skip pages
  playing: false,   // is the narration playing?
  cardVisible: false,  // is the card in the camera's view right now?
  retry: null,      // what to try again after something went wrong
};

function newCanvas() {
  const canvas = document.createElement("canvas");
  canvas.width = PAGE_WIDTH;
  canvas.height = PAGE_HEIGHT;
  return canvas;
}

function pageData(n) {
  return app.story.pages.find((p) => p.number === n);
}

// The text shown on a page in the current language. KadazanDusun pages without a translation use English.
function pageText(page) {
  return page.text[app.lang] || page.text.en;
}

// Draw the open page's two sides. `how` animates the change ("open", "forward", "back" or null).
async function drawSpread(how = null) {
  const page = pageData(app.state.page);
  const picture = newCanvas();
  const text = newCanvas();
  await drawPicturePage(picture.getContext("2d"), page.image);
  await drawTextPage(text.getContext("2d"), {
    title: app.story.title[app.lang === "kd" ? "en" : app.lang] || app.story.title.en,
    text: pageText(page),
    termWords: page.terms.map((slug) => app.story.terms[slug].word),
    kdNotice: app.lang === "kd" && page.kd_missing,
    pageNumber: page.number,
  });
  await app.book.showSpread(picture, text, how);
}

function updateControls() {
  const { state, story } = app;
  $("ar-back").disabled = !state.canGoBack();
  const labels = { open: "Open the book", next: "Next →", checkpoint: "Quiz time! →", end: "The End ✓", locked: "Next →" };
  const action = state.nextAction();
  $("ar-next").textContent = labels[action];
  $("ar-next").disabled = action === "locked";
  $("ar-page-label").textContent = state.closed ? storyTitle() : `Page ${state.page} of ${story.page_count}`;
  for (const button of document.querySelectorAll(".ar-lang button")) {
    const on = button.dataset.lang === app.lang;
    button.classList.toggle("active", on);
    button.setAttribute("aria-pressed", on ? "true" : "false");
  }
  $("ar-play").disabled = state.closed;
  renderWords();
}

function storyTitle() {
  return app.story.title[app.lang === "kd" ? "en" : app.lang] || app.story.title.en;
}

// ------------------------------------------------------------------ words, language and narration
// A button for each cultural word on the open page. Tapping one shows its word card and collects it.
function renderWords() {
  const row = $("ar-words");
  row.replaceChildren();
  if (app.state.closed) return;
  for (const slug of pageData(app.state.page).terms) {
    const term = app.story.terms[slug];
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "ar-word-chip";
    chip.textContent = `📖 ${term.word}`;
    chip.addEventListener("click", () => showWordCard(term, app.lang, api.collectTerm(slug)));
    row.appendChild(chip);
  }
}

function setStatus(message) {
  $("ar-status").textContent = message;
  $("ar-status").hidden = !message;
}

function setPlaying(on) {
  app.playing = on;
  $("ar-play").textContent = on ? "⏸ Pause" : "🔊 Listen";
  $("ar-play").setAttribute("aria-pressed", on ? "true" : "false");
}

function stopReading() {
  stopNarration();
  setPlaying(false);
  setStatus("");
}

// Play or pause the narration for the open page, in the chosen language.
function toggleNarration() {
  if (app.playing) { stopReading(); return; }
  const problem = playNarration(pageData(app.state.page).narration[app.lang], () => setPlaying(false));
  setStatus(problem);
  setPlaying(!problem);
}

// Switch the story language (remembered for the pupil, as on the website) and redraw the book.
async function setLanguage(lang) {
  if (lang === app.lang) return;
  stopReading();
  await api.setLang(lang);
  app.lang = lang;
  if (app.state.closed) await drawCover();
  else await drawSpread();
}

async function drawCover() {
  const cover = newCanvas();
  await drawCoverPage(cover.getContext("2d"), app.story.cover, storyTitle());
  app.book.showClosed(cover);
}

// Ask the server to record page n, then show it. If the server says it's locked, go where it allows.
async function turnTo(n) {
  stopReading();
  const before = app.state.closed ? null : app.state.page;
  const how = (page) => (before === null ? "open" : page > before ? "forward" : page < before ? "back" : null);
  try {
    const result = await api.readPage(app.story.slug, n);
    app.state.applyAllowed(result.allowed_page);
    app.state.goTo(n);
    await drawSpread(how(n));
    await showCelebration(result.celebrate);  // new words or badges from this page
  } catch (err) {
    if (err.status !== 409) throw err;
    app.state.applyAllowed(err.data.allowed_page);
    app.state.goTo(err.data.allowed_page);
    await drawSpread(how(app.state.page));
  }
}

// Run one button press at a time, so a quick double tap can't skip a page.
async function guarded(work) {
  if (app.busy) return;
  app.busy = true;
  try {
    await work();
    show("ar-error", false);
  } catch (err) {
    // Tell the pupil in plain words, and offer to try the same thing again.
    console.error(err);
    app.retry = work;
    $("ar-error-text").textContent = friendlyMessage(err);
    show("ar-error", true);
  } finally {
    app.busy = false;
    if (app.state) updateControls();
  }
}

async function onNext() {
  const action = app.state.nextAction();
  if (action === "open") await turnTo(app.state.page);
  else if (action === "next") await turnTo(app.state.page + 1);
  else if (action === "checkpoint") await runCheckpoint();
  else if (action === "end") showEnd();
}

// The checkpoint after this page: the quiz box pops up over the blurred book, every time the reader
// gets here until the story is finished. Once it's answered (right or wrong, as on the website) the next page opens.
async function runCheckpoint() {
  const page = app.state.page;
  show("ar-bar", false);
  try {
    const result = await runQuizBox(app.story.slug, page, app.lang);
    if (!result) return;  // closed without being marked: stay on this page
    if (!result.skipped) {  // a teacher who skipped has no marks to show
      app.state.applyAllowed(result.allowed_page);
      await showCelebration(result.celebrate);
    }
  } finally {
    show("ar-bar", true);
  }
  const after = app.state.nextAfterQuiz();
  if (after === "next") await turnTo(page + 1);
  else if (after === "end") showEnd();
}

function showEnd() {
  show("ar-bar", false);
  show("ar-end", true);
}

// ------------------------------------------------------------------ choosing a story
// Choosing a story: the story covers as big buttons in a panel fixed in the middle of the screen.
// The panel stays still (it doesn't follow the card), so it's easy to tap.
async function showPicker() {
  stopReading();
  if (app.book) { app.book.dispose(); app.book = null; }
  app.story = app.state = null;
  show("ar-bar", false);
  show("ar-end", false);
  const list = $("ar-picker-list");
  if (!list.children.length) {
    const { stories } = await api.getStories();
    for (const s of stories) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "ar-cover-button";
      button.innerHTML = `<img src="${s.cover}" alt=""><span></span>`;
      button.querySelector("span").textContent = s.title.en;
      button.addEventListener("click", () => guarded(() => openStory(s.slug)));
      list.appendChild(button);
    }
  }
  show("ar-picker", true);
}

async function openStory(slug) {
  app.story = await api.getStory(slug);
  app.lang = app.story.lang;
  app.state = new BookState(app.story);
  app.book = new Book3D(app.tracking.anchorGroup, app.tracking.scene);
  await drawCover();
  show("ar-picker", false);
  show("ar-bar", true);
  updateLostHint();  // the story may have been chosen while the phone pointed away from the card
}

// ------------------------------------------------------------------ the card appearing and disappearing
// While a story is open and the card is out of view, say where the book is.
function updateLostHint() {
  show("ar-lost", !!app.book && !app.cardVisible);
}

function onCardFound() {
  app.cardVisible = true;
  show("ar-prompt", false);
  if (app.book) app.book.followCard();
  updateLostHint();
  if (!app.cardSeen) {
    app.cardSeen = true;
    guarded(showPicker);
  }
}

function onCardLost() {
  app.cardVisible = false;
  if (app.book) app.book.holdInPlace();  // the book stays where it was; it doesn't vanish
  else if (!app.story) show("ar-prompt", !app.cardSeen);
  updateLostHint();
}

async function main() {
  const support = currentArSupport();
  if (support !== "ok") {
    show("ar-overlay", false);
    show(support === "not-phone" ? "ar-not-phone" : "ar-no-camera", true);
    return;
  }

  show("ar-prompt", false);
  show("ar-loading", true);
  try {
    app.tracking = await startTracking({ container: $("ar-stage"), onFound: onCardFound, onLost: onCardLost });
  } catch (err) {
    show("ar-loading", false);
    show("ar-overlay", false);
    show("ar-no-camera", true);
    return;
  }
  show("ar-loading", false);
  show("ar-prompt", true);

  $("ar-next").addEventListener("click", () => guarded(onNext));
  $("ar-back").addEventListener("click", () => guarded(() => turnTo(app.state.page - 1)));
  $("ar-stories").addEventListener("click", () => guarded(showPicker));
  $("ar-end-stories").addEventListener("click", () => guarded(showPicker));
  $("ar-error-retry").addEventListener("click", () => { if (app.retry) guarded(app.retry); });
  $("ar-play").addEventListener("click", toggleNarration);
  for (const button of document.querySelectorAll(".ar-lang button")) {
    button.addEventListener("click", () => guarded(() => setLanguage(button.dataset.lang)));
  }
  window.addEventListener("pagehide", stopNarration);

  // Swipe on the camera view to turn pages (only while a book is open and no pop-up is showing).
  listenForSwipes($("ar-stage"), (direction) => {
    if (!app.state || app.state.closed || document.querySelector(".ar-modal-backdrop")) return;
    if (direction === "next") guarded(onNext);
    else if (app.state.canGoBack()) guarded(() => turnTo(app.state.page - 1));
  });
}

main();
