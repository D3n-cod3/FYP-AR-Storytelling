"""System architecture diagram (Figure 5.1): browser, Vercel and Supabase, with the AR storybook."""
from .drawio import FONT, Diagram

COL_W, GAP, TOP = 300, 130, 70
LAYERS = [
    ("Presentation layer", "Browser on a computer, tablet or phone", "#E8F1FB", [
        ("HTML pages and CSS", "Layouts that adjust to the screen size"),
        ("JavaScript", "Story reader, quiz editor, celebrations"),
        ("Narration player", "Recordings, or the Web Speech API\nfor English and Bahasa Melayu"),
        ("Chart.js", "Charts on the teacher dashboard"),
        ("AR storybook (Module 7)", "MindAR finds the printed card, three.js\ndraws the 3D book. Camera pictures\nstay on the phone"),
    ]),
    ("Application layer", "Flask server (Python) on Vercel", "#FFF6DD", [
        ("Blueprints (one per area)", "auth, classes, stories, encyclopedia,\nquizzes, dashboard, narration,\nfeedback, ar"),
        ("Services", "Quiz scoring, progress, badges, reports,\nSUS scoring. Shared by website and AR"),
        ("Security", "Flask-Login sessions, role checks,\nFlask-WTF (CSRF), Werkzeug\npassword hashing"),
        ("SQLAlchemy models", "19 tables defined once in Python"),
    ]),
    ("Data layer", "Database and content files", "#EAF5EA", [
        ("PostgreSQL on Supabase", "Live database, Singapore region\n(Row Level Security on)"),
        ("Narration recordings", "Kept in the audio_tracks table"),
        ("SQLite", "Local database during development"),
        ("Content JSON files", "Stories in three languages, terms,\ncheckpoint questions and badges,\nloaded by the seed command"),
    ]),
]


def architecture():
    d = Diagram("System Architecture")
    width = 3 * COL_W + 2 * GAP
    d.vertex("System Architecture of Susuyan", "text;align=center;verticalAlign=middle;fontStyle=1;fontSize=22;", 0, 0, width, 50)
    for i, (name, sub, fill, boxes) in enumerate(LAYERS):
        x = i * (COL_W + GAP)
        d.vertex("", f"rounded=1;arcSize=4;fillColor={fill};strokeWidth=2;", x, TOP, COL_W, 470)
        d.vertex(name, "text;align=left;fontStyle=1;fontSize=18;", x + 16, TOP + 10, COL_W - 32, 28)
        d.vertex(sub, f"text;align=left;fontColor=#555555;{FONT}", x + 16, TOP + 38, COL_W - 32, 22)
        y = TOP + 72
        for title, text in boxes:
            lines = text.count("\n") + 1
            h = 34 + lines * 18
            d.vertex("", "rounded=1;arcSize=8;fillColor=#ffffff;strokeWidth=1.5;", x + 14, y, COL_W - 28, h)
            d.vertex(title, f"text;align=left;fontStyle=1;{FONT}", x + 24, y + 4, COL_W - 48, 22)
            d.vertex(text, "text;align=left;verticalAlign=top;fontSize=13;", x + 24, y + 25, COL_W - 48, lines * 18)
            y += h + 12
    arrow = "endArrow=block;startArrow=block;endFill=1;startFill=1;strokeWidth=2;"
    for i, text in enumerate(("HTTPS\n(pages and JSON)", "SQL through\nSQLAlchemy")):
        x = COL_W + i * (COL_W + GAP)
        d.line(x + 8, TOP + 230, x + GAP - 8, TOP + 230, "", arrow)
        d.vertex(text, f"text;align=center;verticalAlign=top;{FONT}", x, TOP + 242, GAP, 44)
    return d
