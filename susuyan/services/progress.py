"""Module 2/3/5 rules: which pages a pupil may open, and recording reading progress.

"Services" hold the rules of the system, kept apart from the routes (blueprints) that show pages.
That way the rules can be tested on their own and reused by several pages.
"""
from ..extensions import db
from ..models import CollectedTerm, Quiz, ReadingProgress, utcnow


def get_progress(user, story):
    """The pupil's ReadingProgress row for this story, or None if they haven't started."""
    # The table's key is (user_id, story_id), so db.session.get can look the row up directly.
    return db.session.get(ReadingProgress, (user.id, story.id))


def checkpoint_pages(story):
    """Page numbers that are followed by a checkpoint quiz, in order."""
    rows = Quiz.query.filter_by(kind="checkpoint", story_id=story.id).order_by(Quiz.after_page).all()
    return [q.after_page for q in rows]


def start_page(progress):
    """Where a story opens: the page the pupil stopped at, or page 1 if they've finished it (or not started).

    progress: the pupil's ReadingProgress row for the story, or None.
    """
    if progress is None or progress.completed_at or not progress.furthest_page:
        return 1
    return progress.furthest_page


def skips_checkpoint(progress, page_number):
    """True if re-reading shouldn't open this checkpoint: the story is finished and the quiz was answered."""
    return bool(progress and progress.completed_at and progress.passed(page_number))


def blocking_checkpoint(user, story, pages=None):
    """The page number of the first checkpoint the pupil still has to answer, or None.

    pages: the story's checkpoint_pages(), if the caller already has them (saves a query).
    """
    if not user.can_be_tracked:
        return None
    progress = get_progress(user, story)
    furthest = progress.furthest_page if progress else 0
    for page_number in checkpoint_pages(story) if pages is None else pages:
        # A checkpoint blocks the pupil once they've reached its page but haven't answered it yet.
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
    limit = min(furthest + 1, story.page_count)  # the next unread page, but never past the last page
    blocked_at = blocking_checkpoint(user, story, pages)
    if blocked_at is not None:
        limit = min(limit, blocked_at)
    return max(limit, 1)  # page 1 is always allowed


def collect_term(user, term):
    """Add a term to the pupil's collection. Returns True only if it is newly collected."""
    if not user.can_be_tracked:
        return False
    if db.session.get(CollectedTerm, (user.id, term.id)):
        return False  # already collected
    db.session.add(CollectedTerm(user_id=user.id, term_id=term.id))
    db.session.commit()
    return True


def record_page_read(user, story, page_number, pages=None):
    """Save that the pupil reached this page; unlock its terms. Returns the newly collected terms."""
    # Ignore pages the pupil isn't allowed to read yet (e.g. typed into the address bar).
    if not user.can_be_tracked or not (1 <= page_number <= allowed_page(user, story, pages)):
        return []
    page = story.page(page_number)
    if page is None:
        return []

    progress = get_progress(user, story)
    if progress is None:  # first page of this story: start a progress row
        progress = ReadingProgress(user_id=user.id, story_id=story.id, furthest_page=0, checkpoints_passed="")
        db.session.add(progress)
    # max(): going back to re-read an earlier page doesn't lose progress.
    progress.furthest_page = max(progress.furthest_page, page_number)
    progress.last_read_at = utcnow()
    if page_number == story.page_count and progress.completed_at is None:
        progress.completed_at = utcnow()  # reached the last page: the story is finished
    user.last_active_at = utcnow()
    db.session.commit()

    # The words on this page that the pupil didn't have yet (used for the celebration pop-up).
    return [term for term in page.terms if collect_term(user, term)]
