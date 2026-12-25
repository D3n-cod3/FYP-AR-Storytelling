/**
 * Susuyan teacher evaluation: builds the Google Form for teachers (SUS + teaching value)
 * and its results spreadsheet.
 *
 * How to use: go to https://script.google.com, click New project, delete what is there,
 * paste this whole file, click Save, then Run (function: createSusuyanTeacherForm).
 * The links to the form and the spreadsheet appear in the Execution log.
 *
 * Run it once only. Each run makes a new form and a new spreadsheet.
 */

var SITE = "https://susuyan.vercel.app";

// The standard System Usability Scale (Brooke, 1996). Odd items are positive, even items negative.
// The Malay line under each item is a helper translation so teachers can answer in either language.
var SUS = [
  ["I think that I would like to use this system frequently.",
   "Saya rasa saya ingin menggunakan sistem ini dengan kerap."],
  ["I found the system unnecessarily complex.",
   "Saya dapati sistem ini terlalu rumit tanpa sebab."],
  ["I thought the system was easy to use.",
   "Saya rasa sistem ini mudah digunakan."],
  ["I think that I would need the support of a technical person to be able to use this system.",
   "Saya rasa saya memerlukan bantuan orang teknikal untuk menggunakan sistem ini."],
  ["I found the various functions in this system were well integrated.",
   "Saya dapati fungsi-fungsi dalam sistem ini disepadukan dengan baik."],
  ["I thought there was too much inconsistency in this system.",
   "Saya rasa terdapat terlalu banyak ketidakselarasan dalam sistem ini."],
  ["I would imagine that most people would learn to use this system very quickly.",
   "Saya rasa kebanyakan orang boleh belajar menggunakan sistem ini dengan cepat."],
  ["I found the system very cumbersome to use.",
   "Saya dapati sistem ini sangat janggal untuk digunakan."],
  ["I felt very confident using the system.",
   "Saya berasa sangat yakin semasa menggunakan sistem ini."],
  ["I needed to learn a lot of things before I could get going with this system.",
   "Saya perlu belajar banyak perkara sebelum boleh mula menggunakan sistem ini."]
];

// Questions about Susuyan's value for teaching, on the same 1-5 scale.
var TEACH = [
  ["The stories suit the age and reading level of primary school pupils.",
   "Cerita-cerita ini sesuai dengan umur dan tahap bacaan murid sekolah rendah."],
  ["The cultural content (Huminodun, Mount Kinabalu, KadazanDusun words) is accurate and respectful.",
   "Kandungan budaya (Huminodun, Gunung Kinabalu, perkataan KadazanDusun) tepat dan menghormati budaya."],
  ["The checkpoint quizzes check whether pupils understood the story.",
   "Kuiz semakan dapat menguji sama ada murid memahami cerita."],
  ["The class dashboard tells me useful things about my pupils' progress.",
   "Papan pemuka kelas memberi maklumat berguna tentang kemajuan murid saya."],
  ["The AR storybook would make pupils more interested in the stories.",
   "Buku cerita AR akan membuatkan murid lebih berminat dengan cerita."],
  ["I would use Susuyan in my lessons.",
   "Saya akan menggunakan Susuyan dalam pengajaran saya."],
  ["Susuyan can help pupils learn about KadazanDusun culture.",
   "Susuyan boleh membantu murid mempelajari budaya KadazanDusun."]
];

// The tasks teachers try on the live site. Short labels are used as the grid rows.
var TASKS = [
  "T1. Sign up as a teacher (Daftar sebagai guru)",
  "T2. Create a class and find its class code (Cipta kelas dan cari kod kelas)",
  "T3. Read a story and switch between English and BM (Baca cerita, tukar bahasa)",
  "T4. Answer a checkpoint quiz in a story (Jawab kuiz semakan)",
  "T5. Try the AR storybook with the AR card (Cuba buku cerita AR)",
  "T6. Join your class as a pupil in a private window (Masuk kelas sebagai murid)",
  "T7. Open the class dashboard and look at a pupil's progress (Lihat kemajuan murid)",
  "T8. Download the pupil list as a CSV file (Muat turun senarai murid, CSV)",
  "T9. Open the Narration page, look only (Buka halaman Narration, lihat sahaja)"
];
var TASK_RESULTS = ["Done alone", "Done with some help", "Tried but could not finish", "Did not try"];

