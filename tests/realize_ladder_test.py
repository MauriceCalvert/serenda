"""The realizer's chord-tone MIDI seam: the #0294 pitch snap (realize_ladder.chord_tone_midi).

The ladder chooses the DEGREE (position); this seam spells it at the chord's REAL pitch, so an
altered chord tone sounds its true pitch rather than the frame key's diatonic approximation. The
snap is a no-op on a diatonic triad, which is what keeps every existing render byte-identical.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicSlot
from realizer.realize_ladder import _snap_to_pc, chord_tone_midi


def _slot(*pcs: int, root_pc: int = 0, numeral: str = "V") -> HarmonicSlot:
    return HarmonicSlot(
        start=Fraction(0), end=Fraction(1), local_key="C", function="D",
        numeral=numeral, root_pc=root_pc, chord_pcs=frozenset(pcs),
        raised_natural_pcs=frozenset(), is_dominant_prep=False,
    )


def _identity_pos_midi(pos: int) -> int:
    """A stand-in position->MIDI map: position 0 is C4=60, one diatonic step per position over a
    C-major scale, so the seam can be tested without the full key geometry. The point of the test
    is the SNAP, not the scale, so a simple monotone diatonic map suffices."""
    _MAJOR = (0, 2, 4, 5, 7, 9, 11)
    octave, degree = divmod(pos, 7)
    return 60 + 12 * octave + _MAJOR[degree]


# --- the snap itself -------------------------------------------------------------------------

def check_snap_moves_a_pitch_to_the_nearest_member_of_a_pitch_class() -> None:
    """A diatonic G (67, pc 7) with a target pc of 8 (G#) snaps UP one semitone to 68, the nearest
    MIDI carrying that pitch class -- the raised-fifth / raised-leading-tone case."""
    assert _snap_to_pc(67, 8) == 68


def check_snap_takes_the_nearest_direction() -> None:
    """A target a semitone BELOW snaps down, not up an eleventh: a borrowed flat third."""
    assert _snap_to_pc(64, 3) == 63           # E (64) -> Eb (63), down one, not up to 75


def check_snap_is_a_noop_when_the_pitch_class_already_matches() -> None:
    """THE BYTE-NEUTRAL CASE: a pitch whose class already IS the chord tone is returned unchanged."""
    assert _snap_to_pc(67, 7) == 67


# --- chord_tone_midi over the ladder ---------------------------------------------------------

def check_chord_tone_midi_spells_an_altered_fifth_at_its_real_pitch() -> None:
    """THE #0294 FIXTURE. The fifth rung of an augmented triad (raised fifth) sounds G#, not the
    diatonic G the position alone maps to -- the exact miss that laid a non-chord tone before."""
    aug = _slot(0, 4, 8)                       # C E G# (root 0)
    midi, _pos = chord_tone_midi(base_pos=0, rung=1, slot=aug, pos_midi=_identity_pos_midi)
    assert midi % 12 == 8, f"the augmented fifth must sound G# (pc 8), got pc {midi % 12}"


def check_chord_tone_midi_is_a_noop_on_a_diatonic_triad() -> None:
    """A plain C major triad's rungs are already the diatonic pitches, so the seam returns exactly
    what `pos_midi` gives -- the guarantee that every existing broken_chord render is unchanged."""
    triad = _slot(0, 4, 7)                     # C E G
    for rung in range(4):
        midi, seam_pos = chord_tone_midi(
            base_pos=0, rung=rung, slot=triad, pos_midi=_identity_pos_midi)
        assert midi == _identity_pos_midi(seam_pos), "the snap must not move a diatonic tone"
