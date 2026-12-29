// Module 7: which page the AR book is on, and what the Next button should do.
// Only bookkeeping lives here, so it can be tested without a camera. The server still checks
// every page (POST /api/ar/.../read), so this can't be used to skip ahead.

export class BookState {
  // `story` is the JSON from GET /api/ar/stories/<slug>.
  constructor(story) {
    this.story = story;
    this.closed = true;
    this.page = story.start_page;  // where the pupil left off, or page 1 of a finished story
    this.allowed = story.allowed_page;
    this.checkpoints = new Set(story.pages.filter((p) => p.checkpoint).map((p) => p.number));
  }

  canGoBack() {
    return !this.closed && this.page > 1;
  }

  // "open" a closed book, show the "checkpoint" quiz, turn to the "next" page, "end" of the story,
  // or "locked" (the next page isn't allowed yet).
  // The checkpoint quiz comes up every time the reader gets to it until the story is finished. After that
  // the server no longer marks the answered ones as checkpoints (as on the website).
  nextAction() {
    if (this.closed) return "open";
    if (this.checkpoints.has(this.page)) return "checkpoint";
    return this.nextAfterQuiz();
  }

  // What happens once this page's quiz (if any) is done: "next", "end" or "locked".
  nextAfterQuiz() {
    if (this.page >= this.story.page_count) return "end";
    if (this.page + 1 > this.allowed) return "locked";
    return "next";
  }

  // Open the book at page n, kept between page 1 and the highest allowed page.
  goTo(n) {
    this.closed = false;
    this.page = Math.max(1, Math.min(n, this.allowed));
  }

  // The server's latest answer to "how far may this pupil read?".
  applyAllowed(n) {
    this.allowed = n;
  }
}
