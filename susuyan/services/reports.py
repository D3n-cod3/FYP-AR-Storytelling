"""Module 6: numbers for the teacher dashboard, reports and CSV exports.

Averages only count pupils whose consent is confirmed (nothing is recorded for the others).
Scores use each pupil's best attempt; "hardest questions" use first attempts.
"""
import csv
import io
from datetime import date, timedelta

from ..models import CollectedTerm, Quiz, QuizAssignment, QuizAttempt, ReadingProgress, Story, utcnow
from .badges import story_stars
from .quiz import best_attempt, first_attempt


def _mean(values):
    values = list(values)
    return round(sum(values) / len(values), 1) if values else 0.0


def _confirmed(school_class):
    return [p for p in school_class.pupils if p.can_be_tracked]


def _assigned_quizzes(school_class):
    return (Quiz.query.join(QuizAssignment, QuizAssignment.quiz_id == Quiz.id)
            .filter(QuizAssignment.class_id == school_class.id, Quiz.kind == "teacher")
            .order_by(Quiz.created_at).all())


def _completion_pct(pupil, story):
    progress = ReadingProgress.query.filter_by(user_id=pupil.id, story_id=story.id).first()
    return 100 * (progress.furthest_page if progress else 0) / story.page_count if story.page_count else 0


def _pupil_quiz_pct(pupil, quizzes):
    """Average best-attempt percentage over the quizzes this pupil attempted, or None if none."""
    bests = [best_attempt(pupil, q) for q in quizzes]
    bests = [b for b in bests if b]
    return _mean(b.percent for b in bests) if bests else None


def class_summary(school_class):
    pupils = _confirmed(school_class)
    stories = Story.query.all()
    quizzes = _assigned_quizzes(school_class)
    week_ago = utcnow() - timedelta(days=7)
    bests = [best_attempt(p, q) for p in pupils for q in quizzes]
    return {
        "pupil_count": len(school_class.pupils),
        "confirmed_count": len(pupils),
        "avg_completion_pct": _mean(_completion_pct(p, s) for p in pupils for s in stories),
        "avg_quiz_pct": _mean(b.percent for b in bests if b),
        "terms_collected_total": sum(CollectedTerm.query.filter_by(user_id=p.id).count() for p in pupils),
        "active_last_7_days": sum(1 for p in pupils if p.last_active_at and p.last_active_at >= week_ago),
    }


def _activity_days(pupil):
    """Every date on which the pupil read, collected a word or finished a quiz."""
    days = {row.collected_at.date() for row in CollectedTerm.query.filter_by(user_id=pupil.id)}
    days |= {a.finished_at.date() for a in QuizAttempt.query.filter_by(user_id=pupil.id) if a.finished_at}
    days |= {r.last_read_at.date() for r in ReadingProgress.query.filter_by(user_id=pupil.id) if r.last_read_at}
    return days


def chart_data(school_class):
    pupils = _confirmed(school_class)
    stories = Story.query.order_by(Story.position).all()
    quizzes = _assigned_quizzes(school_class)

    completed = []
    for story in stories:
        completed.append(sum(
            1 for p in pupils
            if ReadingProgress.query.filter(ReadingProgress.user_id == p.id, ReadingProgress.story_id == story.id,
                                            ReadingProgress.completed_at.isnot(None)).first()
        ))

    quiz_values = []
    for quiz in quizzes:
        bests = [best_attempt(p, quiz) for p in pupils]
        quiz_values.append(_mean(b.percent for b in bests if b))

    today = date.today()
    days = [today - timedelta(days=i) for i in range(13, -1, -1)]
    activity_by_pupil = [_activity_days(p) for p in pupils]

    return {
        "story_completion": {"labels": [s.title_en for s in stories], "values": completed},
        "quiz_averages": {"labels": [q.title for q in quizzes], "values": quiz_values},
        "terms_per_pupil": {"labels": [p.display_name for p in pupils],
                            "values": [CollectedTerm.query.filter_by(user_id=p.id).count() for p in pupils]},
        "activity": {"labels": [d.isoformat() for d in days],
                     "values": [sum(1 for active in activity_by_pupil if d in active) for d in days]},
    }


def pupil_rows(school_class, anonymise):
    """One row per pupil for the dashboard table and the CSV export. Keys starting with _ are not exported."""
    stories = Story.query.all()
    quizzes = _assigned_quizzes(school_class)
    rows = []
    for i, p in enumerate(school_class.pupils, start=1):
        progress = ReadingProgress.query.filter_by(user_id=p.id).all()
        quiz_pct = _pupil_quiz_pct(p, quizzes)
        rows.append({
            "name": f"P{i:02d}" if anonymise else p.display_name,
            "pages_read": sum(r.furthest_page for r in progress),
            "stories_completed": sum(1 for r in progress if r.completed_at),
            "stars": sum(story_stars(p, s) for s in stories),
            "terms": CollectedTerm.query.filter_by(user_id=p.id).count(),
            "avg_quiz_pct": quiz_pct if quiz_pct is not None else 0.0,
            "last_active": p.last_active_at.strftime("%Y-%m-%d") if p.last_active_at else "",
            "_id": p.id,
            "_consent": p.consent_status,
        })
    return rows


def quiz_report(quiz, school_class, anonymise):
    rows = []
    first_answers = []
    for i, p in enumerate(school_class.pupils, start=1):
        best = best_attempt(p, quiz)
        if best is None:
            continue
        rows.append({
            "name": f"P{i:02d}" if anonymise else p.display_name,
            "best_score": best.score,
            "max_score": best.max_score,
            "attempts": QuizAttempt.query.filter_by(user_id=p.id, quiz_id=quiz.id).count(),
        })
        first_answers.extend(first_attempt(p, quiz).answers)

    hardest = []
    for question in quiz.questions:
        answers = [a for a in first_answers if a.question_id == question.id]
        wrong = sum(1 for a in answers if not a.is_correct)
        hardest.append({"prompt": question.prompt, "wrong_pct": round(100 * wrong / len(answers), 1) if answers else 0.0})
    hardest.sort(key=lambda h: h["wrong_pct"], reverse=True)
    return {"rows": rows, "hardest": hardest}


def to_csv(rows):
    """Turn report rows into CSV text (columns starting with _ are left out)."""
    out = io.StringIO()
    if rows:
        fields = [k for k in rows[0] if not k.startswith("_")]
        writer = csv.DictWriter(out, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return out.getvalue()
