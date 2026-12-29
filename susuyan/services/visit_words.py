"""Module 3: words unlocked by a pupil who is still waiting for parental consent.

Nothing about these pupils may be saved in the database, but their words should still unlock as they
read. So the words are kept in the session: the signed login cookie in the pupil's own browser. They
are forgotten when the pupil logs out or closes the browser.
"""
from flask import session

KEY = "visit_words"


def is_visiting(user):
    """True for a pupil whose consent isn't confirmed yet."""
    return user.is_pupil and not user.can_be_tracked


def visit_word_ids(user):
    """The ids of the words this pupil has unlocked since logging in."""
    saved = session.get(KEY) or {}
    # The user id is checked in case another pupil logs in on the same browser.
    return set(saved.get("terms", [])) if saved.get("user") == user.id else set()


def unlock_visit_words(user, terms):
    """Unlock these words for now. Returns the newly unlocked ones (none for anyone but a waiting pupil)."""
    if not is_visiting(user):
        return []
    have = visit_word_ids(user)
    new = [t for t in terms if t.id not in have]
    if new:
        session[KEY] = {"user": user.id, "terms": sorted(have | {t.id for t in new})}
    return new


def forget_visit_words():
    session.pop(KEY, None)
