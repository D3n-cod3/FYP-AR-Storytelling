"""Module 2/3/5 rules: which pages a pupil may open, and recording reading progress."""
from ..extensions import db
from ..models import CollectedTerm, Quiz, ReadingProgress, utcnow


def get_progress(user, story):
    """The pupil's ReadingProgress row for this story, or None if they haven't started."""
    return db.session.get(ReadingProgress, (user.id, story.id))


def checkpoint_pages(story):
    """Page numbers that are followed by a checkpoint quiz, in order."""
    rows = Quiz.query.filter_by(kind="checkpoint", story_id=story.id).order_by(Quiz.after_page).all()
    return [q.after_page for q in rows]


def blocking_checkpoint(user, story, pages=None):
    """The page number of the first checkpoint the pupil still has to answer, or None.

    pages: the story's checkpoint_pages(), if the caller already has them (saves a query).
    """
    if not user.can_be_tracked:
        return None
    progress = get_progress(user, story)
    furthest = progress.furthest_page if progress else 0
    for page_number in checkpoint_pages(story) if pages is None else pages:
        if page_number <= furthest and not (progress and progress.passed(page_number)):
            return page_number
    return None


def allowed_page(user, story, pages=None):
    """The highest page number this user may open.

    Pupils move forward one page at a time and must answer a checkpoint before the page after it.
    Teachers and pupils still waiting for consent (whose progress is not saved) may open any page.
    """
    if not user.can_be_tracked:
        return story.page_count
    progress = get_progress(user, story)
    furthest = progress.furthest_page if progress else 0
    limit = min(furthest + 1, story.page_count)
    blocked_at = blocking_checkpoint(user, story, pages)
    if blocked_at is not None:
        limit = min(limit, blocked_at)
    return max(limit, 1)


def collect_term(user, term):
    """Add a term to the pupil's collection. Returns True only if it is newly collected."""
    if not user.can_be_tracked:
        return False
    if db.session.get(CollectedTerm, (user.id, term.id)):
        return False
    db.session.add(CollectedTerm(user_id=user.id, term_id=term.id))
    db.session.commit()
    return True


def record_page_read(user, story, page_number, pages=None):
    """Save that the pupil reached this page; unlock its terms. Returns the newly collected terms."""
    if not user.can_be_tracked or not (1 <= page_number <= allowed_page(user, story, pages)):
        return []
    page = story.page(page_number)
    if page is None:
        return []

    progress = get_progress(user, story)
    if progress is None:
        progress = ReadingProgress(user_id=user.id, story_id=story.id, furthest_page=0, checkpoints_passed="")
        db.session.add(progress)
    progress.furthest_page = max(progress.furthest_page, page_number)
    progress.last_read_at = utcnow()
    if page_number == story.page_count and progress.completed_at is None:
        progress.completed_at = utcnow()
    user.last_active_at = utcnow()
    db.session.commit()

    return [term for term in page.terms if collect_term(user, term)]
