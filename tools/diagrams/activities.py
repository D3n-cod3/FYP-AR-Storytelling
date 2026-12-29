"""Activity diagrams for the Susuyan system design (one function per diagram).

Lanes: U = the user (Pupil / Teacher), S = System, D = Database. Every node has an explicit
row, at most one node per lane per row, and the flow zig-zags between lanes so arrows run
straight across or down. "Retry" loops go round the left side; a few long arrows use waypoints
in the free strips at the edges of a lane.
"""
from .drawio import Activity

U, S, D = 0, 1, 2


def _gap(a, row):
    """y of the empty strip just above `row` (between row-1 and row)."""
    return a.TOP + row * a.ROW


def _retry(a, src, dst, label="Retry"):
    a.flow(src, dst, label, exit="left", enter="left")


def _left_margin(a, src, dst, label="", x=0.03):
    """Long arrow down the left edge of the user lane, entering dst from the left."""
    xm = a.x_at(U, x)
    a.flow(src, dst, label, exit="left", enter="left",
           points=[(xm, a.y_at(a.pos[src][1])), (xm, a.y_at(a.pos[dst][1]))])


def _right_margin(a, src, dst, lane, label="", x=0.96):
    """Long arrow down the right edge of `lane`, entering dst from the right."""
    xm = a.x_at(lane, x)
    a.flow(src, dst, label, exit="right", enter="right",
           points=[(xm, a.y_at(a.pos[src][1])), (xm, a.y_at(a.pos[dst][1]))])


# ---------------------------------------------------------------- Module 1
def login():
    a = Activity("User Login and Registration", ["Teacher / Pupil", "System", "Database"])
    a.start("s", S, row=0)
    a.decision("q", S, "Login or\nRegister?", row=1)
    a.action("reg", U, "Fill in registration form\n(pupil: class code\n+ agreement)", row=1, w=230)
    a.action("val", S, "Validate details", row=2)
    a.db("chk", D, "Check username,\nemail and join code", row=2)
    a.decision("ok", S, "Details valid?", row=3)
    a.action("err1", U, "View error messages", row=3)
    a.action("create", S, "Create account\n(pupil: waiting for consent)", row=4, w=230)
    a.db("save", D, "Insert new\nuser record", row=4)
    a.action("form", S, "Display login form", row=5)
    a.action("cred", U, "Enter username\nand password", row=6)
    a.action("req", S, "Send login request", row=7)
    a.db("find", D, "Search user\nby username", row=7)
    a.action("ver", S, "Verify password and role", row=8)
    a.decision("valid", S, "Login valid?", row=9)
    a.action("err2", U, "View error message", row=9)
    a.action("act", S, "Record last active time\n(teachers and confirmed\npupils only)", row=10, w=230)
    a.db("upd", D, "Update user record", row=10)
    a.action("redir", S, "Redirect based on role", row=11)
    a.action("home", U, "Access My Journey /\nTeacher Dashboard", row=11)
    a.end("e", U, row=12)

    a.flow("s", "q")
    a.flow("q", "reg", "Register", exit="left", enter="right")
    a.flow("q", "form", "Login", exit="right", enter="right",
           points=[(a.x_at(S, 0.95), a.y_at(1)), (a.x_at(S, 0.95), a.y_at(5))])
    a.flow("reg", "val")
    a.flow("val", "chk")
    a.flow("chk", "ok")
    a.flow("ok", "err1", "No")
    _retry(a, "err1", "reg")
    a.flow("ok", "create", "Yes")
    a.flow("create", "save")
    _right_margin(a, "save", "redir", D, "Logged in")
    a.flow("form", "cred")
    a.flow("cred", "req")
    a.flow("req", "find")
    a.flow("find", "ver")
    a.flow("ver", "valid")
    a.flow("valid", "err2", "No")
    _retry(a, "err2", "cred")
    a.flow("valid", "act", "Yes")
    a.chain("act", "upd", "redir", "home", "e")
    return a


