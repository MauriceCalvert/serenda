"""The shared subject-length reader (analysis.form.subject_length_read, #0414).

It replaces two hand copies (mine_entry_spacing, mine_episode_material) and serves a third
(mine_entry_register), so its rule is pinned against the committed inventions table: the onset
series first, else the theme series, and nothing where the stated answer overlaps the head.
"""
from fractions import Fraction

import pytest

from analysis.form.subject_length_read import subject_lengths


def check_an_overlapping_head_states_no_length() -> None:
    """MUST REJECT the two inventions whose stated answer begins inside the head."""
    lengths = subject_lengths(slice_name="inventions")
    assert "BWV 778" not in lengths and "BWV 784" not in lengths


def check_the_onset_series_wins_where_it_exists() -> None:
    lengths = subject_lengths(slice_name="inventions")
    assert lengths["BWV 772"] == (Fraction(1, 2), "onset")
    assert all(length > 0 for length, _source in lengths.values())
    assert {source for _length, source in lengths.values()} == {"onset", "theme"}


def check_a_slice_nobody_mined_refuses() -> None:
    with pytest.raises(AssertionError, match="mine_subject_length"):
        subject_lengths(slice_name="no_such_slice")
