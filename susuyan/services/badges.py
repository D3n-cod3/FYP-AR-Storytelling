"""Module 5: badges, stars and the pupil's "My Journey" summary."""
from ..extensions import db
from ..models import Badge, CollectedTerm, Quiz, QuizAttempt, ReadingProgress, Story, Term, UserBadge
from .quiz import best_attempts, pupil_assigned_quizzes

WORD_COLLECTOR_TARGET = 5  # words needed for the "Word collector" badge


def _earned_rules(user):
    """Return the set of badge slugs whose rule this pupil currently meets."""
    # Load everything needed in a few queries first, then check each badge's rule in Python.
    slugs = dict(db.session.query(Story.id, Story.slug).all())  # {story id: slug}
    progress = ReadingProgress.query.filter_by(user_id=user.id).all()
    completed = {slugs[p.story_id] for p in progress if p.completed_at}
    all_story_slugs = set(slugs.values())
    terms_collected = CollectedTerm.query.filter_by(user_id=user.id).count()
    terms_total = Term.query.count()
    # Only the columns the rules need, not whole attempt rows.
    attempts = (db.session.query(Quiz.kind, QuizAttempt.stars, QuizAttempt.score, QuizAttempt.max_score)
                .join(Quiz, QuizAttempt.quiz_id == Quiz.id).filter(QuizAttempt.user_id == user.id).all())

    def has_attempt(kind, condition):
        """True if any attempt at a quiz of this kind passes `condition`."""
        return any(a.kind == kind and condition(a) for a in attempts)

    # One rule per badge. The slugs match content/badges.json.
    met = set()
    if any(p.furthest_page >= 1 for p in progress):
        met.add("first-steps")  # read a first page
    met |= {f"story-finisher-{slug}" for slug in completed}  # one badge per finished story
    if all_story_slugs and all_story_slugs <= completed:  # <= on sets means "is a subset of"
        met.add("culture-explorer")  # finished every story
    if terms_collected >= WORD_COLLECTOR_TARGET:
        met.add("word-collector")
    if terms_total and terms_collected >= terms_total:
        met.add("word-keeper")  # collected every word
    if has_attempt("checkpoint", lambda a: a.stars == 3):
        met.add("sharp-mind")  # a perfect checkpoint
    if has_attempt("teacher", lambda a: a.score == a.max_score):
        met.add("quiz-champion")  # full marks on a teacher's quiz
    return met


def check_badges(user):
    """Award any badges the pupil has newly earned and return them (empty for untracked users)."""
    if not user.can_be_tracked:
        return []
    have = {slug for (slug,) in db.session.query(Badge.slug).join(UserBadge, UserBadge.badge_id == Badge.id)
            .filter(UserBadge.user_id == user.id)}
    met = _earned_rules(user)
    if met <= have:  # nothing new: skip loading the badge list (this runs on every page turn)
        return []
    new = [b for b in Badge.query.order_by(Badge.position) if b.slug in met and b.slug not in have]
    for badge in new:
        db.session.add(UserBadge(user_id=user.id, badge_id=badge.id))
    if new:
        db.session.commit()
    return new


def journey_summary(user):
    """Everything the pupil's home page ("My Journey") shows: stories, stars, words, badges, quizzes to do."""
    # Loaded in bulk: on Supabase each query is a slow round trip, so no per-story queries.
    checkpoints = Quiz.query.filter_by(kind="checkpoint").all()
    bests = best_attempts(user, [q.id for q in checkpoints])
    progress_by_story = {p.story_id: p for p in ReadingProgress.query.filter_by(user_id=user.id)}
    stories = []
    for story in Story.query.order_by(Story.position):
        progress = progress_by_story.get(story.id)
        furthest = progress.furthest_page if progress else 0
        story_checkpoints = [q for q in checkpoints if q.story_id == story.id]
        stories.append({
            "story": story,
            "furthest_page": furthest,
            "page_count": story.page_count,
            "percent": round(100 * furthest / story.page_count) if story.page_count else 0,
            "completed": bool(progress and progress.completed_at),
            # Stars from the best try at each of this story's checkpoints (up to 3 each).
            "stars": sum(bests[q.id].stars for q in story_checkpoints if q.id in bests),
            "max_stars": 3 * len(story_checkpoints),
        })

    earned_ids = {ub.badge_id for ub in UserBadge.query.filter_by(user_id=user.id)}
    badges = Badge.query.order_by(Badge.position).all()
    return {
        "stories": stories,
        "total_stars": sum(s["stars"] for s in stories),
        "terms_collected": CollectedTerm.query.filter_by(user_id=user.id).count(),
        "terms_total": Term.query.count(),
        # Locked badges are shown too (greyed out), so pupils can see what to aim for.
        "badges_earned": [b for b in badges if b.id in earned_ids],
        "badges_locked": [b for b in badges if b.id not in earned_ids],
        "quizzes_todo": [(q, a) for q, a, best in pupil_assigned_quizzes(user) if best is None],
    }


def celebration(new_badges=(), new_terms=()):
    """Data for the celebration pop-up (static/js/celebrate.js), or None when there is nothing new."""
    if not new_badges and not new_terms:
        return None
    # Plain dicts and strings, so the template can turn them into JSON for the JavaScript.
    return {
        "badges": [{"name": b.name, "description": b.description, "icon": b.icon} for b in new_badges],
        "terms": [t.word for t in new_terms],
    }