def manage_class():
    a = Activity("Teacher Manages Class and Consent", ["Teacher", "System", "Database"])
    a.start("s", U, row=0)
    a.action("open", U, "Open class page", row=1)
    a.action("req", S, "Request class and pupils", row=1, w=220)
    a.db("get", D, "Retrieve teacher's class\nand pupil list", row=1, w=200)
    a.action("pick", U, "Choose a pupil\nand an action", row=2)
    a.action("show", S, "Display pupils with\nconsent status and join code", row=2, w=240)
    a.decision("q1", S, "Consent form\nreceived?", row=3)
    a.db("c2", D, "Set consent_status\n= confirmed", row=3)
    a.decision("q2", S, "Reset\npassword?", row=4)
    a.db("rp", D, "Save new temporary\npassword hash", row=4)
    a.action("d1", U, "Confirm deletion\n(cannot be undone)", row=5)
    a.action("d3", S, "Delete pupil and all\ntheir learning data", row=5, w=220)
    a.db("d4", D, "Delete progress, terms,\nattempts, badges,\nfeedback, SUS", row=5, w=200)
    a.action("view", U, "View confirmation\n(and new password)", row=6)
    a.action("upd", S, "Display updated\npupil list", row=6)
    a.end("e", U, row=7)

    a.chain("s", "open", "req", "get", "show", "pick", "q1")
    a.flow("q1", "c2", "Yes")
    a.flow("q1", "q2", "No")
    a.flow("q2", "rp", "Yes")
    a.flow("q2", "d1", "No (delete)")
    a.chain("d1", "d3", "d4")
    _right_margin(a, "c2", "upd", D)
    _right_margin(a, "rp", "upd", D)
    a.flow("d4", "upd")
    a.chain("upd", "view", "e")
    return a


# ---------------------------------------------------------------- Module 2
def read_storybook():
    a = Activity("Pupil Reads Interactive Storybook", ["Pupil", "System", "Database"])
    a.start("s", U, row=0)
    a.action("lib", U, "Open storybook library", row=1)
    a.action("req", S, "Request stories and\npupil's progress", row=1)
    a.db("get", D, "Retrieve stories\nand progress", row=1)
    a.action("sel", U, "Select a story", row=2)
    a.action("show", S, "Display story covers\nwith progress bars", row=2)
    a.action("resume", S, "Open the furthest\npage read", row=3)
    a.decision("allowed", S, "Page allowed?\n(checkpoint passed)", row=4)
    a.db("page", D, "Retrieve page text\n(EN/BM/KD), picture\nand cultural terms", row=4, w=200)
    a.action("read", U, "Read and listen;\ntap highlighted terms", row=5)
    a.action("disp", S, "Display page in chosen\nlanguage, highlight terms", row=5, w=230)
    a.decision("consent", S, "Consent\nconfirmed?", row=6)
    a.db("save", D, "Save furthest page and\nunlock page's terms", row=6, w=200)
    a.action("quiz", U, "Answer checkpoint quiz\n(see Quiz activity)", row=7, w=210)
    a.decision("cp", S, "Checkpoint after\nthis page?", row=7)
    a.action("next", U, "Click Next / swipe", row=8)
    a.decision("last", S, "Last page?", row=8)
    a.db("done", D, "Mark story\ncompleted", row=8)
    a.action("view", U, "View completion page", row=9)
    a.action("end_msg", S, "Display \"The End\"\nand any new badges", row=9)
    a.end("e", U, row=10)

    a.chain("s", "lib", "req", "get", "show", "sel", "resume", "allowed")
    a.flow("allowed", "resume", "No: redirect to\ncheckpoint", exit="left", enter="left")
    a.flow("allowed", "page", "Yes")
    a.flow("page", "disp")
    a.flow("disp", "read")
    a.flow("read", "consent")
    a.flow("consent", "save", "Yes")
    a.flow("consent", "cp", "No")
    a.flow("save", "cp")
    a.flow("cp", "quiz", "Yes")
    a.flow("cp", "last", "No")
    a.flow("quiz", "next")
    a.flow("last", "next", "No")
    a.flow("last", "done", "Yes")
    xm = a.x_at(U, 0.03)
    a.flow("next", "page", "Next page", exit="left", enter="top",
           points=[(xm, a.y_at(8)), (xm, _gap(a, 4) - 8), (a.x_at(D, 0.5), _gap(a, 4) - 8)])
    a.flow("done", "end_msg")
    a.chain("end_msg", "view", "e")
    return a


