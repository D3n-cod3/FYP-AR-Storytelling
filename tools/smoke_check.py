"""End-to-end check of modules 1-9 against the REAL database (Supabase when .env is set).

It behaves like a teacher and a pupil using the website (CSRF protection on), using a throwaway
pupil and quiz, and deletes everything it created at the end. Use it before a demo:

    python tools/smoke_check.py

Demo accounts used: teacher "cikgu" (class 4 Bestari, join code DEMO42).
"""
import io
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from susuyan import create_app  # noqa: E402
from susuyan.extensions import db  # noqa: E402
from susuyan.models import (  # noqa: E402
    AudioTrack, CollectedTerm, Feedback, Page, Quiz, QuizAttempt, ReadingProgress, SchoolClass, Story,
    SusResponse, User, UserBadge,
)

TEACHER = ("cikgu", "cikgu1234")
JOIN_CODE = "DEMO42"
PUPIL_PASSWORD = "check12345"

results = []


def check(module, what, ok, detail=""):
    results.append((module, what, bool(ok), detail))
    mark = "PASS" if ok else "FAIL"
    print(f"  [{mark}] {module:<10} {what}{'  -- ' + detail if detail and not ok else ''}")
    return ok


def token(client, url="/login"):
    html = client.get(url).get_data(as_text=True)
    m = re.search(r'name="csrf_token" (?:type="hidden" )?value="([^"]+)"', html) or \
        re.search(r'<meta name="csrf-token" content="([^"]+)"', html)
    return m.group(1)


def login(client, username, password):
    return client.post("/login", data={"username": username, "password": password, "csrf_token": token(client)})


def post(client, url, data=None, page="/", **kw):
    data = dict(data or {})
    data["csrf_token"] = token(client, page)
    return client.post(url, data=data, **kw)


