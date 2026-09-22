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
from common.testing.dto_builders import a_entry_spec
from weave.weave_station_key import station_at_key, station_complex, station_key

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


# --- The exposition's entry key -------------------------------------------------------
#
# A TONAL answer is keyed to the dominant (`EntrySpec.local_key`) and carries `key_windows` whose
# first window, at offset 0, is the HOME key -- its head notes answer at the fourth. The harmonic
# planner turns that window into a grid slot starting at the entry's own DOWNBEAT, which is exactly
# where `station_key` reads. So the grid and the entry disagree there BY DESIGN, and the exposition
# must take the ENTRY's key: reading the grid handed the answer the home key at level 0, and
# `weave_place`'s `seat_octave * 7 + (degrees[0] - 1) + level` then made it an exact octave copy of
# the subject -- no answer at all, measured in 4 of 9 runs across two consorts.

_ANSWER_GRID: HarmonicGrid = HarmonicGrid(slots=(
    _slot(Fraction(0), _BAR, "C"),                            # bar 1: the subject, at home
    _slot(_BAR, _BAR + Fraction(1, 8), "C"),                  # bar 2: the tonal answer's HEAD
    _slot(_BAR + Fraction(1, 8), 2 * _BAR, "G"),              # ...   and its tail, the dominant
))


def _tonal_answer_entry():
    """The bar-2 answer as `entry_planner_answer` builds it: keyed to the dominant, with a home-key
    window over the head answered at the fourth."""
    return replace(a_entry_spec(bar=2, local_key="G", lead_voice=1),
                   key_windows=((Fraction(0), "C"), (Fraction(1, 8), "G")))


def check_a_named_station_is_the_key_the_caller_names() -> None:
    """`station_at_key` transports to a key the PLAN states rather than one looked up in the grid,
    and returns the complex unchanged at home so a home-key block stays byte-identical."""
    cx = replace(example_a(), key="C")
    assert station_at_key(cx=cx, key="G").key == "G"
    assert station_at_key(cx=cx, key="C") is cx


def check_a_station_without_a_key_is_refused() -> None:
    """REJECT half: a station is never guessed. An entry that names no key asserts rather than
    quietly weaving at home -- the home-key fallback is the whole fault this channel exists to end."""
    with pytest.raises(AssertionError):
        station_at_key(cx=replace(example_a(), key="C"), key="")


def check_the_grid_and_the_tonal_answer_disagree_at_the_entrys_downbeat() -> None:
    """The collision, pinned: at the answer's own downbeat the grid says HOME (the head window)
    while the entry says the DOMINANT. Both are right about their own subject -- the line's key is
    the entry's, the harmony's is the grid's -- so neither may be read for the other."""
    entry = _tonal_answer_entry()
    assert station_key(grid=_ANSWER_GRID, onset=_BAR, home_key="C") == "C"
    assert entry.local_key == "G"
    assert entry.key_windows[0] == (Fraction(0), "C")


def check_reading_the_grid_at_that_downbeat_makes_the_answer_an_octave_copy() -> None:
    """REJECT half, and the fixture that would have caught the octave copy. Realised in the key the GRID
    gives, the answer differs from the subject by the seat alone -- every interval exactly 12, an
    octave copy. Realised in the key the ENTRY gives, it is a real answer. If the exposition ever
    goes back to reading the grid under an entry, the first assertion below becomes the behaviour
    and the second fails."""
    cx = replace(example_a(), key="C")
    subject = cx.lines[0]
    at_bar_one = realized_midis(subject, "C", 5, 0)
    from_the_grid = realized_midis(subject, station_key(grid=_ANSWER_GRID, onset=_BAR, home_key="C"), 4, 0)
    from_the_entry = realized_midis(subject, _tonal_answer_entry().local_key, 4, 0)
    assert [a - b for a, b in zip(at_bar_one, from_the_grid)] == [12] * len(at_bar_one), (
        "the grid channel must reproduce the octave copy, else this fixture proves nothing")
    assert {a - b for a, b in zip(at_bar_one, from_the_entry)} != {12}, (
        "the entry channel must NOT be a bare octave copy -- that is the answer this restores")
