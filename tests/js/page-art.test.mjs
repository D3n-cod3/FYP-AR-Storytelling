// Module 7: wrapping story text into lines for the AR book's pages.
import { test } from "node:test";
import assert from "node:assert/strict";
import { wrapText } from "../../susuyan/static/ar/js/page-art.js";

const measure = (s) => s.length * 10;  // every character is 10 px wide

test("text wraps at the line width", () => {
  assert.deepEqual(wrapText(measure, "the rice grew tall and green", 140), ["the rice grew", "tall and green"]);
});

test("a word longer than the line gets a line of its own", () => {
  assert.deepEqual(wrapText(measure, "a Kinoingan b", 50), ["a", "Kinoingan", "b"]);
});

test("empty text gives no lines", () => {
  assert.deepEqual(wrapText(measure, "", 100), []);
  assert.deepEqual(wrapText(measure, "   ", 100), []);
});
