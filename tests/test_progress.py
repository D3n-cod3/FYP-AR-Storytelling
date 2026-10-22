from susuyan.models import CollectedTerm, ReadingProgress, Term
from susuyan.services.progress import allowed_page, collect_term, get_progress, record_page_read


def test_new_pupil_allowed_page_is_1(demo_story, pupil):
    assert allowed_page(pupil, demo_story) == 1


def test_allowed_page_advances_one_at_a_time(demo_story, pupil):
    record_page_read(pupil, demo_story, 1)
    assert allowed_page(pupil, demo_story) == 2


def test_unpassed_checkpoint_caps_allowed_page(demo_story, pupil):
    record_page_read(pupil, demo_story, 1)
    record_page_read(pupil, demo_story, 2)
    assert allowed_page(pupil, demo_story) == 2  # checkpoint after page 2 not passed yet
    progress = get_progress(pupil, demo_story)
    progress.mark_passed(2)
    assert allowed_page(pupil, demo_story) == 3


def test_record_page_beyond_allowed_is_ignored(demo_story, pupil):
    assert record_page_read(pupil, demo_story, 3) == []
    assert ReadingProgress.query.count() == 0


def test_record_page_unlocks_terms(demo_story, pupil):
    new = record_page_read(pupil, demo_story, 1)
    assert [t.slug for t in new] == ["t1"]
    assert record_page_read(pupil, demo_story, 1) == []
    assert CollectedTerm.query.count() == 1


def test_furthest_page_never_goes_backwards(demo_story, pupil):
    record_page_read(pupil, demo_story, 1)
    record_page_read(pupil, demo_story, 2)
    record_page_read(pupil, demo_story, 1)
    assert get_progress(pupil, demo_story).furthest_page == 2


def test_story_completed_on_last_page(demo_story, pupil):
    for n in (1, 2):
        record_page_read(pupil, demo_story, n)
    get_progress(pupil, demo_story).mark_passed(2)
    for n in (3, 4):
        record_page_read(pupil, demo_story, n)
    assert get_progress(pupil, demo_story).completed_at is not None


def test_pending_pupil_reads_but_nothing_recorded(demo_story, make_teacher, make_class, make_pupil):
    pending = make_pupil(make_class(make_teacher()), consent="pending")
    assert record_page_read(pending, demo_story, 1) == []
    assert ReadingProgress.query.count() == 0
    assert CollectedTerm.query.count() == 0
    assert allowed_page(pending, demo_story) == demo_story.page_count


def test_teacher_can_open_every_page(demo_story, make_teacher):
    assert allowed_page(make_teacher(), demo_story) == 4


def test_collect_term(demo_story, pupil):
    term = Term.query.filter_by(slug="t2").one()
    assert collect_term(pupil, term) is True
    assert collect_term(pupil, term) is False
