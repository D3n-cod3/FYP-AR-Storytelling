/**
 * Susuyan user testing (26 December 2026): builds the Google Form and its response spreadsheet.
 *
 * How to use: go to https://script.google.com, click New project, delete what is there,
 * paste this whole file, click Save, then Run (function: createSusuyanTestForm).
 * Allow the permissions Google asks for. The links to the form and the spreadsheet appear in
 * the Execution log, and both files are saved in your Google Drive.
 *
 * Run it once only. Each run makes a new form and a new spreadsheet.
 */

// The correct answers for the before/after knowledge quiz. They come from the
// verified checkpoint quizzes in content/stories/*.json.
var QUIZ = [
  { q: "What is parai?",
    choices: ["A kind of fish", "The rice plant", "A musical instrument"], answer: "The rice plant" },
  { q: "What do the people call the spirit that lives in the rice?",
    choices: ["Sompoton", "Kinabalu", "Bambazon"], answer: "Bambazon" },
  { q: "When is Kaamatan celebrated?",
    choices: ["Before planting rice", "After the rice harvest", "Only when it rains"], answer: "After the rice harvest" },
  { q: "What is a sompoton?",
    choices: ["A kind of food", "A boat", "A musical instrument made from bamboo and a gourd"],
    answer: "A musical instrument made from bamboo and a gourd" },
  { q: "What did the young woman in the Mount Kinabalu story carry on her back?",
    choices: ["A drum", "A wakid, a woven basket", "A fishing boat"], answer: "A wakid, a woven basket" }
];

// The standard System Usability Scale (Brooke, 1996). Odd items are positive, even items negative.
var SUS = [
  "I think that I would like to use this system frequently.",
  "I found the system unnecessarily complex.",
  "I thought the system was easy to use.",
  "I think that I would need the support of a technical person to be able to use this system.",
  "I found the various functions in this system were well integrated.",
  "I thought there was too much inconsistency in this system.",
  "I would imagine that most people would learn to use this system very quickly.",
  "I found the system very cumbersome to use.",
  "I felt very confident using the system.",
  "I needed to learn a lot of things before I could get going with this system."
];

// A simple version for children 7 to 12. An adult reads each sentence aloud.
var KID = [
  "I liked reading the stories.",
  "The stories were easy to understand.",
  "The buttons were easy to use.",
  "I liked the pictures.",
  "Listening to the story helped me.",
  "The quizzes were fun.",
  "I liked the AR book that came out of the card.",
  "I learned something new about KadazanDusun culture.",
  "I want to use Susuyan again."
];

// Extra questions for adults about the content and the AR (objective-related).
var ADULT_EXTRA = [
  "The stories are suitable for primary school pupils (age 7 to 12).",
  "The cultural content is presented respectfully.",
  "The AR book makes the stories more interesting than reading on the screen alone.",
  "Susuyan could help pupils learn about KadazanDusun culture.",
  "I would recommend Susuyan to teachers."
];

var TASKS = [
  "T1. Sign up or log in as a pupil",
  "T2. Open a storybook and read 3 pages",
  "T3. Change the story language (EN / BM / KD)",
  "T4. Listen to the narration",
  "T5. Open a cultural word card",
  "T6. Answer a checkpoint quiz",
  "T7. Find your stars, badges and progress",
  "T8. Open AR mode and scan the card",
  "T9. Turn a page in the AR book",
  "T10. (Adults) Log in as cikgu and open the class progress report"
];
var TASK_RESULTS = ["Done alone", "Done with help", "Not completed", "Not tried"];

