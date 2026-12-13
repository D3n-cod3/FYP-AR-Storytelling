// Module 7: spotting failed server answers in AR, and telling the pupil in plain words.
import { test } from "node:test";
import assert from "node:assert/strict";
import { problemWith, friendlyMessage } from "../../susuyan/static/ar/js/errors.js";

const json = { get: () => "application/json" };
const html = { get: () => "text/html; charset=utf-8" };

test("a normal JSON answer is fine", () => {
  assert.equal(problemWith({ ok: true, status: 200, redirected: false, headers: json }), null);
});

test("being sent to the login page means the login has expired", () => {
  assert.equal(problemWith({ ok: true, status: 200, redirected: true, headers: html }), "logged-out");
});

test("an HTML page instead of JSON is a problem too", () => {
  assert.equal(problemWith({ ok: true, status: 200, redirected: false, headers: html }), "logged-out");
});

test("a server error is a problem", () => {
  assert.equal(problemWith({ ok: false, status: 500, redirected: false, headers: json }), "server");
});

test("the pupil gets a plain message for each kind of problem", () => {
  assert.match(friendlyMessage({ kind: "logged-out" }), /log in again/i);
  assert.match(friendlyMessage({ kind: "server" }), /try again/i);
  assert.match(friendlyMessage(new TypeError("Failed to fetch")), /try again/i);  // offline
});
