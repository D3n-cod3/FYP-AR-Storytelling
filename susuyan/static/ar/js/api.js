// Module 7: talking to the Susuyan server from the AR page (see susuyan/blueprints/ar.py).
// Every request carries the CSRF token, like static/js/reader.js, so other websites can't post for the pupil.

import { problemWith } from "./errors.js";

function csrfToken() {
  return document.querySelector('meta[name="csrf-token"]').content;
}

// Send a request and return the JSON answer. Problems throw an error with .kind ("logged-out" or
// "server"), .status and .data (the server's JSON); a dropped connection throws fetch's own error.
async function request(method, url, body) {
  const response = await fetch(url, {
    method,
    headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken() },
    body: body === undefined ? undefined : JSON.stringify(body),
    credentials: "same-origin",
  });
  const problem = problemWith(response);
  const data = problem === "logged-out" ? {} : await response.json().catch(() => ({}));
  if (problem) {
    const error = new Error(data.error || problem);
    error.kind = problem;
    error.status = response.status;
    error.data = data;
    throw error;
  }
  return data;
}

export const getStories = () => request("GET", "/api/ar/stories");
export const getStory = (slug) => request("GET", `/api/ar/stories/${slug}`);
export const readPage = (slug, n) => request("POST", `/api/ar/stories/${slug}/pages/${n}/read`, {});
export const getCheckpoint = (slug, n) => request("GET", `/api/ar/stories/${slug}/checkpoints/${n}`);
export const submitCheckpoint = (slug, n, answers) =>
  request("POST", `/api/ar/stories/${slug}/checkpoints/${n}`, { answers });
export const setLang = (lang) => request("POST", "/api/reader-lang", { lang });
export const collectTerm = (slug) => request("POST", `/api/terms/${slug}/collect`);