function createSusuyanTeacherForm() {
  var form = FormApp.create("Susuyan teacher evaluation (Dec 2026)");
  form.setDescription(
    "Susuyan is a storytelling website, with an AR storybook, that helps primary school pupils learn " +
    "KadazanDusun folktales (Huminodun and Mount Kinabalu). It is a Final Year Project at the Faculty of " +
    "Computing and Informatics, Universiti Malaysia Sabah.\n\n" +
    "This form asks teachers to try Susuyan and rate it. It takes about 20 to 30 minutes. Taking part is " +
    "voluntary, and your name is not collected: you answer with the code you were given (for example T01). " +
    "The answers are used only for the FYP thesis.\n\n" +
    "Borang ini untuk guru mencuba dan menilai Susuyan (20 hingga 30 minit). Penyertaan adalah sukarela dan " +
    "nama anda tidak dikumpul.");
  form.setCollectEmail(false);
  form.setAllowResponseEdits(false);
  form.setProgressBar(true);
  form.setConfirmationMessage("Thank you for evaluating Susuyan! Terima kasih, cikgu! Kotohuadan!");

  // ---- Section 1: start and consent ----
  form.addTextItem().setTitle("Teacher code (Kod guru), e.g. T01").setRequired(true)
    .setValidation(FormApp.createTextValidation().requireTextMatchesPattern("^T[0-9]{2}$")
      .setHelpText("Use a capital T and two digits, e.g. T01").build());
  form.addCheckboxItem().setTitle("Consent (Persetujuan)").setRequired(true)
    .setChoiceValues(["I agree to take part. My answers can be used anonymously in the FYP thesis. " +
                      "(Saya bersetuju mengambil bahagian.)"]);
  form.addMultipleChoiceItem().setTitle("May your written comments be quoted in the thesis without your name?")
    .setChoiceValues(["Yes (Ya)", "No (Tidak)"]).setRequired(true);

  // ---- Section 2: about you ----
  form.addPageBreakItem().setTitle("About you (Tentang anda)");
  form.addMultipleChoiceItem().setTitle("How long have you been teaching? (Pengalaman mengajar)").setRequired(true)
    .setChoiceValues(["Less than 1 year", "1 to 5 years", "6 to 10 years", "More than 10 years",
                      "Not a teacher yet (trainee or student teacher)"]);
  form.addCheckboxItem().setTitle("Which pupils do you teach? (Murid yang diajar)").setRequired(true)
    .setChoiceValues(["Year 1 to 3 (Tahun 1 hingga 3)", "Year 4 to 6 (Tahun 4 hingga 6)", "Secondary school"])
    .showOtherOption(true);
  form.addCheckboxItem().setTitle("Which subjects do you teach? (Subjek)").setRequired(true)
    .setChoiceValues(["Bahasa Melayu", "English", "Bahasa Kadazandusun", "Sejarah", "Pendidikan Moral / Islam",
                      "Sains / Matematik"])
    .showOtherOption(true);
  form.addMultipleChoiceItem().setTitle("How well do you know KadazanDusun? (Penguasaan bahasa KadazanDusun)")
    .setRequired(true)
    .setChoiceValues(["Not at all", "A few words", "Can hold a simple conversation", "Fluent or native speaker"]);
  form.addScaleItem().setTitle("How confident are you using websites and apps for teaching? " +
                               "(Keyakinan menggunakan teknologi dalam pengajaran)")
    .setBounds(1, 5).setLabels("Not confident", "Very confident").setRequired(true);
  form.addCheckboxItem().setTitle("Which devices did you use to try Susuyan? (Peranti)").setRequired(true)
    .setChoiceValues(["Laptop or desktop computer", "Android phone", "iPhone", "Tablet or iPad"]);

  // ---- Section 3: tasks ----
  form.addPageBreakItem().setTitle("Try Susuyan (Cuba Susuyan)")
    .setHelpText(
      "Open " + SITE + " and try the tasks below, then come back and tell us how each one went.\n\n" +
      "1. Click Sign up, choose Teacher, and make an account. Use any username; you do not need your real name.\n" +
      "2. Create a class (any name, e.g. 'Test class'). Note the class code it shows.\n" +
      "3. Open a story (Huminodun or Mount Kinabalu). Read a few pages and switch the language.\n" +
      "4. Keep reading until a checkpoint quiz appears, and answer it.\n" +
      "5. Open the AR storybook on a phone and point the camera at the AR card (sent with this form).\n" +
      "6. Open a private / incognito window, sign up as a pupil with your class code, and read a few pages.\n" +
      "7. Go back to your teacher account, open the class dashboard and look at that pupil's progress.\n" +
      "8. On the dashboard, download the pupil list (CSV).\n" +
      "9. Open the Narration page. Please only look: do not upload or delete recordings, because they are " +
      "shared by every user.\n\n" +
      "If a task does not work, that is useful to know: choose 'Tried but could not finish'.");
  form.addGridItem().setTitle("How did each task go? (Bagaimana setiap tugasan?)").setRequired(true)
    .setRows(TASKS).setColumns(TASK_RESULTS);
  form.addTextItem().setTitle("About how many minutes did you spend on the tasks? (Minit)")
    .setValidation(FormApp.createTextValidation().requireNumber().build());
  form.addParagraphTextItem().setTitle("If a task did not work, what happened? (Jika tugasan gagal, apa yang berlaku?)");

  // ---- Section 4: SUS ----
  form.addPageBreakItem().setTitle("Using Susuyan (System Usability Scale)")
    .setHelpText("Rate each sentence. 1 = strongly disagree, 5 = strongly agree.\n" +
                 "1 = sangat tidak setuju, 5 = sangat setuju.");
  SUS.forEach(function (t, i) {
    form.addScaleItem().setTitle("SUS-" + (i + 1) + ": " + t[0]).setHelpText(t[1]).setBounds(1, 5)
      .setLabels("Strongly disagree", "Strongly agree").setRequired(true);
  });

  // ---- Section 5: teaching value ----
  form.addPageBreakItem().setTitle("Susuyan for teaching (Susuyan untuk pengajaran)")
    .setHelpText("1 = strongly disagree, 5 = strongly agree.");
  TEACH.forEach(function (t, i) {
    form.addScaleItem().setTitle("Teach-" + (i + 1) + ": " + t[0]).setHelpText(t[1]).setBounds(1, 5)
      .setLabels("Strongly disagree", "Strongly agree").setRequired(true);
  });

  // ---- Section 6: comments ----
  form.addPageBreakItem().setTitle("Your comments (Komen anda)");
  form.addParagraphTextItem().setTitle("What did you like most? (Apa yang paling anda suka?)");
  form.addParagraphTextItem().setTitle("What was difficult or confusing? (Apa yang sukar atau mengelirukan?)");
  form.addParagraphTextItem().setTitle(
    "Did you notice anything wrong in the stories, words or KadazanDusun content? (Ada kesilapan kandungan?)");
  form.addParagraphTextItem().setTitle(
    "What would make Susuyan more useful in your classroom? (Cadangan untuk bilik darjah)");

  // ---- Spreadsheet ----
  var ss = SpreadsheetApp.create("Susuyan teacher evaluation results (Dec 2026)");
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
  SpreadsheetApp.flush();
  ss = SpreadsheetApp.openById(ss.getId());
  var responses = null;
  ss.getSheets().forEach(function (s) { if (!responses && s.getFormUrl()) responses = s; });
  if (!responses) responses = ss.getSheets()[0];
  buildAnalysis(ss, responses.getName());
  buildItems(ss, responses.getName());
  // Remove the empty starter sheet ("Sheet1") that every new spreadsheet comes with.
  ss.getSheets().forEach(function (s) {
    if (!s.getFormUrl() && s.getLastRow() === 0 && ss.getSheets().length > 1) ss.deleteSheet(s);
  });

  PropertiesService.getScriptProperties().setProperties({ formId: form.getId(), sheetId: ss.getId() });
  Logger.log("Form to fill in: " + form.getPublishedUrl());
  Logger.log("Form editor:     " + form.getEditUrl());
  Logger.log("Results sheet:   " + ss.getUrl());
}

