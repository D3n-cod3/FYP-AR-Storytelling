// Module 7: the checkpoint quiz in AR. When the pupil reaches a page with a checkpoint, this box
// pops up over the blurred book with the same questions as the website. After answering, it shows
// what was right or wrong, the explanations and the stars, then closes so reading can carry on.
import * as api from "./api.js";
import { friendlyMessage } from "./errors.js";
import { el, showModal, starsText } from "./overlay.js";
import { allAnswered, describeAnswer, textIn } from "./quiz-text.js";

// Run the quiz after page `page`. Resolves with the server's result once the pupil closes the box,
// or with null if they closed it without an answer being marked (so the book stays on this page).
// Teachers also get a "Skip quiz" button, which resolves with { skipped: true }.
export async function runCheckpoint(slug, page, lang) {
  const { questions, can_skip: canSkip } = await api.getCheckpoint(slug, page);
  const answers = {};
  let result = null;

  const content = el("div", "ar-quiz");
  content.appendChild(el("h2", "", "Quiz time!"));
  content.appendChild(el("p", "small muted", "Answer the questions, then check your answers."));

  // One question: its text and a big button for each answer.
  questions.forEach((q, i) => {
    const block = el("fieldset", "ar-question");
    block.appendChild(el("legend", "", `${i + 1}. ${textIn(q.prompt, lang)}`));
    for (const choice of q.choices) {
      const button = el("button", "ar-choice", textIn(choice.text, lang));
      button.type = "button";
      button.setAttribute("aria-pressed", "false");
      button.addEventListener("click", () => {
        answers[q.id] = choice.id;
        for (const other of block.querySelectorAll(".ar-choice")) other.setAttribute("aria-pressed", "false");
        button.setAttribute("aria-pressed", "true");
        check.disabled = !allAnswered(questions, answers);
      });
      block.appendChild(button);
    }
    content.appendChild(block);
  });

  const problem = el("p", "ar-quiz-problem", "");  // shown if the answers can't be sent
  problem.setAttribute("role", "alert");
  const check = el("button", "btn btn-gold ar-quiz-check", "Check my answers");
  check.type = "button";
  check.disabled = true;
  check.addEventListener("click", async () => {
    check.disabled = true;
    check.textContent = "Checking…";
    problem.textContent = "";
    try {
      result = await api.submitCheckpoint(slug, page, answers);
    } catch (error) {
      // Don't leave the pupil stuck: say what happened and let them try again or close the box.
      problem.textContent = friendlyMessage(error);
      check.textContent = "Try again";
      check.disabled = false;
      return;
    }
    showResult();
  });
  content.appendChild(check);
  content.appendChild(problem);
  if (canSkip) {
    const skip = el("button", "btn btn-ghost", "Skip quiz →");
    skip.type = "button";
    skip.dataset.close = "";
    skip.addEventListener("click", () => { result = { skipped: true }; });
    content.appendChild(skip);
  }
  const close = el("button", "btn btn-ghost", "Close");
  close.type = "button";
  close.dataset.close = "";
  content.appendChild(close);

  // Replace the questions with the marked answers, the explanations and the stars.
  function showResult() {
    content.replaceChildren();
    content.appendChild(el("h2", "", result.score === result.max_score ? "Well done! 🎉" : "Good try!"));
    content.appendChild(el("p", "ar-stars", starsText(result.stars)));
    content.appendChild(el("p", "", `You got ${result.score} out of ${result.max_score}.`));
    const list = el("ol", "ar-results");
    for (const r of result.results) {
      const question = questions.find((q) => q.id === r.question_id);
      const answer = describeAnswer(question, r, lang);
      const item = el("li", answer.right ? "right" : "wrong");
      item.appendChild(el("strong", "", answer.prompt));
      for (const line of answer.lines) item.appendChild(el("p", "", line));
      if (answer.explanation) item.appendChild(el("p", "small muted", answer.explanation));
      list.appendChild(item);
    }
    content.appendChild(list);
    const go = el("button", "btn", "Continue reading →");
    go.type = "button";
    go.dataset.close = "";
    content.appendChild(go);
    go.focus();
  }

  await showModal(content);
  return result;
}