# ---------------------------------------------------------------- Module 7
def read_in_ar():
    a = Activity("Pupil Reads Storybook in AR (Module 7)", ["Pupil", "System / AR Engine", "Database"])
    a.start("s", U, row=0)
    a.action("open", U, "Tap AR on a\nphone or tablet", row=1)
    a.action("check", S, "Check the device and\nask for the camera", row=1)
    a.action("nocam", U, "See that AR needs a\nphone with a camera", row=2)
    a.decision("cam", S, "Phone or tablet,\ncamera allowed?", row=2)
    a.action("point", U, "Point camera at\nthe printed AR card", row=3)
    a.action("start", S, "Start camera and\nimage tracking", row=3)
    a.decision("found", S, "Card\nrecognised?", row=4)
    a.db("list", D, "Retrieve stories\nand progress", row=4)
    a.action("choose", U, "Choose a story", row=5)
    a.action("picker", S, "Show the story picker", row=5)
    a.action("load", S, "Request the story", row=6)
    a.db("story", D, "Retrieve pages, words,\nnarration and progress", row=6, w=200)
    a.action("read", U, "Read and listen, change\nlanguage, tap words", row=7, w=210)
    a.action("book", S, "Show the page in the 3D\nbook on the card", row=7, w=230)
    a.action("next", U, "Tap Next or swipe", row=8)
    a.decision("cp", S, "Checkpoint after\nthis page?", row=8)
    a.action("quiz", U, "Answer the quiz pop-up\n(see Quiz activity)", row=9, w=210)
    a.decision("last", S, "Last page?", row=10)
    a.action("turn", S, "Ask for the next page\n(server checks it is allowed)", row=11, w=250)
    a.db("save", D, "Save page, words\nand badges\n(if consent)", row=11, w=200)
    a.action("exit", U, "Choose another story\nor exit", row=12)
    a.action("endmsg", S, "Show \"The End\"", row=12)
    a.end("e", U, row=13)

    a.chain("s", "open", "check", "cam")
    a.flow("cam", "nocam", "No")
    a.flow("cam", "start", "Yes")
    a.flow("start", "point")
    a.flow("point", "found", exit="bottom", enter="left")
    a.flow("found", "point", "No: keep looking", exit="top", enter="bottom",
           points=[(a.x_at(S, 0.5), _gap(a, 4)), (a.x_at(U, 0.5), _gap(a, 4))])
    a.flow("found", "list", "Yes")
    a.flow("list", "picker", exit="bottom", enter="right")
    a.flow("picker", "choose")
    a.flow("choose", "load", exit="bottom", enter="left")
    a.flow("load", "story")
    a.flow("story", "book", exit="bottom", enter="right")
    a.flow("book", "read")
    a.flow("read", "next")
    a.flow("next", "cp")
    a.flow("cp", "quiz", "Yes", exit="bottom", enter="right")
    a.flow("cp", "last", "No", exit="right", enter="top",
           points=[(a.x_at(S, 0.93), a.y_at(8)), (a.x_at(S, 0.93), _gap(a, 10)), (a.x_at(S, 0.5), _gap(a, 10))])
    a.flow("quiz", "last", exit="bottom", enter="left")
    a.flow("last", "turn", "No")
    a.flow("turn", "save")
    xm = a.x_at(D, 0.95)
    a.flow("save", "book", "Next page", exit="right", enter="top",
           points=[(xm, a.y_at(11)), (xm, _gap(a, 7) - 8), (a.x_at(S, 0.5), _gap(a, 7) - 8)])
    a.flow("last", "endmsg", "Yes", exit="right", enter="right",
           points=[(a.x_at(S, 0.95), a.y_at(10)), (a.x_at(S, 0.95), a.y_at(12))])
    a.flow("endmsg", "exit")
    a.flow("exit", "e")
    xl = a.x_at(U, 0.05)
    a.flow("nocam", "e", exit="left", enter="left", points=[(xl, a.y_at(2)), (xl, a.y_at(13))])
    return a