function col(resp, prefix) {
  // The whole response column whose header starts with prefix, found by name.
  // INDIRECT keeps the reference fixed: without it, Google shifts the rows down every time
  // a new response is inserted, and the formulas would point at the wrong rows.
  return "INDEX(INDIRECT(\"'" + resp + "'!2:1000\"),0,MATCH(\"" + prefix + "*\",INDIRECT(\"'" + resp + "'!1:1\"),0))";
}

function buildAnalysis(ss, resp) {
  var sh = ss.insertSheet("Analysis");
  var code = col(resp, "Teacher code");
  var head = ["Teacher", "SUS score (0-100)", "Teaching value (1-5 average)",
              "Tasks done alone (of " + TASKS.length + ")", "Tasks not finished"];
  sh.getRange(1, 1, 1, head.length).setValues([head]);
  styleHeader(sh.getRange(1, 1, 1, head.length));

  sh.getRange("A2").setFormula("=ARRAYFORMULA(IF(LEN(" + code + ")=0,\"\"," + code + "))");

  var parts = [];
  for (var i = 1; i <= 10; i++) {
    var c = col(resp, "SUS-" + i + ":");
    parts.push(i % 2 === 1 ? "(" + c + "-1)" : "(5-" + c + ")");
  }
  sh.getRange("B2").setFormula("=ARRAYFORMULA(IF(LEN(" + col(resp, "SUS-1:") + ")=0,\"\",2.5*(" + parts.join("+") + ")))");

  var teach = [];
  for (var k = 1; k <= TEACH.length; k++) teach.push(col(resp, "Teach-" + k + ":"));
  sh.getRange("C2").setFormula("=ARRAYFORMULA(IF(LEN(" + teach[0] + ")=0,\"\",ROUND((" + teach.join("+") + ")/" + TEACH.length + ",2)))");

  // Task counts: one formula per row, reading the same row of the responses sheet by number.
  var d = [], e = [];
  for (var r = 2; r <= 101; r++) {
    var row = "INDIRECT(\"'" + resp + "'!\"&ROW()&\":\"&ROW())";
    d.push(["=IF(A" + r + "=\"\",\"\",COUNTIF(" + row + ",\"Done alone\"))"]);
    e.push(["=IF(A" + r + "=\"\",\"\",COUNTIF(" + row + ",\"Tried but could not finish\"))"]);
  }
  sh.getRange(2, 4, d.length, 1).setFormulas(d);
  sh.getRange(2, 5, e.length, 1).setFormulas(e);

  var s = [
    ["Summary", ""],
    ["Teachers", "=COUNTIF(A2:A1000,\"T*\")"],
    ["Average SUS score", "=IFERROR(ROUND(AVERAGE(B2:B),1),\"-\")"],
    ["Lowest SUS score", "=IF(COUNT(B2:B)=0,\"-\",MIN(B2:B))"],
    ["Highest SUS score", "=IF(COUNT(B2:B)=0,\"-\",MAX(B2:B))"],
    ["SUS standard deviation", "=IFERROR(ROUND(STDEV(B2:B),1),\"-\")"],
    ["SUS grade", "=IFERROR(IF(AVERAGE(B2:B)>=80.3,\"A (excellent)\",IF(AVERAGE(B2:B)>=68,\"Above average\",IF(AVERAGE(B2:B)>=51,\"Below average\",\"Poor\"))),\"-\")"],
    ["Average teaching value", "=IFERROR(ROUND(AVERAGE(C2:C),2),\"-\")"],
    ["", ""],
    ["How to read SUS", "68 is average usability; 80.3 or more is excellent (Sauro & Lewis, 2016)."]
  ];
  sh.getRange(1, 7, s.length, 2).setValues(s);
  styleHeader(sh.getRange(1, 7, 1, 2));
  sh.setColumnWidth(7, 200); sh.setColumnWidth(8, 420);
  sh.setFrozenRows(1);
}

