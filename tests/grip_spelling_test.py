"""A grip tone's pitch is its slot window's MODE (G3d `docs/Tier3_Design/scarlatti_grips/design.md` S3.2,
`theory.grip_spelling.grip_pitch`).

The lines are spelled by today's `spell_lines`; a grip joins the form (natural or raised) its pitch class sounds in
the lines of its slot window -- the latest such line note at or before it, else the earliest after -- and otherwise the
slot's own raise rule. It can never suppress a line's raise: the lines' spelling with and without grips is the same,
where the same grip spelled INSIDE the call would rewrite the melody.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.domain import HarmonicGrid, HarmonicSlot, Note
from emission.emit import RawVoices, spell_and_emit
from theory.grid_harmony import spell_lines
from theory.grip_spelling import grip_pitch

_E: Fraction = Fraction(1, 8)


def _am_v() -> HarmonicSlot:
    """A minor's V (E G# B) over one 3/8 bar: G (pc 7) is declared raised."""
    return HarmonicSlot(start=Fraction(0), end=3 * _E, local_key="Am", function="D", numeral="V", root_pc=4,
                        chord_pcs=frozenset({4, 8, 11}), raised_natural_pcs=frozenset({7}), is_dominant_prep=False)


def _raw() -> RawVoices:
    """The RH climbs F5 -> G5 -> A5 into the V: pass 1 raises the G, pass 2 the F (the ascending submediant)."""
    return {0: [(0 * _E, _E, 77, 6), (_E, _E, 79, 7), (2 * _E, _E, 81, 1)], 1: [(0 * _E, 3 * _E, 52, 5)]}


def check_a_grip_takes_the_pass_two_raise_its_line_set() -> None:
    notes: list[Note] = spell_and_emit(raw=_raw(), harmonic_grid=HarmonicGrid(slots=(_am_v(),)),
                                       grips={0: [(0 * _E, _E, 65, 6)]})
    assert [n.pitch for n in notes if not n.grip and n.voice == 0] == [78, 80, 81], "the line spells F#5 G#5 A5"
    assert [n.pitch for n in notes if n.grip] == [66], "the grip F under the line's F# (pass 2) is previewed F#"


def check_the_lines_spell_the_same_with_and_without_grips() -> None:
    grid: HarmonicGrid = HarmonicGrid(slots=(_am_v(),))
    plain: list[Note] = spell_and_emit(raw=_raw(), harmonic_grid=grid)
    gripped: list[Note] = spell_and_emit(raw=_raw(), harmonic_grid=grid,
                                         grips={0: [(0 * _E, _E, 65, 6)], 1: [(0 * _E, 3 * _E, 59, 2)]})
    assert [n for n in gripped if not n.grip] == plain, "a line F -> G# keeps its F#: no grip moves a line"


def check_the_same_grip_inside_spell_lines_would_rewrite_the_melody() -> None:
    """Why the window mode and not one more line in the call (design.md S3.2): a grip's NATURAL F, spelled as a line,
    suppresses the melody's pass-2 F#, and the line climbs F -> G# by an augmented second."""
    grid: HarmonicGrid = HarmonicGrid(slots=(_am_v(),))
    onsets: list[Fraction] = [0 * _E, _E, 2 * _E]
    assert spell_lines(lines=[([77, 79, 81], onsets)], grid=grid) == [[78, 80, 81]]
    inside: list[list[int]] = spell_lines(lines=[([77, 79, 81], onsets), ([65], [0 * _E])], grid=grid)
    assert inside[0] == [77, 80, 81], "inside the call the grip's natural rewrites the line -- the grip channel's reason"


def check_an_octave_grip_of_a_raised_line_note_is_raised() -> None:
    window: tuple[tuple[Fraction, int, int], ...] = ((0 * _E, 77, 78), (_E, 79, 80), (2 * _E, 81, 81))
    assert grip_pitch(natural=67, onset=_E, slot=_am_v(), window_lines=window) == 68
    assert grip_pitch(natural=69, onset=2 * _E, slot=_am_v(), window_lines=window) == 69, "an unraised line: natural"


def check_the_mode_in_force_is_the_latest_at_or_before_else_the_earliest_after() -> None:
    """A line raises F ascending, then falls through F natural (the melodic minor): a grip takes the form in force."""
    slot: HarmonicSlot = HarmonicSlot(start=Fraction(0), end=6 * _E, local_key="Am", function="T", numeral="i",
                                      root_pc=9, chord_pcs=frozenset({9, 0, 4}), raised_natural_pcs=frozenset(),
                                      is_dominant_prep=False)
    window: tuple[tuple[Fraction, int, int], ...] = ((_E, 77, 78), (3 * _E, 77, 77))
    assert grip_pitch(natural=65, onset=0 * _E, slot=slot, window_lines=window) == 66, "before any: the earliest after"
    assert grip_pitch(natural=65, onset=2 * _E, slot=slot, window_lines=window) == 66, "the raise is in force"
    assert grip_pitch(natural=65, onset=3 * _E, slot=slot, window_lines=window) == 65, "at the natural: natural"
    assert grip_pitch(natural=65, onset=5 * _E, slot=slot, window_lines=window) == 65


def check_no_line_in_the_window_falls_to_the_slot_rule() -> None:
    assert grip_pitch(natural=55, onset=0 * _E, slot=_am_v(), window_lines=()) == 56, "G declared raised: G#"
    assert grip_pitch(natural=52, onset=0 * _E, slot=_am_v(), window_lines=((0 * _E, 77, 78),)) == 52, "E: natural"


def check_must_reject_a_window_line_outside_the_slot_or_unspelled() -> None:
    with pytest.raises(AssertionError, match="window_lines"):
        grip_pitch(natural=55, onset=0 * _E, slot=_am_v(), window_lines=((3 * _E, 79, 80),))
    with pytest.raises(AssertionError, match="window_lines"):
        grip_pitch(natural=55, onset=0 * _E, slot=_am_v(), window_lines=((0 * _E, 79, 81),))
    with pytest.raises(AssertionError, match="outside its slot"):
        grip_pitch(natural=55, onset=3 * _E, slot=_am_v(), window_lines=())
