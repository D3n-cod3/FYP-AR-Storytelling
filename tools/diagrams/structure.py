"""Class diagram and ERD for the Susuyan system.

The ERD is read straight from the website's database tables (susuyan/models.py), so it always
matches the code. AR_SCENES (Module 7) is drawn dashed because it is planned, not built yet.
Arrows are routed along the gaps between boxes (see grid.py).
"""
import re

from .drawio import BLUE_FILL, BLUE_LINE, FONT, RED_FILL, RED_LINE, Diagram
from .grid import Grid

ROW_H = 22

# ---------------------------------------------------------------- class diagram
CLASSES = {
    "User": (["+int id", "+string role", "+string displayName", "+string username", "+string email",
              "+string passwordHash", "+string avatar", "+string consentStatus", "+string readerLang",
              "+datetime lastActiveAt"],
             ["+setPassword()", "+checkPassword()", "+canBeTracked()"]),
    "Pupil": ([], ["+readStory()", "+collectTerm()", "+answerQuiz()", "+exploreARScene()", "+viewJourney()",
                   "+submitFeedback()", "+answerSUS()"]),
    "Teacher": ([], ["+manageClass()", "+confirmConsent()", "+resetPupilPassword()", "+deletePupilData()",
                     "+createQuiz()", "+assignQuiz()", "+viewDashboard()", "+exportCSV()",
                     "+uploadNarration()", "+reviewFeedback()"]),
    "SchoolClass": (["+int id", "+string name", "+string joinCode"], ["+generateJoinCode()"]),
    "Story": (["+int id", "+string slug", "+string titleEn/Ms/Kd", "+string summary", "+string cover",
               "+int pageCount"], ["+page(number)"]),
    "Page": (["+int id", "+int number", "+string image", "+string textEn", "+string textMs", "+string textKd",
              "+string arScene"], ["+text(lang)"]),
    "Term": (["+int id", "+string word", "+string pronunciation", "+string meaningEn", "+string meaningMs",
              "+string explanation", "+string category", "+string image", "+string audio"], []),
    "CollectedTerm": (["+datetime collectedAt"], []),
    "ReadingProgress": (["+int furthestPage", "+string checkpointsPassed", "+datetime completedAt",
                         "+datetime lastReadAt"], ["+allowedPage()", "+recordPageRead()", "+markPassed()"]),
    "Quiz": (["+int id", "+string kind", "+string title", "+string instructions", "+int afterPage",
              "+bool allowRetake"], ["+gradeAttempt()", "+bestAttempt()"]),
    "Question": (["+int id", "+string type", "+string prompt", "+string explanation"], ["+correctChoice()"]),
    "Choice": (["+int id", "+string text", "+bool isCorrect"], []),
    "QuizAssignment": (["+date dueDate", "+datetime assignedAt"], []),
    "QuizAttempt": (["+int score", "+int maxScore", "+int stars", "+datetime finishedAt"], ["+percent()"]),
    "AttemptAnswer": (["+bool isCorrect"], []),
    "Badge": (["+string slug", "+string name", "+string description", "+string icon"], ["+checkBadges()"]),
    "UserBadge": (["+datetime earnedAt"], []),
    "AudioTrack": (["+string language", "+string filePath", "+datetime uploadedAt"], ["+narrationSource()"]),
    "Feedback": (["+int id", "+string type", "+int rating", "+string message", "+int pageNumber",
                  "+string status", "+string response"], ["+submit()", "+setStatus()"]),
    "SusResponse": (["+string audience", "+string answers", "+float score"], ["+susScore()"]),
    "ARScene": (["+int id", "+string markerImage", "+string modelPath", "+string items"],
                ["+loadScene()", "+selectItem()"]),
    "ReportService": ([], ["+classSummary()", "+chartData()", "+pupilRows()", "+quizReport()", "+toCSV()"]),
}

CLASS_LAYOUT = {
    "Badge": (0, 0), "Feedback": (0, 1), "User": (0, 2), "SusResponse": (0, 3), "ReportService": (0, 4),
    "UserBadge": (1, 0), "Pupil": (1, 1), "SchoolClass": (1, 2), "Teacher": (1, 3), "QuizAssignment": (1, 4),
    "CollectedTerm": (2, 0), "ReadingProgress": (2, 1), "QuizAttempt": (2, 2), "Quiz": (2, 3),
    "Question": (2, 4), "Choice": (2, 5),
    "Term": (3, 0), "Page": (3, 1), "Story": (3, 2), "AttemptAnswer": (3, 3),
    "ARScene": (4, 1), "AudioTrack": (4, 2),
}

