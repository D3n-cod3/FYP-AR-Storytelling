// Module 7: choosing a text-to-speech voice for AR narration (same rules as static/js/narration.js).
import { test } from "node:test";
import assert from "node:assert/strict";
import { pickVoice } from "../../susuyan/static/ar/js/narrate.js";

const voices = [
  { lang: "en-GB", name: "English" },
  { lang: "id-ID", name: "Indonesian" },
];

test("an English voice is picked for English", () => {
  assert.equal(pickVoice(voices, "en-GB").name, "English");
});

test("Bahasa Melayu falls back to an Indonesian voice, which sounds close", () => {
  assert.equal(pickVoice(voices, "ms-MY").name, "Indonesian");
});

test("a Malay voice is preferred when the device has one", () => {
  assert.equal(pickVoice([...voices, { lang: "ms-MY", name: "Malay" }], "ms-MY").name, "Malay");
});

test("no voice when nothing suitable is installed", () => {
  assert.equal(pickVoice([{ lang: "fr-FR", name: "French" }], "ms-MY"), null);
});
