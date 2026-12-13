// Module 7: swiping to turn the AR book's pages (same rule as static/js/reader.js on the website).

// dx, dy: how far the finger moved, in pixels. Returns "next", "back" or null (not a swipe).
// It counts only if the finger moved far enough sideways, and clearly more sideways than up/down,
// so scrolling or a wobbly tap doesn't turn the page. Swiping left goes forward, like a real book.
export function swipeDirection(dx, dy) {
  if (Math.abs(dx) <= 60 || Math.abs(dx) <= Math.abs(dy) * 1.5) return null;
  return dx < 0 ? "next" : "back";
}

// Call onSwipe("next" | "back") when the user swipes on `element`.
export function listenForSwipes(element, onSwipe) {
  let start = null;
  element.addEventListener("touchstart", (e) => {
    start = { x: e.touches[0].clientX, y: e.touches[0].clientY };
  }, { passive: true });
  element.addEventListener("touchend", (e) => {
    if (!start) return;
    const direction = swipeDirection(e.changedTouches[0].clientX - start.x, e.changedTouches[0].clientY - start.y);
    start = null;
    if (direction) onSwipe(direction);
  });
}
