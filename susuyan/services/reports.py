"""Module 6: numbers for the teacher dashboard, reports and CSV exports.

Averages only count pupils whose consent is confirmed (nothing is recorded for the others).
Scores use each pupil's best attempt; "hardest questions" use first attempts.

All the class's data is loaded in a few batch queries (ClassData) and then worked out in Python.
On Supabase every query is a round trip to the server, so one query per pupil would be far too slow.
"""
import csv
import io
from collections import defaultdict
from datetime import timedelta

from sqlalchemy.orm import selectinload

from ..models import CollectedTerm, Quiz, QuizAssignment, QuizAttempt, ReadingProgress, Story, utcnow


def _mean(values):
    """Average rounded to 1 decimal place; 0.0 for an empty list (instead of dividing by zero)."""
    values = list(values)
    return round(sum(values) / len(values), 1) if values else 0.0


def _best(attempts):
    """Highest score; ties go to the earliest attempt (same rule as services.quiz.best_attempt)."""
    # Sorting key (-score, id): the smallest key is the highest score, and then the lowest id.
    return min(attempts, key=lambda a: (-a.score, a.id)) if attempts else None


class ClassData:
    """Everything the reports need about one class, loaded in a handful of queries."""

    def __init__(self, school_class):
        self.pupils = list(school_class.pupils)
        self.confirmed = [p for p in self.pupils if p.can_be_tracked]
        # [-1] when the class is empty, so "IN ()" never reaches the database (it matches nobody).
        ids = [p.id for p in self.pupils] or [-1]
        self.stories = Story.query.order_by(Story.position).all()
        self.quizzes = (Quiz.query.join(QuizAssignment, QuizAssignment.quiz_id == Quiz.id)
                        .filter(QuizAssignment.class_id == school_class.id, Quiz.kind == "teacher")
                        .order_by(Quiz.created_at).all())
        self.checkpoints = Quiz.query.filter_by(kind="checkpoint").all()

        # One query per table for the whole class, then grouped into dictionaries by pupil.
        # defaultdict gives an empty dict/list for pupils with no rows, instead of a KeyError.
        self.progress = defaultdict(dict)        # pupil id -> story id -> ReadingProgress
        for r in ReadingProgress.query.filter(ReadingProgress.user_id.in_(ids)):
            self.progress[r.user_id][r.story_id] = r
        self.terms = defaultdict(list)           # pupil id -> [CollectedTerm]
        for t in CollectedTerm.query.filter(CollectedTerm.user_id.in_(ids)):
            self.terms[t.user_id].append(t)
        self.attempts = defaultdict(list)        # (pupil id, quiz id) -> [QuizAttempt]
        for a in QuizAttempt.query.filter(QuizAttempt.user_id.in_(ids)).order_by(QuizAttempt.id):
            self.attempts[(a.user_id, a.quiz_id)].append(a)

    def best(self, pupil, quiz):
        """The pupil's best attempt at this quiz, or None."""
        return _best(self.attempts[(pupil.id, quiz.id)])

    def completion_pct(self, pupil, story):
        """How much of the story the pupil has read, as a percentage."""
        r = self.progress[pupil.id].get(story.id)
        return 100 * (r.furthest_page if r else 0) / story.page_count if story.page_count else 0

    def stars(self, pupil):
        """Total checkpoint stars (best try at each checkpoint)."""
        # `b := ...` (the "walrus" operator) stores the best attempt and skips quizzes never tried.
        return sum(b.stars for q in self.checkpoints if (b := self.best(pupil, q)))

    def quiz_pct(self, pupil):
        """The pupil's average teacher-quiz score, or None if they haven't tried any."""
        bests = [b for q in self.quizzes if (b := self.best(pupil, q))]
        return _mean(b.percent for b in bests) if bests else None

    def activity_days(self, pupil):
        """Every date on which the pupil read, collected a word or finished a quiz."""
        days = {t.collected_at.date() for t in self.terms[pupil.id]}
        days |= {a.finished_at.date() for (uid, _), atts in self.attempts.items() if uid == pupil.id
                 for a in atts if a.finished_at}
        days |= {r.last_read_at.date() for r in self.progress[pupil.id].values() if r.last_read_at}
        return days


def class_summary(school_class, data=None):
    """The headline numbers at the top of the dashboard.

    data: a ClassData already loaded by the caller, so the dashboard loads the class only once.
    """
    data = data or ClassData(school_class)
    pupils = data.confirmed
    week_ago = utcnow() - timedelta(days=7)
    bests = [b for p in pupils for q in data.quizzes if (b := data.best(p, q))]
    return {
        "pupil_count": len(data.pupils),
        "confirmed_count": len(pupils),
        "avg_completion_pct": _mean(data.completion_pct(p, s) for p in pupils for s in data.stories),
        "avg_quiz_pct": _mean(b.percent for b in bests),
        "terms_collected_total": sum(len(data.terms[p.id]) for p in pupils),
        "active_last_7_days": sum(1 for p in pupils if p.last_active_at and p.last_active_at >= week_ago),
    }


