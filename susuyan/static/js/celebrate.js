// Celebration pop-up: shown when a page reports new badges or newly collected words.
// The page puts the data in a <script type="application/json" id="celebrate-data"> tag;
// see services/badges.py celebration() for what it contains.
// The whole file is wrapped in (function () { ... })() so its variables don't leak into other scripts.
(function () {
  const dataEl = document.getElementById("celebrate-data");
  if (!dataEl) return;
  const data = JSON.parse(dataEl.textContent || "null");
  if (!data || (!data.badges.length && !data.terms.length)) return;  // nothing new: no pop-up

  // Build the pop-up: a dark backdrop with a box containing confetti, the badges and the new words.
  const backdrop = document.createElement("div");
  backdrop.className = "modal-backdrop celebrate";
  const badges = data.badges.map((b) =>
    `<div class="celebrate-badge"><img src="/static/img/badges/${b.icon}" alt=""><div><strong>${escapeHtml(b.name)}</strong>` +
    `<br><span class="small muted">${escapeHtml(b.description)}</span></div></div>`).join("");
  const words = data.terms.length
    ? `<p>New word${data.terms.length > 1 ? "s" : ""} collected: <strong>${data.terms.map(escapeHtml).join(", ")}</strong></p>`
    : "";
  backdrop.innerHTML =
    `<div class="modal center" role="dialog" aria-modal="true" aria-labelledby="celebrate-title">` +
    `<div class="confetti" aria-hidden="true">${"<i></i>".repeat(24)}</div>` +
    `<h2 id="celebrate-title">${data.badges.length ? "You earned a badge!" : "Well done!"}</h2>` +
    `${badges}${words}<button type="button" class="btn">Yay!</button></div>`;
  document.body.appendChild(backdrop);

  // Close with the button, a click outside the box, or the Escape key.
  const close = () => backdrop.remove();
  backdrop.querySelector("button").addEventListener("click", close);
  backdrop.addEventListener("click", (e) => { if (e.target === backdrop) close(); });
  document.addEventListener("keydown", function onKey(e) {
    if (e.key === "Escape") { close(); document.removeEventListener("keydown", onKey); }
  });
  backdrop.querySelector("button").focus();  // so keyboard users can close it with Enter

  // Turn characters like < and & into safe text, so names can't inject HTML into the page.
  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }
})();
