"""#0468: the invention's subject length is drawn per seed from Bach's measured subjects (L029).

Fixtures that must reject: a malformed mine, a non-positive count, a source that escapes data/mined, and (#0478) a
brief that states a length the Form cannot honour. And the draw's contract: a brief that states the length pins it, a
genre with no source keeps its declared length, and the draw is a pure function of the seed.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from brief.brief_resolver_subject_length import mined_bar_shares, resolve_subject_length


def check_a_brief_that_states_the_length_pins_it() -> None:
    merged: dict = {"subject_length_source": "inventions"}
    assert all(resolve_subject_length(merged=merged, brief={"subject_length_bars": 1}, seed=s, declared=1) == 1
               for s in range(1000, 1050))


def check_a_genre_without_a_source_keeps_its_declared_length() -> None:
    assert resolve_subject_length(merged={}, brief={}, seed=1001, declared=1) == 1


def check_the_invention_mine_draws_both_lengths_deterministically() -> None:
    merged: dict = {"subject_length_source": "inventions"}
    draws: list[int] = [resolve_subject_length(merged=merged, brief={}, seed=s, declared=1) for s in range(1000, 1300)]
    assert set(draws) == {1, 2}, set(draws)
    assert draws == [resolve_subject_length(merged=merged, brief={}, seed=s, declared=1) for s in range(1000, 1300)]
    two_share: float = draws.count(2) / len(draws)
    assert 0.2 < two_share < 0.47, f"the mine is 2 of 6 two-bar subjects; the draw gave {two_share:.2f}"


@pytest.mark.parametrize("source", ["../genres", "a/b", "a\\b", ".", ".."])
def check_a_source_outside_the_mined_folder_is_refused(source: str) -> None:
    # `brief.genre_slice.slice_name`'s own words; the old regex ("single folder name")
    # matched a message that no longer exists, so every case here passed vacuously-red.
    with pytest.raises(AssertionError, match="must name ONE folder under data/"):
        resolve_subject_length(merged={"subject_length_source": source}, brief={}, seed=1, declared=1)


@pytest.mark.parametrize("body, reason", [
    ("bars: {}\n", "non-empty"),
    ("bars: [1, 2]\n", "non-empty"),
    ("bars:\n  0: 3\n", "positive integer bar count"),
    ("bars:\n  1: 0\n", "positive integer subject count"),
    ("bars:\n  two: 1\n", "positive integer bar count"),
])
def check_a_malformed_mine_is_refused(tmp_path: Path, body: str, reason: str) -> None:
    path: Path = tmp_path / "subject_length.yaml"
    path.write_text(body, encoding="utf-8")
    with pytest.raises(AssertionError, match=reason):
        mined_bar_shares(path=path)


def check_an_empty_source_names_NO_mine_and_keeps_the_declared_length() -> None:
    """The must-NOT-reject: "" is not a traversal, it is the ABSENCE of a source, and
    `resolve_subject_length` keeps the genre's declared length. It sat in the refusal
    parametrisation above, where it only ever passed because the regex matched nothing."""
    assert resolve_subject_length(
        merged={"subject_length_source": ""}, brief={}, seed=1, declared=3) == 3
    assert resolve_subject_length(merged={}, brief={}, seed=1, declared=3) == 3


def check_a_stated_length_a_subjectless_form_cannot_honour_is_refused() -> None:
    """#0478's REJECT FIXTURE. device_schedule, prelude_arch and solo_line resolve an INERT length of
    1 without reading the brief, so a brief asking for 2 used to be accepted and dropped. `declared`
    is what the Form answered, so a disagreement is the drop, and it refuses."""
    with pytest.raises(AssertionError, match="states no subject"):
        resolve_subject_length(merged={}, brief={"subject_length_bars": 2}, seed=1000, declared=1)


def check_restating_the_inert_length_still_round_trips() -> None:
    """Every `.brief` a compose writes names the length the Form resolved, so re-composing one from
    a subjectless Form must not refuse: agreement is a record, not a contradiction."""
    assert resolve_subject_length(merged={}, brief={"subject_length_bars": 1}, seed=1000, declared=1) == 1
