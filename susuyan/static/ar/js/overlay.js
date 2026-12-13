// Module 7: pop-up boxes on top of the AR camera view (quizzes, celebrations).
// While a box is open, the camera and the book behind it are blurred so the box is easy to read.

const stage = () => document.getElementById("ar-stage");

// Show `content` (an element) in a pop-up box. Resolves when the box closes.
// Any button inside the box with a data-close attribute closes it.
export function showModal(content, { blurBook = true } = {}) {
  return new Promise((resolve) => {
    const backdrop = document.createElement("div");
    backdrop.className = "ar-modal-backdrop";
    const box = document.createElement("div");
    box.className = "ar-modal";
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-modal", "true");
    box.appendChild(content);
    backdrop.appendChild(box);
    document.body.appendChild(backdrop);
    if (blurBook) stage().classList.add("ar-blur");

    box.addEventListener("click", (event) => {
      if (!event.target.closest("[data-close]")) return;
      backdrop.remove();
      stage().classList.remove("ar-blur");
      resolve();
    });
    const first = box.querySelector("button, [tabindex]");
    if (first) first.focus();
  });
}

// Small helper: make an element with a class and (safe) text.
export function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

// Stars like ★★☆ for 2 out of 3.
export function starsText(n, total = 3) {
  return "★".repeat(n) + "☆".repeat(Math.max(0, total - n));
}

// The "Well done!" box for newly collected words and badges (like static/js/celebrate.js on the website).
export function showCelebration(celebrate) {
  if (!celebrate) return Promise.resolve();
  const content = el("div", "ar-celebrate");
  content.appendChild(el("h2", "", celebrate.badges.length ? "You earned a badge!" : "Well done!"));
  for (const badge of celebrate.badges) {
    const row = el("div", "ar-celebrate-badge");
    const img = el("img");
    img.src = `/static/img/badges/${badge.icon}`;
    img.alt = "";
    const text = el("div");
    text.appendChild(el("strong", "", badge.name));
    text.appendChild(el("p", "small muted", badge.description));
    row.append(img, text);
    content.appendChild(row);
  }
  if (celebrate.terms.length) {
    content.appendChild(el("p", "", `New word${celebrate.terms.length > 1 ? "s" : ""} collected: ${celebrate.terms.join(", ")}`));
  }
  const ok = el("button", "btn", "Yay!");
  ok.type = "button";
  ok.dataset.close = "";
  content.appendChild(ok);
  return showModal(content);
}