function buildItems(ss, resp) {
  // Average for every SUS and teaching item, and how many teachers got each task done.
  var sh = ss.insertSheet("Item results");
  var rows = [["Item", "Average (1-5)"]];
  SUS.forEach(function (t, i) {
    rows.push(["SUS-" + (i + 1) + ": " + t[0], "=IFERROR(ROUND(AVERAGE(" + col(resp, "SUS-" + (i + 1) + ":") + "),2),\"-\")"]);
  });
  TEACH.forEach(function (t, i) {
    rows.push(["Teach-" + (i + 1) + ": " + t[0], "=IFERROR(ROUND(AVERAGE(" + col(resp, "Teach-" + (i + 1) + ":") + "),2),\"-\")"]);
  });
  sh.getRange(1, 1, rows.length, 2).setValues(rows);
  styleHeader(sh.getRange(1, 1, 1, 2));

  var top = rows.length + 2;
  var head = [["Task"].concat(TASK_RESULTS)];
  sh.getRange(top, 1, 1, head[0].length).setValues(head);
  styleHeader(sh.getRange(top, 1, 1, head[0].length));
  var t = TASKS.map(function (task) {
    var c = col(resp, "How did each task go? (Bagaimana setiap tugasan?) [" + task.split(".")[0] + ".");
    return [task].concat(TASK_RESULTS.map(function (res) { return "=IFERROR(COUNTIF(" + c + ",\"" + res + "\"),0)"; }));
  });
  sh.getRange(top + 1, 1, t.length, t[0].length).setValues(t);
  sh.setColumnWidth(1, 560);
  for (var j = 2; j <= 5; j++) sh.setColumnWidth(j, 150);
}

function styleHeader(range) {
  range.setFontWeight("bold").setBackground("#1F3A5F").setFontColor("#FFFFFF").setWrap(true);
}
