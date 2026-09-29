"""Tests for naming the subject a piece plays (subject_provenance.describe_subject -- the text of
the `L1 Subject` trace line). A library draw names its row and whether the seed or a pin chose
it; a subject composed on demand says it has no row; a drawn pair that contradicts the brief's
pin is FALSIFIABLY refused.
"""
import dataclasses

import pytest

from common.testing.dto_builders import a_brief, a_pair
from subject_provenance import describe_subject


def check_seed_draw_names_the_library_row() -> None:
    pair = dataclasses.replace(a_pair(home_key="G"), source_stem="prize_C_1022_24")
    assert describe_subject(pair=pair, brief=a_brief(home_key="G")) == (
        "library row prize_C_1022_24 (seed draw), sounding in G")


def check_pinned_draw_says_it_was_pinned() -> None:
    pair = dataclasses.replace(a_pair(home_key="G"), source_stem="prize_C_1022_24")
    brief = dataclasses.replace(a_brief(home_key="G"), subject_stem="prize_C_1022_24")
    assert describe_subject(pair=pair, brief=brief) == (
        "library row prize_C_1022_24 (pinned by --subject), sounding in G")


def check_pin_differing_only_by_case_names_the_row_spelling() -> None:
    """A pin typed in another case names the same row (`stem_names`); the trace names the ROW."""
    pair = dataclasses.replace(a_pair(home_key="C"), source_stem="prize_C_42_09")
    brief = dataclasses.replace(a_brief(home_key="C"), subject_stem="prize_c_42_09")
    assert describe_subject(pair=pair, brief=brief) == (
        "library row prize_C_42_09 (pinned by --subject), sounding in C")


def check_pin_with_no_drawn_row_is_refused() -> None:
    """FALSIFIABLE: a pinned brief whose pair was composed on demand (no row) contradicts the pin."""
    brief = dataclasses.replace(a_brief(), subject_stem="prize_C_1022_24")
    with pytest.raises(AssertionError, match="pins subject"):
        describe_subject(pair=a_pair(), brief=brief)


def check_subject_composed_on_demand_names_no_row() -> None:
    assert describe_subject(pair=a_pair(home_key="C"), brief=a_brief(home_key="C")) == (
        "composed on demand (no library row), sounding in C")


def check_pair_contradicting_the_pin_is_refused() -> None:
    """FALSIFIABLE: a pin names exactly one row, so a drawn pair from another row is refused."""
    pair = dataclasses.replace(a_pair(), source_stem="prize_Am_1013_08")
    brief = dataclasses.replace(a_brief(), subject_stem="prize_C_1022_24")
    with pytest.raises(AssertionError, match="pins subject"):
        describe_subject(pair=pair, brief=brief)