# ---------------------------------------------------------------- Module 3
def encyclopedia():
    a = Activity("Pupil Explores Cultural Encyclopedia", ["Pupil", "System", "Database"])
    a.start("s", U, row=0)
    a.action("open", U, "Open Words\n(Encyclopedia)", row=1)
    a.action("req", S, "Request terms and\ncollected terms", row=1)
    a.db("get", D, "Retrieve all terms and\npupil's collection", row=1, w=200)
    a.action("filter", U, "Search or filter by\ntype / story (optional)", row=2, w=210)
    a.action("show", S, "Display term cards\n(locked = silhouette)\nand \"x of y\" counter", row=2, w=230)
    a.action("sel", U, "Select a term card", row=3)
    a.decision("unl", S, "Term\nunlocked?", row=4)
    a.db("det", D, "Retrieve meaning,\npronunciation,\nexplanation", row=4)
    a.action("go", U, "Go to the story\nto unlock it", row=5)
    a.action("hint", S, "Show \"Find me in\n<story>\" link", row=5)
    a.action("disp", S, "Display term details\n(EN + BM meanings)", row=6, w=220)
    a.action("listen", U, "Click Listen", row=7)
    a.decision("rec", S, "Recording\navailable?", row=8)
    a.action("play", S, "Play recorded\npronunciation", row=9, dx=-105, w=170)
    a.action("tts", S, "Speak with\ncomputer voice", row=9, dx=105, w=170)
    a.action("hear", U, "Listen and practise", row=10)
    a.end("e", U, row=11)

    a.chain("s", "open", "req", "get", "show", "filter", "sel", "unl")
    a.flow("unl", "det", "Yes")
    a.flow("unl", "hint", "No")
    a.flow("hint", "go")
    _left_margin(a, "go", "e")
    a.flow("det", "disp")
    a.flow("disp", "listen")
    a.flow("listen", "rec")
    a.flow("rec", "play", "Yes", exit="left", enter="top")
    a.flow("rec", "tts", "No", exit="right", enter="top")
    a.flow("play", "hear", exit="bottom", enter="right")
    a.flow("tts", "hear", exit="bottom", enter="right")
    a.flow("hear", "e")
    return a


# ---------------------------------------------------------------- Module 4
def answer_quiz():
    a = Activity("Pupil Answers Quiz and Views Score", ["Pupil", "System", "Database"])
    a.start("s", U, row=0)
    a.action("open", U, "Open checkpoint quiz\nor assigned quiz", row=1, w=210)
    a.decision("done", S, "Already done and\nretakes not allowed?", row=1)
    a.db("q", D, "Retrieve questions\nand choices", row=1)
    a.action("prev", U, "View previous result", row=2)
    a.action("disp", S, "Display questions\n(choices shuffled)", row=3)
    a.action("ans", U, "Choose answers\nand submit", row=4)
    a.action("mark", S, "Mark answers (unanswered\n= wrong), score and stars", row=5, w=240)
    a.decision("consent", S, "Consent\nconfirmed?", row=6)
    a.db("save", D, "Save attempt\nand answers", row=6)
    a.action("badge", S, "Check badge rules\n(see Gamification)", row=7)
    a.db("cp", D, "Checkpoint: mark passed\n(best stars kept)", row=8, w=210)
    a.action("res", S, "Display score, stars,\ncorrect answers and\nexplanations", row=9, w=220)
    a.action("view", U, "Review answers", row=10)
    a.decision("next", U, "Checkpoint\nquiz?", row=11)
    a.action("cont", U, "Continue\nthe story", row=12, dx=-75, w=130)
    a.action("back", U, "Back to\nquizzes", row=12, dx=75, w=130)
    a.end("e", U, row=13)

    a.flow("s", "open")
    a.flow("open", "done")
    a.flow("done", "q", "No")
    a.flow("done", "prev", "Yes", exit="bottom", enter="right")
    a.flow("q", "disp")
    a.flow("disp", "ans")
    a.flow("ans", "mark")
    a.flow("mark", "consent")
    a.flow("consent", "save", "Yes")
    xs = a.x_at(S, 0.06)
    a.flow("consent", "res", "No (nothing\nsaved)", exit="left", enter="left",
           points=[(xs, a.y_at(6)), (xs, a.y_at(9))])
    a.flow("save", "badge")
    a.flow("badge", "cp")
    a.flow("cp", "res")
    a.flow("res", "view", exit="bottom", enter="right")
    a.flow("view", "next")
    a.flow("next", "cont", "Yes", exit="left", enter="top")
    a.flow("next", "back", "No", exit="right", enter="top")
    _left_margin(a, "prev", "e")
    a.flow("cont", "e")
    a.flow("back", "e")
    return a