# (from, to, label, from-multiplicity, to-multiplicity, kind)
CLASS_LINKS = [
    ("Pupil", "User", "", "", "", "inherit"),
    ("Teacher", "User", "", "", "", "inherit"),
    ("Teacher", "SchoolClass", "teaches", "1", "0..*", "assoc"),
    ("SchoolClass", "Pupil", "has", "1", "0..*", "assoc"),
    ("Story", "Page", "contains", "1", "1..*", "compose"),
    ("Page", "Term", "introduces", "*", "*", "assoc"),
    ("Pupil", "CollectedTerm", "collects", "1", "0..*", "assoc"),
    ("CollectedTerm", "Term", "of", "*", "1", "assoc"),
    ("Pupil", "ReadingProgress", "has", "1", "0..*", "assoc"),
    ("ReadingProgress", "Story", "tracks", "*", "1", "assoc"),
    ("Story", "Quiz", "has checkpoints", "1", "0..*", "assoc"),
    ("Teacher", "Quiz", "creates", "1", "0..*", "assoc"),
    ("Quiz", "Question", "", "1", "1..*", "compose"),
    ("Question", "Choice", "", "1", "2..*", "compose"),
    ("Quiz", "QuizAssignment", "assigned by", "1", "0..*", "assoc"),
    ("QuizAssignment", "SchoolClass", "to", "*", "1", "assoc"),
    ("Pupil", "QuizAttempt", "makes", "1", "0..*", "assoc"),
    ("QuizAttempt", "Quiz", "of", "*", "1", "assoc"),
    ("QuizAttempt", "AttemptAnswer", "", "1", "1..*", "compose"),
    ("Pupil", "UserBadge", "earns", "1", "0..*", "assoc"),
    ("UserBadge", "Badge", "of", "*", "1", "assoc"),
    ("Page", "AudioTrack", "narrated by", "1", "0..3", "assoc"),
    ("Teacher", "AudioTrack", "uploads", "1", "0..*", "assoc"),
    ("User", "Feedback", "submits", "1", "0..*", "assoc"),
    ("User", "SusResponse", "answers", "1", "0..1", "assoc"),
    ("Page", "ARScene", "enhanced by", "1", "0..1", "assoc"),
    ("ReportService", "SchoolClass", "reports on", "", "", "depend"),
]


def _title(name):
    return name + ("\n«planned»" if name == "ARScene" else "") + ("\n«service»" if name == "ReportService" else "")


def _class_height(name):
    attrs, methods = CLASSES[name]
    start = 46 if "\n" in _title(name) else 30
    return start + len(attrs) * ROW_H + 8 + max(len(methods), 1) * ROW_H + 6


def class_diagram():
    d = Diagram("Class Diagram")
    grid = Grid(CLASS_LAYOUT, {n: _class_height(n) for n in CLASSES}, col_w=250)
    ids = {}
    for name, (attrs, methods) in CLASSES.items():
        x, y, w, h = grid.box(name)
        fill, line = (RED_FILL, RED_LINE) if name in ("Pupil", "Teacher", "User") else (BLUE_FILL, BLUE_LINE)
        dashed = "dashed=1;" if name == "ARScene" else ""
        start = 46 if "\n" in _title(name) else 30
        cid = d.vertex(_title(name), f"swimlane;fontStyle=1;align=center;startSize={start};html=0;whiteSpace=wrap;"
                                     f"fillColor={fill};strokeColor={line};{dashed}{FONT}", x, y, w, h)
        yy = start
        for a in attrs:
            d.vertex(a, f"text;align=left;spacingLeft=6;{FONT}", 0, yy, w, ROW_H, parent=cid)
            yy += ROW_H
        d.vertex("", f"line;strokeWidth=1;strokeColor={line};", 0, yy, w, 8, parent=cid)
        yy += 8
        for m in methods:
            d.vertex(m, f"text;align=left;spacingLeft=6;{FONT}", 0, yy, w, ROW_H, parent=cid)
            yy += ROW_H
        ids[name] = cid

    styles = {
        "assoc": "endArrow=open;endFill=0;",
        "compose": "startArrow=diamondThin;startFill=1;startSize=14;endArrow=open;endFill=0;",
        "inherit": "endArrow=block;endFill=0;endSize=14;",
        "depend": "dashed=1;endArrow=open;endFill=0;",
    }
    for a, b, label, ma, mb, kind in CLASS_LINKS:
        port_style, points = grid.route(a, b)
        eid = d.edge(ids[a], ids[b], label,
                     f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;labelBackgroundColor=#ffffff;"
                     f"{port_style}{styles[kind]}{FONT}", points=points)
        # keep multiplicities outside the boxes
        ports = dict(re.findall(r"(exitX|exitY|entryX|entryY)=([0-9.]+);", port_style))
        for text, pos, kx, ky in ((ma, -1, "exitX", "exitY"), (mb, 1, "entryX", "entryY")):
            if not text:
                continue
            x, y = float(ports[kx]), float(ports[ky])
            if y == 1:      # bottom of the box: label just below, beside the line
                d.edge_label(eid, text, pos, dy=18, dx=8, align="left")
            elif y == 0:    # top of the box: label just above, beside the line
                d.edge_label(eid, text, pos, dy=-6, dx=8, align="left")
            else:           # left / right side: label above the line, outside the box
                d.edge_label(eid, text, pos, dy=-6, align="right" if x == 0 else "left")
    return d