function createSusuyanTestForm() {
  var form = FormApp.create("Susuyan user testing (26 Dec 2026)");
  form.setDescription(
    "Susuyan is a storytelling website, with an AR storybook, that helps primary school pupils learn " +
    "KadazanDusun folktales (Huminodun and Mount Kinabalu). It is a Final Year Project at the Faculty of " +
    "Computing and Informatics, Universiti Malaysia Sabah.\n\n" +
    "This test takes about 20 to 30 minutes. You will answer a few questions, use Susuyan, then answer a few more. " +
    "Taking part is voluntary and you can stop at any time. No names of children are collected: each person gets " +
    "a code such as P01. The answers are used only for the FYP thesis.");
  form.setCollectEmail(false);
  form.setAllowResponseEdits(false);
  form.setProgressBar(true);
  form.setConfirmationMessage("Thank you for testing Susuyan! Terima kasih! Kotohuadan!");

  // ---- Section 1: start ----
  form.addTextItem().setTitle("Participant code (filled in by the tester, e.g. P01)").setRequired(true)
    .setValidation(FormApp.createTextValidation().requireTextMatchesPattern("^P[0-9]{2}$")
      .setHelpText("Use a capital P and two digits, e.g. P01").build());
  var who = form.addMultipleChoiceItem().setTitle("Who is answering this form?").setRequired(true);

  // ---- Section 2a: under 18, parent consent ----
  var pbChild = form.addPageBreakItem().setTitle("Consent: participant under 18")
    .setHelpText("A parent or guardian must agree before a child takes part. The child's name is not recorded.");
  form.addCheckboxItem().setTitle("Parent or guardian consent").setRequired(true)
    .setChoiceValues(["I am the parent or guardian of this child. I have been told what the test involves and I agree that my child can take part. I understand my child can stop at any time."]);
  form.addTextItem().setTitle("Name of parent or guardian").setRequired(true);
  form.addListItem().setTitle("Child's age").setRequired(true)
    .setChoiceValues(["6 or younger", "7", "8", "9", "10", "11", "12", "13 to 17"]);

  // ---- Section 2b: adult consent ----
  var pbAdult = form.addPageBreakItem().setTitle("Consent: adult participant");
  form.addCheckboxItem().setTitle("Consent").setRequired(true)
    .setChoiceValues(["I have been told what the test involves and I agree to take part. I understand I can stop at any time."]);
  form.addMultipleChoiceItem().setTitle("Age group").setRequired(true)
    .setChoiceValues(["18 to 24", "25 to 39", "40 to 59", "60 or older"]);
  form.addMultipleChoiceItem().setTitle("Which describes you best?").setRequired(true)
    .setChoiceValues(["Parent or guardian", "Teacher or works in education", "Student", "Other"]);

  // ---- Section 3: background (everyone) ----
  var pbBackground = form.addPageBreakItem().setTitle("About you");
  form.addMultipleChoiceItem().setTitle("How well do you know the KadazanDusun language?").setRequired(true)
    .setChoiceValues(["Not at all", "A few words", "I can understand some", "I speak it well"]);
  form.addCheckboxItem().setTitle("Which of these stories did you know before today?")
    .setChoiceValues(["The Legend of Huminodun", "The Legend of Mount Kinabalu", "Neither"]);
  form.addMultipleChoiceItem().setTitle("Device used for the test").setRequired(true)
    .setChoiceValues(["iPhone", "Android phone", "Tablet", "Laptop or computer"]);

  // ---- Section 4: before quiz ----
  form.addPageBreakItem().setTitle("Quick quiz (before using Susuyan)")
    .setHelpText("It's fine not to know. Pick the answer you think is right.");
  QUIZ.forEach(function (x, i) {
    form.addMultipleChoiceItem().setTitle("Before-" + (i + 1) + ": " + x.q).setRequired(true)
      .setChoiceValues(x.choices.concat(["I don't know"]));
  });

  // ---- Section 5: use Susuyan, tester records task results ----
  var pbTasks = form.addPageBreakItem().setTitle("Now use Susuyan")
    .setHelpText("Keep this form open. Go to https://susuyan.vercel.app and try the tasks below. " +
      "When finished, the tester fills in this page.");
  form.addGridItem().setTitle("Task results (filled in by the tester)").setRequired(true)
    .setRows(TASKS).setColumns(TASK_RESULTS);
  form.addTextItem().setTitle("Total time using Susuyan (minutes)")
    .setValidation(FormApp.createTextValidation().requireNumberBetween(1, 180).build());
  var version = form.addMultipleChoiceItem().setTitle("Which questionnaire comes next?").setRequired(true);

  // ---- Section 6a: child questionnaire ----
  var pbKid = form.addPageBreakItem().setTitle("What did you think? (children)")
    .setHelpText("The adult reads each sentence aloud. 1 = not at all, 5 = very much.");
  KID.forEach(function (t, i) {
    form.addScaleItem().setTitle("Kid-" + (i + 1) + ": " + t).setBounds(1, 5)
      .setLabels("Not at all", "Very much").setRequired(true);
  });

  // ---- Section 6b: adult questionnaire (SUS + extra) ----
  var pbSus = form.addPageBreakItem().setTitle("What did you think? (adults)")
    .setHelpText("1 = strongly disagree, 5 = strongly agree.");
  SUS.forEach(function (t, i) {
    form.addScaleItem().setTitle("SUS-" + (i + 1) + ": " + t).setBounds(1, 5)
      .setLabels("Strongly disagree", "Strongly agree").setRequired(true);
  });
  ADULT_EXTRA.forEach(function (t, i) {
    form.addScaleItem().setTitle("Adult-" + (i + 1) + ": " + t).setBounds(1, 5)
      .setLabels("Strongly disagree", "Strongly agree").setRequired(true);
  });

  // ---- Section 7: after quiz ----
  var pbAfter = form.addPageBreakItem().setTitle("Quick quiz (after using Susuyan)")
    .setHelpText("The same questions as before. Pick the answer you think is right now.");
  QUIZ.forEach(function (x, i) {
    form.addMultipleChoiceItem().setTitle("After-" + (i + 1) + ": " + x.q).setRequired(true)
      .setChoiceValues(x.choices.concat(["I don't know"]));
  });

  // ---- Section 8: comments ----
  form.addPageBreakItem().setTitle("Your comments");
  form.addParagraphTextItem().setTitle("What did you like most?");
  form.addParagraphTextItem().setTitle("What was difficult or confusing?");
  form.addParagraphTextItem().setTitle("Did you notice anything wrong in the stories, words or KadazanDusun content?");
  form.addParagraphTextItem().setTitle("Any other suggestions?");
  form.addParagraphTextItem().setTitle("Tester's notes (what you observed)");

  // ---- Branching ----
  who.setChoices([
    who.createChoice("A child or teenager under 18 (an adult helps)", pbChild),
    who.createChoice("An adult (18 or over)", pbAdult)
  ]);
  // After the child consent page, skip the adult consent page.
  pbAdult.setGoToPage(pbBackground);
  version.setChoices([
    version.createChoice("Child version (age 7 to 12)", pbKid),
    version.createChoice("Adult version (SUS)", pbSus)
  ]);
  // After the child questionnaire, skip the adult one.
  pbSus.setGoToPage(pbAfter);

  // ---- Spreadsheet ----
  var ss = SpreadsheetApp.create("Susuyan user testing results (26 Dec 2026)");
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
  SpreadsheetApp.flush();
  ss = SpreadsheetApp.openById(ss.getId());
  var responses = null;
  ss.getSheets().forEach(function (s) { if (!responses && s.getFormUrl()) responses = s; });
  if (!responses) responses = ss.getSheets()[0];
  buildAnswerKey(ss);
  buildAnalysis(ss, responses.getName());
  buildObservationSheet(ss);
  // Remove the empty starter sheet ("Sheet1") that every new spreadsheet comes with.
  ss.getSheets().forEach(function (s) {
    if (!s.getFormUrl() && s.getLastRow() === 0 && ss.getSheets().length > 1) ss.deleteSheet(s);
  });

  Logger.log("Form to fill in: " + form.getPublishedUrl());
  Logger.log("Form editor:     " + form.getEditUrl());
  Logger.log("Results sheet:   " + ss.getUrl());
}