def create_assign_quiz():
    a = Activity("Teacher Creates and Assigns Quiz", ["Teacher", "System", "Database"])
    a.start("s", U, row=0)
    a.action("open", U, "Open My Quizzes\nand click New quiz", row=1, w=200)
    a.action("ed", S, "Display quiz editor", row=1)
    a.action("write", U, "Enter title and questions\n(multiple choice or\ntrue/false), tick correct\nanswers", row=2, w=220)
    a.action("save", U, "Click Save quiz", row=3)
    a.action("val", S, "Validate quiz", row=4)
    a.action("err", U, "Fix the listed problems", row=5)
    a.decision("ok", S, "≥1 question, 2+ answers,\none correct each?", row=5)
    a.db("store", D, "Save quiz, questions\nand choices", row=5)
    a.action("form", S, "Display assign form\n(teacher's own classes)", row=6, w=220)
    a.action("asg", U, "Choose class, due date\nand whether retakes\nare allowed", row=7, w=210)
    a.action("chk", S, "Check the class belongs\nto this teacher", row=8, w=220)
    a.db("save2", D, "Save quiz\nassignment", row=8)
    a.action("view", U, "View quiz list with\nassignments", row=9)
    a.action("ok2", S, "Display \"Assigned to\n<class>\"", row=9)
    a.end("e", U, row=10)

    a.chain("s", "open", "ed")
    a.flow("ed", "write", exit="bottom", enter="right")
    a.chain("write", "save", "val", "ok")
    a.flow("ok", "err", "No")
    _retry(a, "err", "write", "Edit")
    a.flow("ok", "store", "Yes")
    a.chain("store", "form", "asg", "chk", "save2", "ok2", "view", "e")
    return a


# ---------------------------------------------------------------- Module 5
def earn_badges():
    a = Activity("Pupil Earns Stars and Badges", ["Pupil", "System", "Database"])
    a.start("s", U, row=0)
    a.action("act", U, "Read a page, collect\na word or finish a quiz", row=1, w=210)
    a.decision("consent", S, "Consent\nconfirmed?", row=1)
    a.db("save", D, "Save progress /\nterm / quiz attempt", row=1)
    a.action("banner", U, "See \"Your teacher will\nturn on progress\nsaving soon\"", row=2, w=210)
    a.db("load", D, "Retrieve pages read,\nterms, best attempts,\nbadges", row=2, w=200)
    a.action("rules", S, "Check badge rules: First\nSteps, Story Finisher,\nCulture Explorer, Word\nCollector/Keeper, Sharp\nMind, Quiz Champion", row=3, w=230, h=100)
    a.decision("new", S, "New badge\nearned?", row=4)
    a.db("award", D, "Save user badge", row=4)
    a.action("pop", S, "Show celebration pop-up\n(badge, new words)", row=5, w=220)
    a.action("yay", U, "See badge and\nclick \"Yay!\"", row=6)
    a.action("journey", U, "Open My Journey", row=7)
    a.action("req", S, "Request journey summary", row=7, w=220)
    a.db("sum", D, "Retrieve progress,\nbest stars, terms,\nbadges", row=7)
    a.action("view", U, "View progress and\nhow to earn badges", row=8)
    a.action("disp", S, "Display progress bars,\nstars, word count, earned\nand locked badges", row=8, w=230)
    a.end("e", U, row=9)

    a.chain("s", "act", "consent")
    a.flow("consent", "save", "Yes")
    a.flow("consent", "banner", "No", exit="bottom", enter="right")
    a.flow("save", "load")
    a.flow("load", "rules")
    a.flow("rules", "new")
    a.flow("new", "award", "Yes")
    a.flow("award", "pop")
    a.flow("pop", "yay")
    a.flow("yay", "journey")
    xm = a.x_at(U, 0.03)
    a.flow("new", "journey", "No", exit="left", enter="left",
           points=[(xm, a.y_at(4)), (xm, a.y_at(7))])
    _left_margin(a, "banner", "journey")
    a.chain("journey", "req", "sum", "disp", "view", "e")
    return a


