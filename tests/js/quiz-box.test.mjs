// Module 7: the wording of a marked checkpoint answer in the AR quiz box (same words as the website).
import { test } from "node:test";
import assert from "node:assert/strict";
import { describeAnswer, allAnswered } from "../../susuyan/static/ar/js/quiz-text.js";

const question = {
  id: 7,
  prompt: { en: "Q one?", ms: "S satu?" },
  choices: [
    { id: 1, text: { en: "Right", ms: "Betul" } },
    { id: 2, text: { en: "Wrong", ms: "Salah" } },
  ],
};

test("a right answer says so", () => {
  const result = { question_id: 7, correct: true, chosen_choice_id: 1, correct_choice_id: 1, explanation: { en: "Because.", ms: "Kerana." } };
  assert.deepEqual(describeAnswer(question, result, "en"), {
    right: true, prompt: "Q one?", lines: ["✅ Right, correct!"], explanation: "Because.",
  });
});

test("a wrong answer shows the pupil's choice and the right one, in Malay", () => {
  const result = { question_id: 7, correct: false, chosen_choice_id: 2, correct_choice_id: 1, explanation: { en: "Because.", ms: "Kerana." } };
  assert.deepEqual(describeAnswer(question, result, "ms"), {
    right: false, prompt: "S satu?", lines: ["❌ You chose: Salah", "The answer is: Betul"], explanation: "Kerana.",
  });
});

test("an unanswered question says so", () => {
  const result = { question_id: 7, correct: false, chosen_choice_id: null, correct_choice_id: 1, explanation: { en: "", ms: "" } };
  assert.deepEqual(describeAnswer(question, result, "kd").lines, ["❌ Not answered", "The answer is: Right"]);
});

test("the Check button waits until every question has an answer", () => {
  const questions = [{ id: 7 }, { id: 8 }];
  assert.equal(allAnswered(questions, { 7: 1 }), false);
  assert.equal(allAnswered(questions, { 7: 1, 8: 3 }), true);
});
