"""The peer's step is a NOTE VALUE, and note values are powers of two
(supervisor ruling 2026-08-08; planner_authority.md S11.7c unit 2).

`_peer_step` returned `bar_length / fig_onsets` -- the figure's average currency. **An average
is not a note value**, and that is the defect: a figure of 6 notes a bar produced a peer grid of
1/6, `peer_onsets_in_bar` laid its onsets on that grid, and the peer's durations inherited the
third. The `.note` writer then refused the piece, correctly, because the engraving grid is
dyadic and 1/6 has no finite decimal.

**This is not rounding a bad value into legality.** It computes the right KIND of value in the
first place: the smallest note value at or ABOVE the figure's average currency. Read as a clamp
it looks deletable; read as a definition it is the only thing that was ever meant.

**The direction is UP, and getting it wrong was the whole of a failed attempt.** Resolving
downward also yields a legal note value -- and a smaller step is a FASTER grid, so a 6-note
figure drew an 8-onset accompaniment: Bob's "the accompanying voice out-moves the melody",
restored by the very repair meant to be invisible. `_peer_step` exists to guarantee the peer
moves SLOWER than the figure, and only the upward resolution preserves it.

**Measured, it is behaviour-preserving on everything that composes today.** `bar_length /
fig_onsets` is always a unit fraction (a count divides a bar length), and across the fifteen
cells drawable at 4/4 it takes the values {1/3, 1/4, 1/6, 1/8, 1/16, 1/32}. Eleven are already
note values and are returned unchanged -- in EITHER direction -- so the ear-approved
upper/lower/equal split (0.602/0.257/0.141 against Bach's 0.605/0.267/0.136) covers no case this
touches. The two unwritable values become 1/3 -> 1/2 and 1/6 -> 1/4.

The rejecting fixtures, each of which FAILS on the unrepaired step: the two value checks, and --
the one that matters -- `check_THE_PEER_NEVER_OUT_MOVES_THE_FIGURE`, which is the property the
function exists for and which no fixture covered until now.
"""
from fractions import Fraction


import pytest

from realizer.spun_peer import (
    _PEER_FLOOR_STEP,
    _PEER_SHAPE_CYCLE,
    _peer_step,
    peer_onsets_in_bar,
)

_BAR: Fraction = Fraction(1)


def _is_note_value(v: Fraction) -> bool:
    return v.numerator == 1 and (v.denominator & (v.denominator - 1)) == 0


def check_THE_PEER_NEVER_OUT_MOVES_THE_FIGURE() -> None:
    """**THE PROPERTY THIS FUNCTION EXISTS FOR**, and the fixture that was missing.

    An earlier version of this file asserted the resolved VALUES a ruling predicted -- 1/3 -> 1/4
    and 1/6 -> 1/8 -- and passed green against an implementation that broke the piece. A fixture
    derived from a spec's expected values **cannot reject a wrong spec**; it can only reject a
    wrong implementation of one. It asked "is it a note value?" and never "does the peer still
    move slower than the figure?", which is what `_peer_step` is FOR (planner_authority.md S11.8,
    the fourth false-green generator).

    Resolving the step DOWNWARD satisfies "is a note value" and inverts this: a smaller step is a
    faster grid, so a 6-note figure got an 8-onset accompaniment -- Bob's "the accompanying voice
    out-moves the melody" restored by the very fix meant to be invisible.

    It calls `peer_onsets_in_bar` ITSELF rather than recomputing the grid. A first attempt at this
    fixture re-derived the slot count in the test and passed on the broken implementation, because
    it used one shape and omitted the figure's own strong-beat accents -- **a test that
    reimplements its subject checks the reimplementation.** Every shape in the cycle is exercised,
    since the shape is chosen by bar index and only some of them expose the inversion."""
    for bar_index in range(len(_PEER_SHAPE_CYCLE)):
        start = Fraction(bar_index)
        for fig_onsets in range(1, 33):
            fig_notes = [
                (start + Fraction(i, fig_onsets), Fraction(1, fig_onsets), 60, 1)
                for i in range(fig_onsets)
            ]
            onsets = peer_onsets_in_bar(
                bar_start=start, bar_end=start + _BAR, metre=(4, 4), fig_notes=fig_notes)
            assert len(onsets) <= fig_onsets, (
                f"bar {bar_index}, figure of {fig_onsets} notes -> {len(onsets)} peer onsets: "
                f"the accompaniment out-moves the melody, which is the defect `_peer_step` "
                f"exists to make impossible")


def check_a_three_note_figure_gets_a_NOTE_VALUE() -> None:
    """THE REJECT FIXTURE. Three notes a bar averages 1/3, which is not a note value and cannot
    be engraved. The unrepaired step returns it and the piece fails to write. It resolves UP, to
    the note value at or ABOVE the average -- fewer and slower onsets, never more."""
    got = _peer_step(bar_length=_BAR, fig_onsets=3)
    assert _is_note_value(got), f"the peer's step must be a note value, got {got}"
    assert got == Fraction(1, 2), f"1/3 must resolve UP to the half, got {got}"


def check_a_six_note_figure_gets_a_NOTE_VALUE() -> None:
    """The exact failure measured on prelude/C/1000: voice 1, bar 2, duration 1/6."""
    got = _peer_step(bar_length=_BAR, fig_onsets=6)
    assert _is_note_value(got), f"the peer's step must be a note value, got {got}"
    assert got == Fraction(1, 4), f"1/6 must resolve UP to the quarter, got {got}"


def check_every_working_figure_density_is_UNCHANGED() -> None:
    """Behaviour preservation, stated as a test rather than asserted in a commit message. Every
    dyadic average is already a note value and must be returned identically -- if any of these
    moves, the repair is a behaviour change and the ear measurement behind the peer's currency
    no longer covers it."""
    for onsets, expected in ((4, Fraction(1, 4)), (8, Fraction(1, 8)),
                             (16, _PEER_FLOOR_STEP), (32, _PEER_FLOOR_STEP)):
        got = _peer_step(bar_length=_BAR, fig_onsets=onsets)
        assert got == expected, (
            f"{onsets} figure notes must keep step {expected}, got {got} -- this cell composes "
            f"today and the repair must not touch it")


def check_the_step_NEVER_outruns_the_floor() -> None:
    """The floor is a musical bound (the peer never attacks faster than an 8th) and survives the
    change: a dense figure still floors rather than snapping below it."""
    for onsets in (16, 32, 64, 128):
        assert _peer_step(bar_length=_BAR, fig_onsets=onsets) == _PEER_FLOOR_STEP, (
            f"{onsets} figure notes must floor at {_PEER_FLOOR_STEP}")


def check_NO_figure_density_can_produce_a_non_note_value() -> None:
    """The class closed, not the instance. No note count in any plausible range may yield
    anything but a power-of-two step -- this is what makes the repair a definition rather than a
    patch for the two counts that happened to break."""
    for onsets in range(1, 65):
        got = _peer_step(bar_length=_BAR, fig_onsets=onsets)
        assert _is_note_value(got), (
            f"{onsets} figure notes produced {got}, which is not a note value")


def check_a_figure_with_NO_notes_is_REJECTED() -> None:
    """The existing guard is kept: the peer's density is bounded by the figure's, so a bar with
    no figure has nothing to bound it and must throw rather than divide by zero."""
    with pytest.raises(AssertionError, match="figure notes"):
        _peer_step(bar_length=_BAR, fig_onsets=0)
