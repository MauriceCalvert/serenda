"""Falsifiable tests for the assembly container (genre_taxonomy.md Phase 5).

A suite / partita composes its movement list in a shared home key. These pin key
unity (every movement in the same home key), the movement count/order from the
data file, fault-clean movements, and a hard error for an unknown assembly.
"""

import tempfile
from pathlib import Path

import pytest

from assembly.suite_composer import _movement_genres, compose_suite


def _suite(occasion: str, home_key: str = "C"):
    out = Path(tempfile.mkdtemp())
    return compose_suite(
        occasion=occasion, home_key=home_key, seed=42,
        output_dir=out, trace=False, humanise_profile=None,
    )


def check_suite_has_its_movements_in_order() -> None:
    s = _suite("suite")
    assert [m.occasion for m in s.movements] == _movement_genres("suite")
    assert [m.index for m in s.movements] == [1, 2, 3, 4]


def check_all_movements_share_the_home_key() -> None:
    # Key unity (genre_taxonomy.md Phase 5): every movement resolves to the one home
    # key handed to the assembly.
    s = _suite("partita", home_key="G")
    assert all(m.result.brief.home_key == "G" for m in s.movements), (
        [(m.occasion, m.result.brief.home_key) for m in s.movements]
    )


def check_every_movement_is_fault_clean() -> None:
    for occasion in ("suite", "partita"):
        s = _suite(occasion)
        for m in s.movements:
            errs = [f for f in m.result.faults if f.severity == "error"]
            assert not errs, f"{occasion} movement {m.occasion} has hard faults: {errs}"


def check_movements_contrast() -> None:
    # Inter-movement contrast: the movements are not all the same occasion.
    s = _suite("partita")
    assert len({m.occasion for m in s.movements}) >= 3


def check_unknown_assembly_rejected() -> None:
    with pytest.raises(AssertionError, match="no movement sequence"):
        _movement_genres("nonesuch")
