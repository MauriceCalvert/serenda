"""Fixtures for the woven STATION KEY (`weave.weave_station_key`, finding #0411).

The weave used to mint every note through the HOME key's scale and reach a key station by a
diatonic LEVEL -- a mode of one collection, which cannot sound a pitch class that collection does
not hold, so a planned journey was never heard. A station is now a REAL transposition: the block is
realised against the station key's own root and scale.

Every check here must be able to FAIL: the grid-free path must stay byte-identical (so the reject
half is that a station key actually MOVES the pitch classes), an uncovered onset must assert, and
the isometry claim -- that a same-mode station preserves every interval -- is checked against the
material, not asserted.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import HarmonicGrid, HarmonicSlot
from weave.weave_complex import example_a
from weave.weave_note import Placed, to_notes
from weave.weave_place import realized_midis
from weave.weave_station_key import station_complex, station_key

_BAR: Fraction = Fraction(1)


def _slot(start: Fraction, end: Fraction, key: str) -> HarmonicSlot:
    return HarmonicSlot(
        start=start, end=end, local_key=key, function="T", numeral="I", root_pc=0,
        chord_pcs=frozenset({0, 4, 7}), raised_natural_pcs=frozenset(), is_dominant_prep=False)


_GRID: HarmonicGrid = HarmonicGrid(slots=(
    _slot(Fraction(0), _BAR, "C"),
    _slot(_BAR, 2 * _BAR, "F"),
    _slot(2 * _BAR, 3 * _BAR, "Dm"),
))


def check_no_grid_is_the_home_key() -> None:
    """The grid-free path (the A/B/C frames, `compose_example_a`) carries no plan, so every block
    weaves in the home key and the complex comes back UNCHANGED -- byte-identity, by object."""
    cx = example_a()
    assert station_key(grid=None, onset=Fraction(7, 2), home_key=cx.key) == cx.key
    assert station_complex(cx=cx, grid=None, onset=Fraction(7, 2)) is cx


def check_the_station_is_the_slot_covering_the_block_onset() -> None:
    """The key is read at the BLOCK's onset from the slot covering it -- not from the bar, and not
    per note."""
    assert station_key(grid=_GRID, onset=Fraction(0), home_key="C") == "C"
    assert station_key(grid=_GRID, onset=Fraction(3, 4), home_key="C") == "C"
    assert station_key(grid=_GRID, onset=_BAR, home_key="C") == "F"
    assert station_key(grid=_GRID, onset=Fraction(5, 2), home_key="C") == "Dm"


def check_an_onset_the_grid_does_not_cover_is_refused() -> None:
    """REJECT half: the station key is never guessed. An onset past the grid asserts rather than
    falling back to the home key -- a silent home-key fallback is exactly the fault #0411 names."""
    with pytest.raises(AssertionError):
        station_key(grid=_GRID, onset=4 * _BAR, home_key="C")


def check_a_home_station_returns_the_same_complex() -> None:
    """A block whose station IS the home key reuses the complex unchanged, so every table memoised
    on the home material is reused and the block is byte-identical to before the station key."""
    cx = replace(example_a(), key="C")
    assert station_complex(cx=cx, grid=_GRID, onset=Fraction(1, 2)) is cx


def check_a_station_keeps_the_lines_and_the_register_plan() -> None:
    """Only the key moves: the material, the hard compass, the seating bands, the centres and the
    apex are the deployment's, and a station must not disturb them."""
    cx = replace(example_a(), key="C", apex={0: 80, 1: 70, 2: 60})
    at = station_complex(cx=cx, grid=_GRID, onset=_BAR)
    assert at.key == "F"
    assert (at.lines, at.compass, at.bands, at.centres, at.apex, at.metre) == (
        cx.lines, cx.compass, cx.bands, cx.centres, cx.apex, cx.metre)


def check_a_station_sounds_a_pitch_class_the_home_scale_does_not_hold() -> None:
    """The whole point, and the check that can fail: realised against the F station, Example A's
    subject sounds B-flat (pitch class 10), which C major does not hold. A diatonic LEVEL inside C
    could never produce it -- that is #0411's measured fault (0 accidentals in a 30-bar body)."""
    cx = replace(example_a(), key="C")
    at = station_complex(cx=cx, grid=_GRID, onset=_BAR)
    line = cx.lines[1]                                   # CS1: a stepwise 3-4-5-6-5-4-5 climb
    home = {m % 12 for m in realized_midis(line, cx.key, 5, 0)}
    away = {m % 12 for m in realized_midis(line, at.key, 5, 0)}
    assert 10 not in home and 10 in away, (sorted(home), sorted(away))


def check_a_same_mode_station_preserves_every_interval() -> None:
    """The isometry claim the design rests on: between two keys of the same mode a station is a
    real transposition, so every interval inside the block survives and the counterpoint
    certificate transports verbatim. C -> F, both major."""
    cx = replace(example_a(), key="C")
    for line in cx.lines:
        home = realized_midis(line, "C", 5, 0)
        away = realized_midis(line, "F", 5, 0)
        assert [b - a for a, b in zip(home, home[1:])] == [b - a for a, b in zip(away, away[1:])], (
            line.name, home, away)


def check_a_mode_change_is_not_an_interval_preserving_transposition() -> None:
    """REJECT half of the isometry: across a mode change the intervals DO move, which is why the
    gate must re-certify a minor station and the design may not skip it."""
    cx = replace(example_a(), key="C")
    line = cx.lines[0]
    home = realized_midis(line, "C", 5, 0)
    away = realized_midis(line, "Dm", 5, 0)
    assert [b - a for a, b in zip(home, home[1:])] != [b - a for a, b in zip(away, away[1:])]


def check_a_note_carries_the_key_it_was_minted_in() -> None:
    """`Placed.local_key` reaches the speller through `to_notes`, so a station's degree is lettered
    in the station's key; a note minted without one falls back to the caller's key (the frame
    path), which is what keeps that path byte-identical."""
    minted = Placed(pitch=70, onset=Fraction(0), duration=Fraction(1, 4), voice=0, degree=4,
                    role="S", prov="p", local_key="F")
    bare = replace(minted, local_key="")
    assert [n.local_key for n in to_notes([minted, bare], "C")] == ["F", "C"]