def chart_data(school_class, data=None):
    """Labels and values for the four dashboard charts (drawn by Chart.js in static/js/charts.js)."""
    data = data or ClassData(school_class)
    pupils = data.confirmed
    # How many pupils finished each story.
    completed = [sum(1 for p in pupils if (r := data.progress[p.id].get(s.id)) and r.completed_at)
                 for s in data.stories]
    # Class average for each teacher quiz.
    quiz_values = [_mean(b.percent for p in pupils if (b := data.best(p, q))) for q in data.quizzes]
    # The last 14 days, oldest first, and how many pupils were active on each one.
    # Activity times are saved in UTC (utcnow), so "today" must be the UTC date too; otherwise the
    # chart misses today's activity in the hours when Malaysia's date is ahead of UTC (midnight to 8am).
    today = utcnow().date()
    days = [today - timedelta(days=i) for i in range(13, -1, -1)]
    activity_by_pupil = [data.activity_days(p) for p in pupils]
    return {
        "story_completion": {"labels": [s.title_en for s in data.stories], "values": completed},
        "quiz_averages": {"labels": [q.title for q in data.quizzes], "values": quiz_values},
        "terms_per_pupil": {"labels": [p.display_name for p in pupils],
                            "values": [len(data.terms[p.id]) for p in pupils]},
        "activity": {"labels": [d.isoformat() for d in days],
                     "values": [sum(1 for active in activity_by_pupil if d in active) for d in days]},
    }


def pupil_rows(school_class, anonymise, data=None):
    """One row per pupil for the dashboard table and the CSV export. Keys starting with _ are not exported."""
    data = data or ClassData(school_class)
    rows = []
    for i, p in enumerate(data.pupils, start=1):
        progress = data.progress[p.id].values()
        quiz_pct = data.quiz_pct(p)
        rows.append({
            # Anonymised exports show P01, P02... instead of names (children's privacy).
            "name": f"P{i:02d}" if anonymise else p.display_name,
            "pages_read": sum(r.furthest_page for r in progress),
            "stories_completed": sum(1 for r in progress if r.completed_at),
            "stars": data.stars(p),
            "terms": len(data.terms[p.id]),
            "avg_quiz_pct": quiz_pct if quiz_pct is not None else 0.0,
            "last_active": p.last_active_at.strftime("%Y-%m-%d") if p.last_active_at else "",
            # Used by the dashboard page only (links and consent labels); never put in the CSV.
            "_id": p.id,
            "_consent": p.consent_status,
        })
    return rows


def quiz_report(quiz, school_class, anonymise):
    """Per-pupil results for one quiz, plus its questions sorted from hardest to easiest."""
    pupils = list(school_class.pupils)
    ids = [p.id for p in pupils] or [-1]
    attempts = defaultdict(list)
    # selectinload fetches every attempt's answers in one extra query, not one query per attempt.
    for a in (QuizAttempt.query.options(selectinload(QuizAttempt.answers))
              .filter(QuizAttempt.quiz_id == quiz.id, QuizAttempt.user_id.in_(ids)).order_by(QuizAttempt.id)):
        attempts[a.user_id].append(a)

    rows, first_answers = [], []
    for i, p in enumerate(pupils, start=1):
        mine = attempts[p.id]
        if not mine:
            continue  # pupils who haven't tried the quiz aren't listed
        best = _best(mine)
        rows.append({
            "name": f"P{i:02d}" if anonymise else p.display_name,
            "best_score": best.score,
            "max_score": best.max_score,
            "attempts": len(mine),
        })
        # First attempts show what pupils knew before retrying, so they measure difficulty fairly.
        first_answers.extend(mine[0].answers)

    hardest = []
    for question in quiz.questions:
        answers = [a for a in first_answers if a.question_id == question.id]
        wrong = sum(1 for a in answers if not a.is_correct)
        hardest.append({"prompt": question.prompt, "wrong_pct": round(100 * wrong / len(answers), 1) if answers else 0.0})
    hardest.sort(key=lambda h: h["wrong_pct"], reverse=True)  # most often wrong first
    return {"rows": rows, "hardest": hardest}


def to_csv(rows):
    """Turn report rows into CSV text (columns starting with _ are left out)."""
    out = io.StringIO()  # a text "file" in memory; nothing is written to disk
    if rows:
        fields = [k for k in rows[0] if not k.startswith("_")]
        writer = csv.DictWriter(out, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return out.getvalue()