# ---------------------------------------------------------------- Module 6
def dashboard():
    a = Activity("Teacher Views Analytics Dashboard and Reports", ["Teacher", "System", "Database"])
    a.start("s", U, row=0)
    a.action("open", U, "Open Dashboard", row=1)
    a.action("req", S, "Request teacher's classes", row=1, w=220)
    a.db("cls", D, "Retrieve teacher's\nclasses", row=1)
    a.action("make", U, "Create a class first", row=2)
    a.decision("has", S, "Has a class?", row=2)
    a.db("data", D, "Retrieve pupils, progress,\nterms and quiz attempts", row=3, w=220)
    a.action("calc", S, "Calculate summary and\ncharts (consent-confirmed\npupils, best attempts)", row=4, w=240)
    a.action("disp", S, "Display stat cards, 4 charts\nand sortable pupil table", row=5, w=240)
    a.action("view", U, "Review class progress", row=6)
    a.action("opt", U, "Open a pupil or quiz\nreport (optional)", row=7, w=200)
    a.action("rep", S, "Display pupil report or quiz\nreport (hardest questions\nfrom first attempts)", row=8, w=240)
    a.action("dlc", U, "Click Download CSV", row=9)
    a.decision("names", S, "Include\nnames?", row=10)
    a.action("anon", S, "Replace names with\nP01, P02 …", row=11, w=180)
    a.action("dl", U, "Save CSV for report", row=12)
    a.action("csv", S, "Generate CSV file", row=12)
    a.end("e", U, row=13)

    a.chain("s", "open", "req", "cls", "has")
    a.flow("has", "make", "No")
    a.flow("has", "data", "Yes")
    a.chain("data", "calc", "disp", "view", "opt", "rep")
    a.flow("rep", "dlc", exit="bottom", enter="right")
    a.flow("dlc", "names")
    a.flow("names", "anon", "No (default)")
    xs = a.x_at(S, 0.9)
    a.flow("names", "csv", "Yes", exit="right", enter="right", points=[(xs, a.y_at(10)), (xs, a.y_at(12))])
    a.flow("anon", "csv")
    a.chain("csv", "dl", "e")
    _left_margin(a, "make", "e")
    return a


# ---------------------------------------------------------------- Module 8
def narration():
    a = Activity("Pupil Listens to Multilingual Narration", ["Pupil", "System", "Database"])
    a.start("s", U, row=0)
    a.action("lang", U, "Choose language\n(EN / BM / KD)", row=1)
    a.action("save", S, "Remember language\nfor this pupil", row=1)
    a.db("pref", D, "Save reading\nlanguage", row=1)
    a.action("play", U, "Click Play narration", row=2)
    a.action("look", S, "Look up recording for\nthis page + language", row=3, w=220)
    a.db("track", D, "Retrieve audio track\n(if any)", row=3)
    a.decision("rec", S, "Recording\nuploaded?", row=4)
    a.action("none", U, "See \"KD recording\nnot available yet\"", row=5)
    a.decision("lang2", S, "English or\nBahasa Melayu?", row=5, dx=-100)
    a.action("audio", S, "Play recorded\naudio", row=5, dx=100, w=140)
    a.action("novoice", U, "See \"voice not\navailable on device\"", row=6, w=200)
    a.decision("voice", S, "Voice available\non device?", row=6, dx=-100)
    a.action("tts", S, "Speak page with\ncomputer voice", row=7, dx=-100, w=170)
    a.action("listen", U, "Listen to the page", row=8)
    a.decision("auto", U, "Auto-play\nturned on?", row=9)
    a.action("next", S, "Go to next page (or\ncheckpoint) and continue", row=10, w=220)
    a.end("e", U, row=11)

    a.chain("s", "lang", "save", "pref")
    a.flow("save", "play", exit="bottom", enter="right")
    a.chain("play", "look", "track", "rec")
    a.flow("rec", "lang2", "No", exit="left", enter="top")
    a.flow("rec", "audio", "Yes", exit="right", enter="top")
    a.flow("lang2", "none", "No (KD)")
    a.flow("lang2", "voice", "Yes")
    a.flow("voice", "novoice", "No")
    a.flow("voice", "tts", "Yes")
    a.flow("tts", "listen", exit="left", enter="top",
           points=[(a.x_at(U, 0.5), a.y_at(7))])
    a.flow("audio", "listen", exit="bottom", enter="right")
    a.flow("listen", "auto")
    a.flow("auto", "next", "Yes", exit="right", enter="top")
    a.flow("auto", "e", "No")
    xs = a.x_at(S, 0.97)
    a.flow("next", "play", "", exit="right", enter="right",
           points=[(xs, a.y_at(10)), (xs, a.y_at(2))])
    _left_margin(a, "none", "e")
    _left_margin(a, "novoice", "e")
    return a


