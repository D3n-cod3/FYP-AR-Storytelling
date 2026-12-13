// Module 7: which finger movements count as a page-turn swipe in AR (same rule as the website reader).
import { test } from "node:test";
import assert from "node:assert/strict";
import { swipeDirection } from "../../susuyan/static/ar/js/swipe.js";

test("swiping left turns to the next page, like a book", () => {
  assert.equal(swipeDirection(-120, 10), "next");
});

test("swiping right goes back a page", () => {
  assert.equal(swipeDirection(120, -5), "back");
});

test("a short movement is not a swipe", () => {
  assert.equal(swipeDirection(40, 0), null);
});

test("a mostly up-and-down movement is not a swipe", () => {
  assert.equal(swipeDirection(-80, 70), null);
});
