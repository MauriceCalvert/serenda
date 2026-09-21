"""Falsifiable checks for the arpeggio's slot alteration (#0504).

The point of the alteration is that the seat GATE judges the notes the renderer will write. So
the cases that must be right are the two sides of that: a slot which raises a natural must put
+1 on exactly the degrees whose natural pitch class it raises, and a slot which raises nothing
must leave the line BYTE-IDENTICAL -- a four-tuple, not a five-tuple of zeros. The second is
what keeps every diatonic episode in the corpus unchanged, and it is the easier one to break.

The rule is `counterpoint_spelling.realised_midi`'s, asked at the degree level, so these checks
also pin the two to each other: a degree whose natural pc the slot raises sounds one semitone
higher, and nothing is ever lowered (sharp-only internal spelling, #0360).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicGrid
from common.testing.dto_builders import a_slot
from counterpoint.arpeggio_alteration import altered_slice, slot_alteration_at
from theory.grid_harmony import natural_scale_pcs

_C_SCALE: tuple[int, ...] = natural_scale_pcs(key="C")      # C D E F G A B
_F_NATURAL_PC: int = 5
_W: Fraction = Fraction(1)
_Q: Fraction = Fraction(1, 4)
# (degrees, durations, pitch levels, anchor octave) -- the SliceVoice contract.
_LINE: tuple = ([2, 4, 6], [_Q, _Q, _Q], [0, 1, 2], 5)


def _grid(raised: frozenset[int]) -> HarmonicGrid:
    """A one-slot grid covering [0, 1) whose chord raises *raised*."""
    return HarmonicGrid(slots=(a_slot(
        start=Fraction(0), end=_W, local_key="C", function="D", numeral="V/V",
        root_pc=2, chord_pcs=frozenset({2, 6, 9}), raised_natural_pcs=raised),))


def check_a_raised_natural_alters_exactly_its_own_degree() -> None:
    """The repro's chord: V/V in C raises F to F#, so degree 4 sounds a semitone up and
    degrees 2 and 6 do not."""
    at = slot_alteration_at(grid=_grid(frozenset({_F_NATURAL_PC})), scale=_C_SCALE)
    assert at(Fraction(0), 4) == 1, "degree 4 is F natural, which this slot raises"
    assert at(Fraction(0), 2) == 0 and at(Fraction(0), 6) == 0
    assert at(Fraction(0), 11) == 1, "a degree above the octave wraps to its own pitch class"


def check_a_slot_that_raises_nothing_alters_nothing() -> None:
    at = slot_alteration_at(grid=_grid(frozenset()), scale=_C_SCALE)
    assert [at(Fraction(0), d) for d in range(1, 8)] == [0] * 7


def check_a_diatonic_line_stays_a_four_tuple() -> None:
    """The byte-identity guarantee: no alteration list is attached when every delta is zero."""
    at = slot_alteration_at(grid=_grid(frozenset()), scale=_C_SCALE)
    got = altered_slice(sliced=_LINE, onsets=[Fraction(0), _Q, _Q * 2],
                        start_onset=Fraction(0), alteration_at=at)
    assert got is _LINE and len(got) == 4


def check_no_alteration_callable_leaves_the_line_untouched() -> None:
    got = altered_slice(sliced=_LINE, onsets=[], start_onset=Fraction(0), alteration_at=None)
    assert got is _LINE


def check_an_altered_line_carries_its_deltas_as_the_fifth_element() -> None:
    at = slot_alteration_at(grid=_grid(frozenset({_F_NATURAL_PC})), scale=_C_SCALE)
    got = altered_slice(sliced=_LINE, onsets=[Fraction(0), _Q, _Q * 2],
                        start_onset=Fraction(0), alteration_at=at)
    assert len(got) == 5
    assert got[:4] == _LINE, "the first four elements are untouched"
    assert got[4] == [0, 1, 0], "only degree 4 is raised"


def check_the_alteration_is_read_at_the_notes_absolute_onset() -> None:
    """*onsets* are relative to the rep's start; the slot is looked up absolutely, so a line
    seated later in the piece reads the slot it actually sounds under."""
    grid = HarmonicGrid(slots=(
        a_slot(start=Fraction(0), end=_W, local_key="C", function="T", numeral="I",
                  root_pc=0, chord_pcs=frozenset({0, 4, 7}), raised_natural_pcs=frozenset()),
        a_slot(start=_W, end=_W * 2, local_key="C", function="D", numeral="V/V",
                  root_pc=2, chord_pcs=frozenset({2, 6, 9}),
                  raised_natural_pcs=frozenset({_F_NATURAL_PC})),
    ))
    at = slot_alteration_at(grid=grid, scale=_C_SCALE)
    assert at(Fraction(0), 4) == 0, "the first slot raises nothing"
    assert at(_W, 4) == 1, "the second does"
    got = altered_slice(sliced=([4, 4, 4], [_Q, _Q, _Q], [0, 0, 0], 5),
                        onsets=[Fraction(0), _Q, _Q * 2], start_onset=_W, alteration_at=at)
    assert got[4] == [1, 1, 1], "all three notes sound inside the second slot"


def check_a_misaligned_onset_list_is_refused_not_silently_truncated() -> None:
    at = slot_alteration_at(grid=_grid(frozenset()), scale=_C_SCALE)
    try:
        altered_slice(sliced=_LINE, onsets=[Fraction(0)], start_onset=Fraction(0),
                      alteration_at=at)
    except AssertionError as exc:                     # lawcheck: L001 test code is exempt
        assert "per NOTE" in str(exc)
        return
    raise AssertionError("one onset against three degrees must be refused")
