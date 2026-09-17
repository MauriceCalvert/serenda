"""#0468: the invention's subject length is drawn per seed from Bach's measured subjects (L029).

Fixtures that must reject: a malformed mine, a non-positive count, a source that escapes data/mined. And the draw's
contract: a brief that states the length pins it, a genre with no source keeps its declared length, and the draw is a
pure function of the seed.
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


@pytest.mark.parametrize("source", ["../genres", "a/b", "a\\b", ".", "..", ""])
def check_a_source_outside_the_mined_folder_is_refused(source: str) -> None:
    with pytest.raises(AssertionError, match="single folder name"):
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