# ---------------------------------------------------------------- ERD
ERD_LAYOUT = {
    "badges": (0, 0), "user_badges": (0, 1), "feedback": (0, 2), "sus_responses": (0, 3),
    "terms": (1, 0), "collected_terms": (1, 1), "users": (1, 2), "classes": (1, 3), "quiz_assignments": (1, 4),
    "page_terms": (2, 0), "reading_progress": (2, 1), "quiz_attempts": (2, 2), "quizzes": (2, 3),
    "questions": (2, 4), "choices": (2, 5),
    "pages": (3, 0), "stories": (3, 1), "attempt_answers": (3, 2),
    "audio_tracks": (4, 0), "ar_scenes": (4, 1),
}

VERBS = {
    ("classes", "teacher_id"): "teaches",
    ("users", "class_id"): "belongs to",
    ("pages", "story_id"): "contains",
    ("terms", "story_id"): "introduces",
    ("page_terms", "page_id"): "has",
    ("page_terms", "term_id"): "appears on",
    ("collected_terms", "user_id"): "collects",
    ("collected_terms", "term_id"): "collected as",
    ("reading_progress", "user_id"): "has",
    ("reading_progress", "story_id"): "tracked in",
    ("quizzes", "story_id"): "has checkpoints",
    ("quizzes", "created_by"): "creates",
    ("questions", "quiz_id"): "has",
    ("choices", "question_id"): "has",
    ("quiz_assignments", "quiz_id"): "assigned in",
    ("quiz_assignments", "class_id"): "receives",
    ("quiz_attempts", "quiz_id"): "attempted in",
    ("quiz_attempts", "user_id"): "makes",
    ("attempt_answers", "attempt_id"): "contains",
    ("attempt_answers", "question_id"): "answers",
    ("attempt_answers", "choice_id"): "chosen in",
    ("user_badges", "user_id"): "earns",
    ("user_badges", "badge_id"): "awarded as",
    ("audio_tracks", "page_id"): "narrated by",
    ("audio_tracks", "uploaded_by"): "uploads",
    ("feedback", "user_id"): "submits",
    ("feedback", "story_id"): "reported in",
    ("sus_responses", "user_id"): "answers",
    ("ar_scenes", "page_id"): "enhanced by",
}

TYPE_NAMES = {"INTEGER": "int", "STRING": "string", "TEXT": "string", "DATETIME": "datetime", "DATE": "date",
              "BOOLEAN": "bool", "FLOAT": "float"}


def _tables():
    """Columns of every database table, read from the SQLAlchemy models, plus the planned AR table."""
    from susuyan import models  # noqa: F401  (registers the tables)
    from susuyan.extensions import db

    tables = {}
    for name, table in db.metadata.tables.items():
        cols = []
        for c in table.columns:
            key = "PK" if c.primary_key else ""
            if c.foreign_keys:
                key = "PK, FK" if key else "FK"
            cols.append((TYPE_NAMES.get(type(c.type).__name__.upper(), str(c.type).lower()), c.name, key,
                         [(fk.column.table.name, c.nullable) for fk in c.foreign_keys]))
        tables[name] = cols
    tables["ar_scenes"] = [("int", "ar_scene_id", "PK", []), ("int", "page_id", "FK", [("pages", False)]),
                           ("string", "marker_image", "", []), ("string", "model_path", "", []),
                           ("string", "items", "", []), ("string", "status", "", [])]
    return tables


def erd():
    d = Diagram("ERD")
    tables = _tables()
    grid = Grid(ERD_LAYOUT, {n: 30 + len(cols) * 26 for n, cols in tables.items()}, col_w=290, gap_x=110)
    ids = {}
    for name, cols in tables.items():
        x, y, w, h = grid.box(name)
        dashed = "dashed=1;" if name == "ar_scenes" else ""
        title = name.upper() + ("  «planned»" if name == "ar_scenes" else "")
        tid = d.vertex(title, f"swimlane;fontStyle=1;startSize=30;html=0;whiteSpace=wrap;fillColor=#ffffff;"
                              f"strokeColor=#000000;{dashed}{FONT}", x, y, w, h)
        for i, (ctype, cname, key, _) in enumerate(cols):
            ry = 30 + i * 26
            cell = f"text;align=left;spacingLeft=6;strokeColor=#000000;fillColor=none;{FONT}"
            d.vertex(ctype, cell, 0, ry, 75, 26, parent=tid)
            d.vertex(cname, cell, 75, ry, 155, 26, parent=tid)
            d.vertex(key, cell, 230, ry, 60, 26, parent=tid)
        ids[name] = tid

    for child, cols in tables.items():
        for _, cname, _, fks in cols:
            for parent, nullable in fks:
                start = "ERzeroToOne" if nullable else "ERmandOne"
                port_style, points = grid.route(parent, child)
                d.edge(ids[parent], ids[child], VERBS.get((child, cname), ""),
                       f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;startArrow={start};endArrow=ERzeroToMany;"
                       f"startFill=0;endFill=0;startSize=10;endSize=10;labelBackgroundColor=#ffffff;"
                       f"{port_style}{FONT}", points=points)
    return d
