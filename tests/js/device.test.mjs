// Module 7: which devices may open the AR camera page.
import { test } from "node:test";
import assert from "node:assert/strict";
import { arSupport } from "../../susuyan/static/ar/js/device.js";

const IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1";
const ANDROID = "Mozilla/5.0 (Linux; Android 14; SM-A546E) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Mobile Safari/537.36";
const WINDOWS = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36";
const IPAD = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15";

test("an iPhone with a camera may use AR", () => {
  assert.equal(arSupport({ userAgent: IPHONE, maxTouchPoints: 5, hasGetUserMedia: true }), "ok");
});

test("an Android phone with a camera may use AR", () => {
  assert.equal(arSupport({ userAgent: ANDROID, maxTouchPoints: 5, hasGetUserMedia: true }), "ok");
});

test("a Windows laptop is told to use a phone", () => {
  assert.equal(arSupport({ userAgent: WINDOWS, maxTouchPoints: 0, hasGetUserMedia: true }), "not-phone");
});

test("an iPad (which reports itself as a Mac) may use AR", () => {
  assert.equal(arSupport({ userAgent: IPAD, maxTouchPoints: 5, hasGetUserMedia: true }), "ok");
});

test("a phone without camera access is told so", () => {
  assert.equal(arSupport({ userAgent: IPHONE, maxTouchPoints: 5, hasGetUserMedia: false }), "no-camera");
});
