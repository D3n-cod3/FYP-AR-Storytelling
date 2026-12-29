// Module 7: which page the AR book shows, and what the Next button does.
import { test } from "node:test";
import assert from "node:assert/strict";
import { BookState } from "../../susuyan/static/ar/js/book-state.js";

// Same shape as GET /api/ar/stories/demo: 4 pages, checkpoint after page 2.
function demoStory(overrides = {}) {
  const pages = [1, 2, 3, 4].map((n) => ({ number: n, checkpoint: n === 2, checkpoint_passed: false }));
  return { page_count: 4, allowed_page: 2, start_page: 2, tracked: true, pages, ...overrides };
}

test("a closed book opens first", () => {
  const book = new BookState(demoStory());
  assert.equal(book.closed, true);
  assert.equal(book.nextAction(), "open");
  assert.equal(book.page, 2);  // opens where the pupil left off
});

test("a page with an unanswered checkpoint leads to the quiz", () => {
  const book = new BookState(demoStory());
  book.goTo(2);
  assert.equal(book.closed, false);
  assert.equal(book.nextAction(), "checkpoint");
});

test("after the checkpoint page, the next page opens", () => {
  const book = new BookState(demoStory({ allowed_page: 4 }));
  book.goTo(3);
  assert.equal(book.nextAction(), "next");
});

test("the last page is the end", () => {
  const book = new BookState(demoStory({ allowed_page: 4, start_page: 4 }));
  book.goTo(4);
  assert.equal(book.nextAction(), "end");
});

test("a page beyond the allowed one is locked", () => {
  const book = new BookState(demoStory({ allowed_page: 1, start_page: 1 }));
  book.goTo(1);
  assert.equal(book.nextAction(), "locked");
});

test("goTo never goes below page 1 or past the allowed page", () => {
  const book = new BookState(demoStory());
  book.goTo(0);
  assert.equal(book.page, 1);
  book.goTo(4);
  assert.equal(book.page, 2);
});

test("Back is only possible after page 1 of an open book", () => {
  const book = new BookState(demoStory());
  assert.equal(book.canGoBack(), false);  // closed
  book.goTo(1);
  assert.equal(book.canGoBack(), false);
  book.goTo(2);
  assert.equal(book.canGoBack(), true);
});

test("a checkpoint answered before is asked again while the story is unfinished", () => {
  const story = demoStory({ allowed_page: 4 });
  story.pages[1].checkpoint_passed = true;
  const book = new BookState(story);
  book.goTo(2);
  assert.equal(book.nextAction(), "checkpoint");
});

test("after the quiz, the book turns to the next page", () => {
  const book = new BookState(demoStory({ allowed_page: 3 }));
  book.goTo(2);
  assert.equal(book.nextAfterQuiz(), "next");
});

test("a quiz after the last page leads to the end", () => {
  const story = demoStory({ allowed_page: 4 });
  story.pages[3].checkpoint = true;
  const book = new BookState(story);
  book.goTo(4);
  assert.equal(book.nextAction(), "checkpoint");
  assert.equal(book.nextAfterQuiz(), "end");
});