def upload_narration():
    a = Activity("Teacher Uploads Narration Recording", ["Teacher", "System", "Database"])
    a.start("s", U, row=0)
    a.action("open", U, "Open Narration page", row=1)
    a.action("req", S, "Request pages and\nexisting recordings", row=1)
    a.db("get", D, "Retrieve pages and\naudio tracks", row=1)
    a.action("pick", U, "Choose page, language\nand audio file", row=2, w=200)
    a.action("disp", S, "Display table:\nstory × page × language", row=2, w=220)
    a.action("up", U, "Click Upload / Replace", row=3)
    a.decision("ok", S, "MP3/M4A/OGG/WAV\nand ≤ 10 MB?", row=4)
    a.action("err", U, "View \"choose an\naudio file\" message", row=4)
    a.decision("old", S, "Recording\nalready exists?", row=5)
    a.db("del", D, "Delete old\nrecording", row=5)
    a.action("store", S, "Name the recording\n<story>-p<n>-<lang>", row=6, w=200)
    a.db("rec", D, "Save audio and\nits details", row=7)
    a.action("done", S, "Display success message\nand audio player", row=8, w=220)
    a.action("check", U, "Play back to check", row=9)
    a.end("e", U, row=10)

    a.chain("s", "open", "req", "get", "disp", "pick", "up")
    a.flow("up", "ok", exit="right", enter="top", points=[(a.x_at(S, 0.5), a.y_at(3))])
    a.flow("ok", "err", "No")
    _retry(a, "err", "pick")
    a.flow("ok", "old", "Yes")
    a.flow("old", "del", "Yes")
    a.flow("old", "store", "No")
    a.flow("del", "store")
    a.chain("store", "rec", "done", "check", "e")
    return a


# ---------------------------------------------------------------- Module 9
def feedback():
    a = Activity("Feedback Submission and Teacher Review", ["Pupil / Teacher", "System", "Database"])
    a.start("s", U, row=0)
    a.action("open", U, "Open Feedback, or click\n\"Report a problem with\nthis page\"", row=1, w=220)
    a.action("form", S, "Display form (story and\npage attached if any)", row=1, w=220)
    a.action("fill", U, "Choose type, pick a face\nrating, write message", row=2, w=220)
    a.action("send", U, "Click Send", row=3)
    a.decision("val", S, "Type and face chosen,\nmessage ≤ 500 letters?", row=4)
    a.action("err", U, "Fix the listed problems", row=5)
    a.decision("store", S, "Teacher or\nconsent confirmed?", row=5)
    a.db("save", D, "Save feedback\n(status = new)", row=5)
    a.action("thanks", S, "Display \"Thank you!\"", row=6)
    a.action("ty", U, "View thank-you page", row=7)
    a.action("rev", U, "Teacher opens\nFeedback review", row=8)
    a.action("req", S, "Request feedback\n(filter by type / status)", row=8, w=220)
    a.db("list", D, "Retrieve all\nfeedback", row=8)
    a.action("set", U, "Set status (new /\nreviewed / resolved)\nand add a note", row=9)
    a.action("disp", S, "Display feedback list", row=9)
    a.action("upd", S, "Update feedback", row=10)
    a.db("db_upd", D, "Save status\nand response", row=10)
    a.action("view", U, "View updated list", row=11)
    a.action("show", S, "Display updated list", row=11)
    a.end("e", U, row=12)

    a.chain("s", "open", "form")
    a.flow("form", "fill", exit="bottom", enter="right")
    a.flow("fill", "send")
    a.flow("send", "val", exit="right", enter="top", points=[(a.x_at(S, 0.5), a.y_at(3))])
    a.flow("val", "err", "No")
    _retry(a, "err", "fill", "Edit")
    a.flow("val", "store", "Yes")
    a.flow("store", "save", "Yes")
    a.flow("store", "thanks", "No (not saved)")
    a.flow("save", "thanks")
    a.chain("thanks", "ty", "rev", "req", "list", "disp", "set", "upd", "db_upd", "show", "view", "e")
    return a


