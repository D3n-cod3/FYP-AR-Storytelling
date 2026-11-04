// Storybook reader: language switch, term pop-ups, keyboard arrows and swipe to turn pages.
(function () {
  const reader = document.querySelector(".reader");
  if (!reader) return;

  // Flask-WTF refuses POST requests without this token (protection against other sites posting for you).
  const csrf = document.querySelector('meta[name="csrf-token"]').content;
  const terms = JSON.parse(document.getElementById("term-data").textContent || "{}");

  // Send a small JSON request to the server without reloading the page.
  function post(url, body) {
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
      body: body ? JSON.stringify(body) : null,
    });
  }

  // Turn the page. The URLs come from data-next-url / data-prev-url on the reader element.
  function go(which) {
    const url = which === "next" ? reader.dataset.nextUrl : reader.dataset.prevUrl;
    if (url) window.location.href = url;
  }

  // ----- language switch (EN / BM / KD), remembered on the server per pupil
  reader.querySelectorAll(".lang-switch button").forEach((btn) => {
    btn.addEventListener("click", () => {
      post("/api/reader-lang", { lang: btn.dataset.lang }).then(() => window.location.reload());
    });
  });

  // ----- cultural term pop-up
  const modal = document.getElementById("term-modal");
  let lastFocus = null;

  // Show the pop-up card for a tapped word, and add the word to the pupil's collection.
  function openTerm(slug) {
    const t = terms[slug];
    if (!t) return;
    lastFocus = document.activeElement;  // so focus can go back to the word when the card closes
    document.getElementById("term-word").textContent = t.word;
    document.getElementById("term-pron").textContent = "Say it: " + t.pronunciation;
    document.getElementById("term-meaning").textContent = t.meaning;
    const img = document.getElementById("term-image");
    img.hidden = !t.image;
    if (t.image) img.src = t.image;
    document.getElementById("term-link").href = t.url;
    const status = document.getElementById("term-status");
    status.textContent = "";
    post("/api/terms/" + slug + "/collect").then((r) => r.json()).then((data) => {
      if (data.new) status.textContent = "⭐ New word added to your collection!";
    }).catch(() => {});
    modal.hidden = false;
    modal.querySelector(".close").focus();
  }

  function closeTerm() {
    modal.hidden = true;
    if (lastFocus) lastFocus.focus();
  }

  reader.querySelectorAll(".term").forEach((btn) => {
    btn.addEventListener("click", () => openTerm(btn.dataset.slug));
  });
  modal.querySelector(".close").addEventListener("click", closeTerm);
  modal.addEventListener("click", (e) => { if (e.target === modal) closeTerm(); });

  // ----- keyboard: arrows turn pages, Escape closes the pop-up
  document.addEventListener("keydown", (e) => {
    if (!modal.hidden) {
      if (e.key === "Escape") closeTerm();
      return;
    }
    if (e.target.closest("input, textarea, select")) return;  // don't turn pages while typing
    if (e.key === "ArrowRight") go("next");
    if (e.key === "ArrowLeft") go("prev");
  });

  // ----- swipe left / right on phones and tablets
  let startX = null, startY = null;
  const page = reader.querySelector(".reader-page");
  page.addEventListener("touchstart", (e) => {
    startX = e.touches[0].clientX;
    startY = e.touches[0].clientY;
  }, { passive: true });
  page.addEventListener("touchend", (e) => {
    if (startX === null) return;
    const dx = e.changedTouches[0].clientX - startX;
    const dy = e.changedTouches[0].clientY - startY;
    // Count it as a swipe only if the finger moved far enough, and more sideways than up/down
    // (so scrolling the page doesn't turn it). Swiping left goes to the next page, like a book.
    if (Math.abs(dx) > 60 && Math.abs(dx) > Math.abs(dy) * 1.5) go(dx < 0 ? "next" : "prev");
    startX = null;
  });
})();
