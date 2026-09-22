"""THE NOTE THAT SOUNDS LONG TAKES THE CONSONANCE (#0508, operator ruling 2026-09-21, half one).

Blind Bob on `prelude --affect klage --seed 1001`: *"it systematically assigns consonance to the
sixteenth and dissonance to the note that actually sounds."* The rule under test is
`realizer.spun_long_note`, with the two structural rulings of 2026-09-22 that ended the first
build: (A) the snap never mints a `literal_repeat`, and (B) consonance is with the bass that
SOUNDS, not with the slot's chord tones.

Every rule here ships with the fixture it must REFUSE:

* `check_a_uniform_figure_has_no_long_note` / `..._below_the_floor_...` -- the 2026-07-13 ruling
  (snapping the fast notes flattened the subject) stays intact.
* `check_a_seventh_is_a_chord_tone_and_not_a_consonance` -- a chord tone is not enough.
* `check_a_pedal_bass_is_read_and_not_the_slot_chord` -- ruling (B): a slot chord tone a fourth
  over the sounding bass must move.
* `check_the_snap_refuses_to_mint_a_literal_repeat` -- ruling (A), seed 1018 bar 23's shape.
* `check_with_no_surviving_target_the_note_keeps_its_pitch` -- never a degraded pitch.
"""
from fractions import Fraction

import pytest

from common.domain import HarmonicSlot
from common.testing.dto_builders import a_slot
from realizer.spun_cell import RawNote
from realizer.spun_long_note import (
    consonant_rungs,
    long_indices,
    sounding_bass,
    take_the_consonance,
)
from register.skeleton import key_pos_midi

_PM = key_pos_midi("C")
_FOUR_FOUR: tuple[int, int] = (4, 4)
_16 = Fraction(1, 16)
_8 = Fraction(1, 8)
_3_16 = Fraction(3, 16)
# C-major positions: 24=F3 27=B3 28=C4(60) 29=D4 30=E4(64) 31=F4(65) 32=G4(67) 33=A4(69)
# 34=B4(71) 35=C5(72) 37=E5(76).
_C_ROOT: int = 28
_C_MAJOR: HarmonicSlot = a_slot()
# C7 in a C frame: the seventh is pitch class 10, reached sharp-side as a RAISED A (#0360).
_C7: HarmonicSlot = a_slot(chord_pcs=frozenset({0, 4, 7, 10}), raised_natural_pcs=frozenset({9}))


def _note(onset: Fraction, dur: Fraction, pos: int) -> RawNote:
    return (onset, dur, _PM(pos), (pos % 7) + 1)


def _take(notes: list[RawNote], *, slot: HarmonicSlot, base_pos: int, shortest: Fraction,
          prior: tuple[RawNote, ...] = (), figure_is_bass: bool = False,
          inst_low: int = 36, inst_high: int = 96) -> list[RawNote]:
    return take_the_consonance(
        notes=notes, shortest=shortest, slot=slot, base_pos=base_pos, pos_midi=_PM,
        under=sounding_bass(slot=slot, figure_is_bass=figure_is_bass), prior=prior,
        metre=_FOUR_FOUR, inst_low=inst_low, inst_high=inst_high)


def check_the_held_notes_of_the_922_figure_are_long() -> None:
    """BWV 922's rhythm, flick-hold-flick-hold: the two 3/16 notes are the long ones, and the
    flicks -- one of them on the barline -- are not."""
    notes = [_note(Fraction(0), _16, 35), _note(_16, _3_16, 28),
             _note(Fraction(1, 4), _16, 35), _note(Fraction(5, 16), _3_16, 28)]
    assert long_indices(notes=notes, shortest=_16) == frozenset({1, 3})


def check_a_uniform_figure_has_no_long_note() -> None:
    """REJECT: a figure of one note value has no long note, so the rule leaves it byte-identical
    (the 2026-07-13 ruling). Even a note off the chord stays."""
    notes = [_note(_16 * k, _16, 31 + k % 2) for k in range(8)]
    assert long_indices(notes=notes, shortest=_16) == frozenset()
    assert _take(list(notes), slot=_C_MAJOR, base_pos=_C_ROOT, shortest=_16) == notes


def check_a_note_below_the_vertical_floor_is_never_long() -> None:
    """REJECT: a 1/32 that is 'long' only against a 1/64 is still an ornament --
    `PIECE_VERTICAL_MIN_DURATION` floors the rule as it floors every vertical judgement."""
    notes = [_note(Fraction(0), Fraction(1, 64), 30), _note(Fraction(1, 64), Fraction(1, 32), 31)]
    assert long_indices(notes=notes, shortest=Fraction(1, 64)) == frozenset()


def check_a_seventh_is_a_chord_tone_and_not_a_consonance() -> None:
    """REJECT: over the root, C7's seventh is a chord tone and a CLASH, so it is no rung for a long
    note -- while the figure that IS the bass keeps every chord tone. The diminished fifth of a
    vii0 is refused the same way."""
    assert consonant_rungs(slot=_C7, base_pos=_C_ROOT, pos_midi=_PM, under=0) == {0, 2, 4}
    assert consonant_rungs(slot=_C7, base_pos=_C_ROOT, pos_midi=_PM, under=None) == {0, 2, 4, 5}
    vii = a_slot(root_pc=11, chord_pcs=frozenset({11, 2, 5}), numeral="vii0", function="D")
    assert consonant_rungs(slot=vii, base_pos=27, pos_midi=_PM, under=11) == {0, 2}


