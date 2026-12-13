// Module 7: the words shown for checkpoint quizzes in AR. Same wording as the website's result list
// (templates/quizzes/_question.html). Kept separate from the page code so it can be tested on its own.

// Checkpoint questions exist in English and Malay; KadazanDusun readers see English, as on the website.
export function textIn(texts, lang) {
  return (lang === "ms" && texts.ms) || texts.en;
}

// One marked answer: { right, prompt, lines, explanation }.
export function describeAnswer(question, result, lang) {
  const choiceText = (id) => {
    const choice = question.choices.find((c) => c.id === id);
    return choice ? textIn(choice.text, lang) : "";
  };
  const lines = result.correct
    ? [`✅ ${choiceText(result.chosen_choice_id)}, correct!`]
    : [
        result.chosen_choice_id ? `❌ You chose: ${choiceText(result.chosen_choice_id)}` : "❌ Not answered",
        `The answer is: ${choiceText(result.correct_choice_id)}`,
      ];
  return {
    right: result.correct,
    prompt: textIn(question.prompt, lang),
    lines,
    explanation: textIn(result.explanation, lang),
  };
}

// True when every question has a chosen answer.
export function allAnswered(questions, answers) {
  return questions.every((q) => answers[q.id] !== undefined);
}