def main():
    app = create_app()
    with app.app_context():
        engine = db.engine.url
        print(f"Database: {engine.drivername} @ {engine.host or engine.database}\n")
        demo_class = SchoolClass.query.filter_by(join_code=JOIN_CODE).one()
        class_id = demo_class.id

    username = f"check{random.randint(1000, 9999)}"
    teacher, pupil = app.test_client(), app.test_client()
    quiz_id = pupil_id = None
    try:
        # ------------------------------------------------------------ Module 1
        print("Module 1: accounts, roles, classes and consent")
        r = post(pupil, "/register/pupil", {
            "display_name": "Check Pupil", "username": username, "password": PUPIL_PASSWORD,
            "confirm": PUPIL_PASSWORD, "join_code": " demo 42 ", "assent": "y"}, page="/register/pupil")
        check("Module 1", "pupil signs up with class code (typed with spaces)", r.status_code == 302, r.status_code)
        with app.app_context():
            p = User.query.filter_by(username=username).one()
            pupil_id = p.id
            check("Module 1", "new pupil starts as 'waiting for consent'", p.consent_status == "pending" and p.class_id == class_id)
        r = pupil.get("/stories/huminodun/1")
        with app.app_context():
            check("Module 1", "nothing saved before consent", ReadingProgress.query.filter_by(user_id=pupil_id).count() == 0)
        check("Module 1", "pupil cannot open teacher pages", pupil.get("/classes").status_code == 403)
        check("Module 1", "wrong teacher password is refused",
              b"Wrong username or password" in login(app.test_client(), TEACHER[0], "nope").data)
        r = login(teacher, *TEACHER)
        check("Module 1", "teacher logs in", r.status_code == 302 and "/teacher" in r.headers["Location"])
        check("Module 1", "teacher sees the pupil on the class page", username.encode() in teacher.get(f"/classes/{class_id}").data)
        post(teacher, f"/classes/{class_id}/pupils/{pupil_id}/consent", page=f"/classes/{class_id}")
        with app.app_context():
            check("Module 1", "teacher confirms consent", db.session.get(User, pupil_id).consent_status == "confirmed")
        post(pupil, "/profile", {"display_name": "Check Pupil", "avatar": "a3"}, page="/profile")
        with app.app_context():
            check("Module 1", "pupil changes profile picture", db.session.get(User, pupil_id).avatar == "a3")

        # ------------------------------------------------------------ Module 2
        print("Module 2: storybook reader")
        check("Module 2", "library lists both stories",
              all(t in pupil.get("/stories").data for t in (b"Huminodun", b"Kinabalu")))
        for n in (1, 2, 3):
            r = pupil.get(f"/stories/huminodun/{n}")
        check("Module 2", "reads pages 1-3", r.status_code == 200 and b"Quiz time" in r.data)
        with app.app_context():
            story = Story.query.filter_by(slug="huminodun").one()
            prog = db.session.get(ReadingProgress, (pupil_id, story.id))
            check("Module 2", "progress saved to page 3", prog and prog.furthest_page == 3)
        r = pupil.get("/stories/huminodun/4")
        check("Module 2", "page 4 locked until the checkpoint is answered",
              r.status_code == 302 and r.headers["Location"].endswith("/stories/huminodun/3/checkpoint"))
        check("Module 2", "page out of range gives 'not found'", pupil.get("/stories/huminodun/99").status_code == 404)
        r = pupil.post("/api/reader-lang", json={"lang": "ms"},
                       headers={"X-CSRFToken": token(pupil, "/stories/huminodun/1")})
        check("Module 2", "language switch to Bahasa Melayu", b"Pada zaman dahulu" in pupil.get("/stories/huminodun/1").data)
        pupil.post("/api/reader-lang", json={"lang": "en"}, headers={"X-CSRFToken": token(pupil, "/stories/huminodun/1")})

        # ------------------------------------------------------------ Module 3
        print("Module 3: cultural encyclopedia")
        with app.app_context():
            words = CollectedTerm.query.filter_by(user_id=pupil_id).count()
        check("Module 3", "words on pages read are collected (Kinoingan, Suminundu)", words == 2, words)
        r = pupil.get("/encyclopedia")
        check("Module 3", "encyclopedia shows collected and locked words",
              b"Kinoingan" in r.data and b"Find me in" in r.data and b"collected 2 of 18" in r.data)
        check("Module 3", "locked word detail is hidden", pupil.get("/encyclopedia/tapai").status_code == 302)
        r = pupil.post("/api/terms/tapai/collect", headers={"X-CSRFToken": token(pupil, "/stories/huminodun/1")})
        check("Module 3", "tapping a word collects it", r.get_json() == {"new": True})
        check("Module 3", "word detail page with meaning", b"fermented rice" in pupil.get("/encyclopedia/tapai").data)

        # ------------------------------------------------------------ Module 4
        print("Module 4: checkpoint and teacher quizzes")
        with app.app_context():
            cp = Quiz.query.filter_by(kind="checkpoint", story_id=story.id, after_page=3).one()
            right = {f"q{q.id}": str(q.correct_choice().id) for q in cp.questions}
        r = post(pupil, "/stories/huminodun/3/checkpoint", right, page="/stories/huminodun/3/checkpoint")
        check("Module 4", "checkpoint marked with 3 stars and explanations",
              b'aria-label="3 stars"' in r.data and b"daughter of Kinoingan" in r.data)
        check("Module 4", "page 4 unlocks after the checkpoint", pupil.get("/stories/huminodun/4").status_code == 200)
        quiz_form = {
            "title": "Smoke check quiz", "instructions": "Automatic check",
            "questions-0-type": "mcq", "questions-0-prompt": "What is tapai?", "questions-0-explanation": "Rice drink.",
            "questions-0-choice-0": "A rice drink", "questions-0-choice-1": "A dance", "questions-0-correct": "0",
            "questions-1-type": "truefalse", "questions-1-prompt": "Kaamatan is a harvest festival.",
            "questions-1-correct": "true",
        }
        r = post(teacher, "/teach/quizzes/new", quiz_form, page="/teach/quizzes/new")
        with app.app_context():
            q = Quiz.query.filter_by(kind="teacher", title="Smoke check quiz").order_by(Quiz.id.desc()).first()
            quiz_id = q.id if q else None
        check("Module 4", "teacher creates a quiz", quiz_id is not None)
        post(teacher, f"/teach/quizzes/{quiz_id}/assign", {"class_id": str(class_id), "due_date": "", "allow_retake": "y"},
             page=f"/teach/quizzes/{quiz_id}/assign")
        check("Module 4", "pupil sees the assigned quiz", b"Smoke check quiz" in pupil.get("/quizzes").data)
        with app.app_context():
            q = db.session.get(Quiz, quiz_id)
            answers = {f"q{x.id}": str(x.correct_choice().id) for x in q.questions}
        r = post(pupil, f"/quizzes/{quiz_id}", answers, page=f"/quizzes/{quiz_id}", follow_redirects=True)
        check("Module 4", "pupil takes the quiz and sees 2 out of 2", b"2 out of 2" in r.data)

        # ------------------------------------------------------------ Module 5
        print("Module 5: progress, stars and badges")
        with app.app_context():
            badges = {ub.badge.slug for ub in UserBadge.query.filter_by(user_id=pupil_id)}
        check("Module 5", "badges awarded (First Steps, Sharp Mind, Quiz Champion)",
              {"first-steps", "sharp-mind", "quiz-champion"} <= badges, sorted(badges))
        r = pupil.get("/home")
        check("Module 5", "My Journey shows stars, words and badges",
              b"Hello, Check Pupil" in r.data and b"3 of 18" in r.data and b"Quiz Champion" in r.data)

        # ------------------------------------------------------------ Module 6
        print("Module 6: teacher dashboard and reports")
        r = teacher.get(f"/dashboard/{class_id}")
        check("Module 6", "dashboard with charts and the new pupil",
              r.status_code == 200 and b'id="chart-data"' in r.data and b"Check Pupil" in r.data)
        check("Module 6", "individual pupil report", b"Smoke check quiz" in teacher.get(f"/dashboard/{class_id}/pupil/{pupil_id}").data)
        check("Module 6", "quiz report", b"Hardest questions" in teacher.get(f"/dashboard/{class_id}/quiz/{quiz_id}").data)
        r = teacher.get(f"/dashboard/{class_id}/export/pupils.csv")
        check("Module 6", "CSV export hides names by default",
              r.mimetype == "text/csv" and b"Check Pupil" not in r.data and b"P0" in r.data)
        check("Module 6", "pupil cannot open the dashboard", pupil.get(f"/dashboard/{class_id}").status_code == 403)

        # ------------------------------------------------------------ Module 7
        print("Module 7: AR storybook (the parts the server does; the camera needs a real phone)")
        check("Module 7", "AR page opens", pupil.get("/ar").status_code == 200)
        ar_token = token(pupil, "/ar")

        def ar_post(url, body=None):
            return pupil.post(url, json=body or {}, headers={"X-CSRFToken": ar_token})

        stories = pupil.get("/api/ar/stories").get_json()["stories"]
        check("Module 7", "AR bookshelf lists both stories", {"huminodun", "kinabalu"} <= {s["slug"] for s in stories})
        ar_story = pupil.get("/api/ar/stories/kinabalu").get_json()
        check("Module 7", "AR story opens at page 1 with pictures, text and narration",
              ar_story["start_page"] == 1 and ar_story["pages"][0]["image"] and ar_story["pages"][0]["narration"]["en"]["type"])
        first_cp = min(p["number"] for p in ar_story["pages"] if p["checkpoint"])
        reads = [ar_post(f"/api/ar/stories/kinabalu/pages/{n}/read").status_code for n in range(1, first_cp + 1)]
        check("Module 7", f"AR reads pages 1-{first_cp}", all(code == 200 for code in reads), reads)
        r = ar_post(f"/api/ar/stories/kinabalu/pages/{first_cp + 1}/read")
        check("Module 7", "AR can't skip past an unanswered checkpoint",
              r.status_code == 409 and r.get_json().get("checkpoint") == first_cp, r.status_code)
        questions = pupil.get(f"/api/ar/stories/kinabalu/checkpoints/{first_cp}").get_json()["questions"]
        with app.app_context():
            quiz = Quiz.query.join(Story).filter(Story.slug == "kinabalu", Quiz.kind == "checkpoint",
                                                 Quiz.after_page == first_cp).one()
            answers = {str(q.id): q.correct_choice().id for q in quiz.questions}
        result = ar_post(f"/api/ar/stories/kinabalu/checkpoints/{first_cp}", {"answers": answers}).get_json()
        check("Module 7", "AR checkpoint quiz marked with 3 stars",
              len(questions) == len(answers) and result["stars"] == 3 and all(x["correct"] for x in result["results"]))
        check("Module 7", "next page opens after the AR quiz",
              ar_post(f"/api/ar/stories/kinabalu/pages/{first_cp + 1}/read").status_code == 200)
        with app.app_context():
            prog = db.session.get(ReadingProgress, (pupil_id, Story.query.filter_by(slug="kinabalu").one().id))
            check("Module 7", "AR reading saved in the same progress as the website",
                  prog and prog.furthest_page == first_cp + 1 and prog.passed(first_cp))

        # ------------------------------------------------------------ Module 8
        print("Module 8: multilingual narration")
        check("Module 8", "reader offers the computer voice in English",
              b'"type": "tts"' in pupil.get("/stories/huminodun/1").data)
        with app.app_context():
            page2 = Page.query.filter_by(story_id=story.id, number=2).one()
            page2_id = page2.id
            had_kd = AudioTrack.query.filter_by(page_id=page2_id, language="kd").first() is not None
        if had_kd:
            check("Module 8", "teacher upload (skipped: a real KD recording already exists for page 2)", True)
        else:
            r = teacher.post(f"/narration/{page2_id}/kd", data={
                "csrf_token": token(teacher, "/narration"), "file": (io.BytesIO(b"ID3 smoke"), "check.mp3")},
                content_type="multipart/form-data")
            pupil.post("/api/reader-lang", json={"lang": "kd"}, headers={"X-CSRFToken": token(pupil, "/stories/huminodun/1")})
            r = pupil.get("/stories/huminodun/2")
            check("Module 8", "teacher uploads a KadazanDusun recording; reader plays it",
                  b'"type": "audio"' in r.data and b"huminodun-p2-kd" in r.data)
            check("Module 8", "uploaded recording is served", pupil.get("/audio/huminodun-p2-kd.mp3").status_code == 200)
            pupil.post("/api/reader-lang", json={"lang": "en"}, headers={"X-CSRFToken": token(pupil, "/stories/huminodun/1")})
            post(teacher, f"/narration/{page2_id}/kd/delete", page="/narration")
            with app.app_context():
                check("Module 8", "teacher removes the recording",
                      AudioTrack.query.filter_by(page_id=page2_id, language="kd").count() == 0)

        # ------------------------------------------------------------ Module 9
        print("Module 9: feedback, problem reports and SUS")
        r = post(pupil, "/feedback/new?story=huminodun&page=2",
                 {"type": "content", "rating": "4", "message": "Automatic check"}, page="/feedback/new")
        with app.app_context():
            fb = Feedback.query.filter_by(user_id=pupil_id).one_or_none()
            fb_id = fb.id if fb else None
            check("Module 9", "pupil reports a problem with a page", fb and fb.page_number == 2)
        check("Module 9", "teacher sees it in Feedback review", b"Automatic check" in teacher.get("/feedback/review").data)
        post(teacher, f"/feedback/{fb_id}/status", {"status": "resolved", "response": "Checked"}, page="/feedback/review")
        with app.app_context():
            check("Module 9", "teacher marks it resolved", db.session.get(Feedback, fb_id).status == "resolved")
        post(pupil, "/sus", {f"item{i}": ("5" if i % 2 else "1") for i in range(1, 11)}, page="/sus")
        with app.app_context():
            sus = SusResponse.query.filter_by(user_id=pupil_id).one_or_none()
            check("Module 9", "pupil answers the child-friendly SUS (score 100)", sus and sus.score == 100.0)
        check("Module 9", "teacher sees SUS results", b"System Usability Scale results" in teacher.get("/sus/results").data)

    finally:
        # ------------------------------------------------------------ clean up
        print("Clean-up")
        if quiz_id:
            post(teacher, f"/teach/quizzes/{quiz_id}/delete", page="/teach/quizzes")
        if pupil_id:
            post(teacher, f"/classes/{class_id}/pupils/{pupil_id}/delete", page=f"/classes/{class_id}")
        with app.app_context():
            left = {
                "pupil": User.query.filter_by(username=username).count(),
                "quiz": Quiz.query.filter_by(title="Smoke check quiz").count(),
                "progress": ReadingProgress.query.filter_by(user_id=pupil_id).count() if pupil_id else 0,
                "attempts": QuizAttempt.query.filter_by(user_id=pupil_id).count() if pupil_id else 0,
            }
            check("Module 1", "teacher deletes the pupil and all their data", not any(left.values()), left)

    failed = [r for r in results if not r[2]]
    print(f"\n{len(results) - len(failed)} of {len(results)} checks passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