def sus_questionnaire():
    a = Activity("User Completes SUS Questionnaire", ["Pupil / Teacher", "System", "Database"])
    a.start("s", U, row=0)
    a.action("open", U, "Open \"10 quick\nquestions\" (SUS)", row=1)
    a.decision("role", S, "User role?", row=1)
    a.action("kid", S, "Child-friendly wording\nwith faces", row=2, dx=-105, w=180)
    a.action("std", S, "Standard SUS (Strongly\ndisagree … agree)", row=2, dx=105, w=180)
    a.action("ans", U, "Answer all 10\nstatements and send", row=3)
    a.decision("all", S, "All 10\nanswered?", row=4)
    a.action("warn", U, "See \"Please answer\nall 10 questions\"", row=5)
    a.action("calc", S, "SUS score = ((odd − 1) +\n(5 − even)) × 2.5", row=5, w=240)
    a.decision("store", S, "Teacher or\nconsent confirmed?", row=6)
    a.db("save", D, "Replace previous\nresponse, save new", row=6)
    a.action("ty", U, "View \"Thank you!\"", row=7)
    a.action("res", U, "Teacher opens\nSUS results", row=8)
    a.action("req", S, "Request results", row=8)
    a.db("all_r", D, "Retrieve all\nSUS responses", row=8)
    a.action("dl", U, "Download CSV\n(R01, R02 …)", row=9)
    a.action("avg", S, "Average score and per-item\naverages, pupils and\nteachers separately", row=9, w=240)
    a.end("e", U, row=10)

    a.chain("s", "open", "role")
    a.flow("role", "kid", "Pupil", exit="bottom", enter="top",
           points=[(a.x_at(S, 0.5), _gap(a, 2) - 4), (a.x_at(S, 0.2375), _gap(a, 2) - 4)])
    a.flow("role", "std", "Teacher", exit="right", enter="top")
    a.flow("kid", "ans", exit="bottom", enter="right")
    a.flow("std", "ans", exit="bottom", enter="right")
    a.flow("ans", "all", exit="bottom", enter="top",
           points=[(a.x_at(U, 0.5), _gap(a, 4)), (a.x_at(S, 0.5), _gap(a, 4))])
    a.flow("all", "warn", "No")
    _retry(a, "warn", "ans")
    a.flow("all", "calc", "Yes")
    a.flow("calc", "store")
    a.flow("store", "save", "Yes")
    a.flow("store", "ty", "No (not saved)")
    a.flow("save", "ty", exit="bottom", enter="right")
    a.chain("ty", "res", "req", "all_r", "avg", "dl", "e")
    return a


ALL = {
    "01 User Login and Registration": login,
    "02 Teacher Manages Class and Consent": manage_class,
    "03 Pupil Reads Interactive Storybook": read_storybook,
    "04 Pupil Reads Storybook in AR": read_in_ar,
    "05 Pupil Explores Cultural Encyclopedia": encyclopedia,
    "06 Pupil Answers Quiz and Views Score": answer_quiz,
    "07 Teacher Creates and Assigns Quiz": create_assign_quiz,
    "08 Pupil Earns Stars and Badges": earn_badges,
    "09 Teacher Views Analytics Dashboard": dashboard,
    "10 Pupil Listens to Multilingual Narration": narration,
    "11 Teacher Uploads Narration Recording": upload_narration,
    "12 Feedback Submission and Teacher Review": feedback,
    "13 User Completes SUS Questionnaire": sus_questionnaire,
}
