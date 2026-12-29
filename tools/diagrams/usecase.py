"""Use case diagram for the Susuyan system.

Actors: Pupil and Teacher, both specialisations of a general User actor. Use cases that both
can do are linked to User (bottom row), with their pupil sub-cases in the row just above.
The Teacher's own use cases sit on an arc around the actor so every line runs straight out
without crossing another oval.
"""
import math

from .drawio import FONT, Diagram

W, H = 200, 62
SW = 172                                  # narrower ovals for the two bottom rows
C1, C2 = 245, 465                         # column centres: pupil use cases, pupil sub-cases
BOTTOM_X = [230, 415, 600, 785, 970]
TEACHER_AT = (1200, 560)
ARC_R = 420

CASES = {
    # pupil direct (column 1) and their sub-cases (column 2)
    "journey": ("View stars, badges\nand progress", C1, 640),
    "ar": ("Read storybook\nin AR", C1, 810),
    "quiz": ("Answer assigned\nquiz", C1, 990),
    "scan": ("Scan printed\nAR card", C2, 810),
    "score": ("View score and\ncorrect answers", C2, 990),
    # pupil sub-cases of the shared use cases (row above them)
    "join": ("Join class with\nclass code", BOTTOM_X[0], 1170),
    "cp": ("Answer checkpoint\nquiz", BOTTOM_X[1], 1170),
    "collect": ("Unlock and collect\ncultural terms", BOTTOM_X[2], 1170),
    "narr": ("Listen to narration\n(EN / BM / KD)", BOTTOM_X[3], 1170),
    "pron": ("Listen to\npronunciation", BOTTOM_X[4], 1170),
    # shared, linked to the general User actor
    "login": ("Register, log in\nand manage profile", BOTTOM_X[0], 1290),
    "fb": ("Submit feedback /\nreport a problem", BOTTOM_X[1], 1290),
    "read": ("Read interactive\nstorybook", BOTTOM_X[2], 1290),
    "sus": ("Answer SUS\nquestionnaire", BOTTOM_X[3], 1290),
    "ency": ("Browse cultural\nencyclopedia", BOTTOM_X[4], 1290),
}

TEACHER_ARC = [  # top to bottom
    ("class", "Manage class and\njoin code"),
    ("mkquiz", "Create and edit\nquizzes"),
    ("assign", "Assign quiz\nto class"),
    ("dash", "View analytics\ndashboard"),
    ("upload", "Upload narration\nrecordings"),
    ("review", "Review feedback"),
    ("susres", "View SUS results"),
    ("arcard", "Print AR card"),
]
for _i, (_key, _label) in enumerate(TEACHER_ARC):
    _angle = math.radians(-45 + _i * 14)
    CASES[_key] = (_label, TEACHER_AT[0] - ARC_R * math.cos(_angle), TEACHER_AT[1] + ARC_R * math.sin(_angle))
_cx, _cy = CASES["class"][1:]
CASES["consent"] = ("Confirm parental\nconsent", _cx - 280, _cy - 85)
CASES["reset"] = ("Reset pupil\npassword", _cx - 280, _cy)
CASES["delete"] = ("Delete pupil or\nclass data", _cx - 280, _cy + 85)
_cx, _cy = CASES["dash"][1:]
CASES["reports"] = ("View pupil and\nquiz reports", _cx - 280, _cy - 45)
CASES["csv"] = ("Export CSV report\n(anonymised)", _cx - 280, _cy + 45)

BOTTOM_ROWS = {"join", "cp", "collect", "narr", "pron", "login", "fb", "read", "sus", "ency"}
PUPIL_DIRECT = ["ar", "quiz", "journey"]
TEACHER_DIRECT = [key for key, _ in TEACHER_ARC]
USER_DIRECT = ["login", "read", "ency", "fb", "sus"]
INCLUDES = [("login", "join"), ("read", "cp"), ("read", "collect"), ("ar", "scan"),
            ("cp", "score"), ("quiz", "score")]
EXTENDS = [("narr", "read"), ("pron", "ency"), ("consent", "class"), ("reset", "class"),
           ("delete", "class"), ("reports", "dash"), ("csv", "dash")]


def use_case():
    d = Diagram("Use Case Diagram")
    d.vertex("Susuyan: Educational Support Web-Based Storytelling System\nwith embedded Augmented Reality",
             "text;align=center;verticalAlign=middle;whiteSpace=wrap;fontSize=22;", 220, 0, 800, 70)
    d.vertex("", "rounded=0;whiteSpace=wrap;fillColor=none;strokeColor=#666666;", 130, 80, 990, 1260)

    uc = {}
    for key, (label, cx, cy) in CASES.items():
        w = SW if key in BOTTOM_ROWS else W
        uc[key] = d.vertex(label, f"ellipse;whiteSpace=wrap;{FONT}", cx - w / 2, cy - H / 2, w, H)

    actor = f"shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;{FONT}"
    pupil = d.vertex("Pupil", actor, 40, 770, 40, 80)
    teacher = d.vertex("Teacher", actor, TEACHER_AT[0] - 20, TEACHER_AT[1] - 40, 40, 80)
    user = d.vertex("User", actor, 600, 1390, 40, 80)

    assoc = "endArrow=none;html=1;"
    for key in PUPIL_DIRECT:
        d.edge(pupil, uc[key], "", assoc)
    for key in TEACHER_DIRECT:
        d.edge(teacher, uc[key], "", assoc)
    for key in USER_DIRECT:
        d.edge(user, uc[key], "", assoc)

    # Pupil and Teacher are kinds of User (generalisation), routed outside the system box.
    general = "endArrow=block;endFill=0;endSize=14;edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;"
    d.edge(pupil, user, "", general + "exitX=0.5;exitY=1;entryX=0;entryY=0.5;", points=[(60, 1430)])
    d.edge(teacher, user, "", general + "exitX=0.5;exitY=1;entryX=1;entryY=0.5;", points=[(TEACHER_AT[0], 1430)])

    dep = f"dashed=1;endArrow=open;endFill=0;labelBackgroundColor=#ffffff;{FONT}"
    for base, part in INCLUDES:
        d.edge(uc[base], uc[part], "«include»", dep)
    for ext, base in EXTENDS:
        d.edge(uc[ext], uc[base], "«extend»", dep)
    return d