function buildAnswerKey(ss) {
  var sh = ss.insertSheet("Answer key");
  var rows = [["Quiz question", "Correct answer", "Source"]];
  QUIZ.forEach(function (x, i) {
    rows.push([(i + 1) + ". " + x.q, x.answer, "Susuyan checkpoint quiz (content/stories/*.json), checked in docs/verification/content-verification.md"]);
  });
  sh.getRange(1, 1, rows.length, 3).setValues(rows);
  styleHeader(sh.getRange(1, 1, 1, 3));
  sh.setColumnWidth(1, 420); sh.setColumnWidth(2, 340); sh.setColumnWidth(3, 460);
}

function col(resp, prefix) {
  // The whole response column whose header starts with prefix, found by name so it
  // keeps working even if Google puts the columns in a different order.
  // INDIRECT keeps the reference fixed: without it, Google shifts the rows down every time
  // a new response is inserted, and the formulas would point at the wrong rows.
  return "INDEX(INDIRECT(\"'" + resp + "'!2:1000\"),0,MATCH(\"" + prefix + "*\",INDIRECT(\"'" + resp + "'!1:1\"),0))";
}

function buildAnalysis(ss, resp) {
  var sh = ss.insertSheet("Analysis");
  var code = col(resp, "Participant code");
  var head = ["Participant", "Group", "SUS score (0-100)", "Child score (1-5 average)",
              "Before quiz (out of " + QUIZ.length + ")", "After quiz (out of " + QUIZ.length + ")", "Change"];
  sh.getRange(1, 1, 1, head.length).setValues([head]);
  styleHeader(sh.getRange(1, 1, 1, head.length));

  sh.getRange("A2").setFormula("=ARRAYFORMULA(IF(LEN(" + code + ")=0,\"\"," + code + "))");
  sh.getRange("B2").setFormula("=ARRAYFORMULA(IF(LEN(" + code + ")=0,\"\",IF(LEN(" + col(resp, "SUS-1:") + ")>0,\"Adult\",\"Child\")))");

  var parts = [];
  for (var i = 1; i <= 10; i++) {
    var c = col(resp, "SUS-" + i + ":");
    parts.push(i % 2 === 1 ? "(" + c + "-1)" : "(5-" + c + ")");
  }
  sh.getRange("C2").setFormula("=ARRAYFORMULA(IF(LEN(" + col(resp, "SUS-1:") + ")=0,\"\",2.5*(" + parts.join("+") + ")))");

  var kids = [];
  for (var k = 1; k <= KID.length; k++) kids.push(col(resp, "Kid-" + k + ":"));
  sh.getRange("D2").setFormula("=ARRAYFORMULA(IF(LEN(" + kids[0] + ")=0,\"\",ROUND((" + kids.join("+") + ")/" + KID.length + ",2)))");

  ["Before", "After"].forEach(function (when, w) {
    var hits = [];
    for (var q = 1; q <= QUIZ.length; q++) {
      hits.push("(" + col(resp, when + "-" + q + ":") + "='Answer key'!$B$" + (q + 1) + ")");
    }
    sh.getRange(2, 5 + w).setFormula("=ARRAYFORMULA(IF(LEN(" + code + ")=0,\"\"," + hits.join("+") + "))");
  });
  sh.getRange("G2").setFormula("=ARRAYFORMULA(IF(LEN(E2:E)=0,\"\",F2:F-E2:E))");

  // Summary block to the right.
  var s = [
    ["Summary", ""],
    ["Participants", "=COUNTIF(A2:A1000,\"P*\")"],
    ["Adults", "=COUNTIF(B2:B,\"Adult\")"],
    ["Children", "=COUNTIF(B2:B,\"Child\")"],
    ["Average SUS score", "=IFERROR(ROUND(AVERAGE(C2:C),1),\"-\")"],
    ["Average child score", "=IFERROR(ROUND(AVERAGE(D2:D),2),\"-\")"],
    ["Average before quiz", "=IFERROR(ROUND(AVERAGE(E2:E),2),\"-\")"],
    ["Average after quiz", "=IFERROR(ROUND(AVERAGE(F2:F),2),\"-\")"],
    ["Average change", "=IFERROR(ROUND(AVERAGE(G2:G),2),\"-\")"],
    ["", ""],
    ["How to read SUS", "Above 68 is above average usability; 80.3 or more is excellent (Sauro & Lewis)."]
  ];
  sh.getRange(1, 9, s.length, 2).setValues(s);
  styleHeader(sh.getRange(1, 9, 1, 2));
  sh.setColumnWidth(9, 180); sh.setColumnWidth(10, 420);
  sh.setFrozenRows(1);
}

function buildObservationSheet(ss) {
  var sh = ss.insertSheet("Observation (print)");
  var head = ["Code", "Age"].concat(TASKS.map(function (t) { return t.split(".")[0]; }))
    .concat(["Minutes", "Notes"]);
  sh.getRange(1, 1, 1, head.length).setValues([head]);
  styleHeader(sh.getRange(1, 1, 1, head.length));
  var rows = [];
  for (var i = 1; i <= 15; i++) {
    var r = ["P" + (i < 10 ? "0" + i : i), ""];
    for (var j = 0; j < TASKS.length + 2; j++) r.push("");
    rows.push(r);
  }
  sh.getRange(2, 1, rows.length, head.length).setValues(rows)
    .setBorder(true, true, true, true, true, true);
  sh.setRowHeights(2, rows.length, 34);
  sh.setColumnWidth(head.length, 260);
  var key = ["Key: A = done alone, H = done with help, X = not completed, - = not tried"]
    .concat(TASKS);
  sh.getRange(rows.length + 3, 1, key.length, 1).setValues(key.map(function (k) { return [k]; }));
}

function styleHeader(range) {
  range.setFontWeight("bold").setBackground("#1F3A5F").setFontColor("#FFFFFF").setWrap(true);
}
