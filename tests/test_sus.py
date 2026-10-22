import pytest

from susuyan.services.sus import SUS_PUPIL_ITEMS, SUS_TEACHER_ITEMS, sus_score


def test_sus_score_all_neutral():
    assert sus_score([3] * 10) == 50.0


def test_sus_score_best():
    assert sus_score([5, 1] * 5) == 100.0


def test_sus_score_worst():
    assert sus_score([1, 5] * 5) == 0.0


def test_sus_score_example():
    # (4-1)+(5-2)+(4-1)+(5-1)+(4-1)+(5-2)+(5-1)+(5-2)+(4-1)+(5-1) = 33 -> 82.5
    assert sus_score([4, 2, 4, 1, 4, 2, 5, 2, 4, 1]) == 82.5


@pytest.mark.parametrize("bad", [[3] * 9, [3] * 11, [0] + [3] * 9, [6] + [3] * 9, ["a"] * 10])
def test_sus_score_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        sus_score(bad)


def test_item_lists_have_ten_items():
    assert len(SUS_TEACHER_ITEMS) == 10 and len(SUS_PUPIL_ITEMS) == 10
    assert SUS_TEACHER_ITEMS[0] == "I think that I would like to use this system frequently."
