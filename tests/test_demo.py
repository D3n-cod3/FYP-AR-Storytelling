from pathlib import Path

from susuyan.models import Feedback, QuizAttempt, SchoolClass, SusResponse, User
from susuyan.services.reports import class_summary

REAL = Path(__file__).parent.parent / "content"


def test_demo_command_idempotent(app, runner):
    app.config["CONTENT_DIR"] = REAL
    first = runner.invoke(args=["demo"])
    assert first.exit_code == 0, first.output
    runner.invoke(args=["demo"])

    assert User.query.filter_by(role="pupil").count() == 6
    assert User.query.filter_by(username="murid6").one().consent_status == "pending"
    teacher = User.query.filter_by(username="cikgu").one()
    assert teacher.check_password("cikgu1234")
    c = SchoolClass.query.filter_by(join_code="DEMO42").one()
    summary = class_summary(c)
    assert summary["pupil_count"] == 6 and summary["confirmed_count"] == 5
    assert summary["avg_completion_pct"] > 0 and summary["avg_quiz_pct"] > 0
    assert Feedback.query.count() == 3
    assert SusResponse.query.count() == 4
    assert QuizAttempt.query.filter(QuizAttempt.user_id == User.query.filter_by(username="murid6").one().id).count() == 0
    assert "cikgu1234" in first.output and "murid1234" in first.output


def test_landing_page_has_role_buttons(client):
    r = client.get("/")
    assert b"pupil" in r.data and b"teacher" in r.data
