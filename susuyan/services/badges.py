"""Module 5: badges, stars and the pupil's "My Journey" summary."""
from ..extensions import db
from ..models import Badge, CollectedTerm, Quiz, QuizAttempt, ReadingProgress, Story, Term, UserBadge
from .quiz import best_attempt, pupil_assigned_quizzes

WORD_COLLECTOR_TARGET = 5


def _earned_rules(user):
    """Return the set of badge slugs whose rule this pupil currently meets."""
    progress = ReadingProgress.query.filter_by(user_id=user.id).all()
    completed = {p.story.slug for p in progress if p.completed_at}
    all_story_slugs = {s.slug for s in Story.query.all()}
    terms_collected = CollectedTerm.query.filter_by(user_id=user.id).count()
    terms_total = Term.query.count()

    def has_attempt(kind, condition):
        return (
            QuizAttempt.query.join(Quiz, QuizAttempt.quiz_id == Quiz.id)
            .filter(QuizAttempt.user_id == user.id, Quiz.kind == kind, condition)
            .first() is not None
        )

    met = set()
    if any(p.furthest_page >= 1 for p in progress):
        met.add("first-steps")
    met |= {f"story-finisher-{slug}" for slug in completed}
    if all_story_slugs and all_story_slugs <= completed:
        met.add("culture-explorer")
    if terms_collected >= WORD_COLLECTOR_TARGET:
        met.add("word-collector")
    if terms_total and terms_collected >= terms_total:
        met.add("word-keeper")
    if has_attempt("checkpoint", QuizAttempt.stars == 3):
        met.add("sharp-mind")
    if has_attempt("teacher", QuizAttempt.score == QuizAttempt.max_score):
        met.add("quiz-champion")
    return met


def check_badges(user):
    """Award any badges the pupil has newly earned and return them (empty for untracked users)."""
    if not user.can_be_tracked:
        return []
    have = {ub.badge_id for ub in UserBadge.query.filter_by(user_id=user.id)}
    met = _earned_rules(user)
    new = [b for b in Badge.query.order_by(Badge.position) if b.slug in met and b.id not in have]
    for badge in new:
        db.session.add(UserBadge(user_id=user.id, badge_id=badge.id))
    if new:
        db.session.commit()
    return new


def story_stars(user, story):
    """Sum of the best stars over the story's checkpoints."""
    total = 0
    for quiz in Quiz.query.filter_by(kind="checkpoint", story_id=story.id):
        best = best_attempt(user, quiz)
        total += best.stars if best else 0
    return total


def journey_summary(user):
    stories = []
    for story in Story.query.order_by(Story.position):
        progress = db.session.get(ReadingProgress, (user.id, story.id))
        furthest = progress.furthest_page if progress else 0
        stories.append({
            "story": story,
            "furthest_page": furthest,
            "page_count": story.page_count,
            "percent": round(100 * furthest / story.page_count) if story.page_count else 0,
            "completed": bool(progress and progress.completed_at),
            "stars": story_stars(user, story),
            "max_stars": 3 * Quiz.query.filter_by(kind="checkpoint", story_id=story.id).count(),
        })

    earned_ids = {ub.badge_id for ub in UserBadge.query.filter_by(user_id=user.id)}
    badges = Badge.query.order_by(Badge.position).all()
    return {
        "stories": stories,
        "total_stars": sum(s["stars"] for s in stories),
        "terms_collected": CollectedTerm.query.filter_by(user_id=user.id).count(),
        "terms_total": Term.query.count(),
        "badges_earned": [b for b in badges if b.id in earned_ids],
        "badges_locked": [b for b in badges if b.id not in earned_ids],
        "quizzes_todo": [(q, a) for q, a, best in pupil_assigned_quizzes(user) if best is None],
    }


def celebration(new_badges=(), new_terms=()):
    """Data for the celebration pop-up (static/js/celebrate.js), or None when there is nothing new."""
    if not new_badges and not new_terms:
        return None
    return {
        "badges": [{"name": b.name, "description": b.description, "icon": b.icon} for b in new_badges],
        "terms": [t.word for t in new_terms],
    }