def check_a_long_seventh_moves_above_the_bass_and_stays_as_the_bass() -> None:
    """The long note on C7's seventh (A4, sounding B-flat): an upper figure takes the nearest
    consonance, G4; a bass figure is itself the sounding bass and keeps it."""
    notes = [_note(Fraction(0), _16, 30), _note(_16, _3_16, 33)]
    upper = _take(list(notes), slot=_C7, base_pos=_C_ROOT, shortest=_16)
    assert upper == [notes[0], _note(_16, _3_16, 32)], upper
    assert _take(list(notes), slot=_C7, base_pos=_C_ROOT, shortest=_16,
                 figure_is_bass=True) == notes


def check_a_pedal_bass_is_read_and_not_the_slot_chord() -> None:
    """RULING (B), THE REJECT FIXTURE. An F-major slot over a C PEDAL: the long F4 is the slot's
    own root, and a FOURTH over the C that sounds. Read against the slot's root it stays; read
    against the bass that sounds it must move -- to A4, the nearest chord tone consonant with C."""
    iv = a_slot(root_pc=5, chord_pcs=frozenset({5, 9, 0}), numeral="IV", function="PD")
    notes = [_note(Fraction(0), _16, 35), _note(_16, _3_16, 31)]
    assert consonant_rungs(slot=iv, base_pos=24, pos_midi=_PM, under=5) == {0, 2, 4}
    assert consonant_rungs(slot=iv, base_pos=24, pos_midi=_PM, under=0) == {2, 4}

    def snap(under: int) -> list[RawNote]:
        return take_the_consonance(
            notes=list(notes), shortest=_16, slot=iv, base_pos=24, pos_midi=_PM, under=under,
            prior=(), metre=_FOUR_FOUR, inst_low=36, inst_high=96)

    assert snap(5) == notes, "over its own root the slot's root is consonant and stays"
    assert snap(0)[1] == _note(_16, _3_16, 33), f"over the C pedal F4 must go to A4: {snap(0)}"


def check_the_spun_bass_is_the_root_above_and_the_figure_below() -> None:
    """What sounds under the spun figure: the slot's root when the figure runs above; nothing to
    read when the figure is itself the bass."""
    vi = a_slot(root_pc=9, chord_pcs=frozenset({9, 0, 4}), numeral="vi", function="T")
    assert sounding_bass(slot=vi, figure_is_bass=False) == 9
    assert sounding_bass(slot=vi, figure_is_bass=True) is None


def _group(start: Fraction, top: int) -> list[RawNote]:
    """One BWV 924a group, 1/16 1/16 1/8: E4, G4, then *top* held."""
    return [_note(start, _16, 30), _note(start + _16, _16, 32), _note(start + _8, _8, top)]


def check_the_snap_refuses_to_mint_a_literal_repeat() -> None:
    """RULING (A), THE REJECT FIXTURE -- seed 1018 bar 23's shape. Two groups E4 G4 C5 already
    sound; the third holds B4, off the chord, and its nearest consonance is C5, which would make
    it the THIRD identical copy: the checker's hard `literal_repeat`. The snap must decline C5
    and take the next target, G4. The control: with different history, C5 is taken."""
    prior = tuple(_group(Fraction(0), 35) + _group(Fraction(1, 4), 35))
    third = _group(Fraction(1, 2), 34)
    out = _take(list(third), slot=_C_MAJOR, base_pos=_C_ROOT, shortest=_16, prior=prior)
    assert out[2] == _note(Fraction(5, 8), _8, 32), f"C5 mints the third copy; got {out[2]}"
    other = tuple(_group(Fraction(0), 37) + _group(Fraction(1, 4), 37))
    free = _take(list(third), slot=_C_MAJOR, base_pos=_C_ROOT, shortest=_16, prior=other)
    assert free[2] == _note(Fraction(5, 8), _8, 35), f"no repeat at stake, C5 wins; got {free[2]}"


def check_with_no_surviving_target_the_note_keeps_its_pitch() -> None:
    """REJECT: the only rung in compass (C5) mints the repeat, so the note keeps B4 -- its own
    pitch, never a degraded one (L021/L030). G4 is below the compass and E5 above it."""
    prior = tuple(_group(Fraction(0), 35) + _group(Fraction(1, 4), 35))
    third = _group(Fraction(1, 2), 34)
    out = _take(list(third), slot=_C_MAJOR, base_pos=_C_ROOT, shortest=_16, prior=prior,
                inst_low=69, inst_high=73)
    assert out == third, out


def check_a_non_positive_shortest_throws() -> None:
    """Defensive: the rule is relative to the statement's shortest value, so a statement that
    reports none is a caller bug and is refused, never judged."""
    with pytest.raises(AssertionError, match="shortest note value"):
        long_indices(notes=[_note(Fraction(0), _16, 28)], shortest=Fraction(0))


def check_a_bass_that_is_not_a_pitch_class_throws() -> None:
    """Defensive: the sounding bass is a pitch class; a MIDI number passed by mistake is refused."""
    with pytest.raises(AssertionError, match="pitch class"):
        consonant_rungs(slot=_C_MAJOR, base_pos=_C_ROOT, pos_midi=_PM, under=48)
