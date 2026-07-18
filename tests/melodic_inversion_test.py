"""Tests for melodic (contour) inversion of a realised diatonic line.

Ported alongside andante/motifs/writers.py's inversion demo voice. The helper
reflects the CONTOUR around the head note -- every DIATONIC interval negated (a
rising third becomes a falling third) -- and it must honour the line's EXPLICIT
pitch levels: a wide leap cannot be reconstructed from degrees alone. Inversion
is diatonic, not chromatic, so the semitone spans are NOT simply negated (a major
third up mirrors to a minor third down); the realised MIDI is pinned concretely.
"""
from __future__ import annotations

import pytest

from theory.harmony import degrees_to_midi_with_octave, melodic_inversion


def check_rising_thirds_invert_to_falling_thirds() -> None:
    """[1,3,5] rising (pl 0,2,4) mirrors to [1,6,4] falling (pl 0,-2,-4)."""
    inv_deg, inv_pls = melodic_inversion(
        degrees=[1, 3, 5], pitch_levels=[0, 2, 4], opening_degree=1,
    )
    assert inv_pls == [0, -2, -4], inv_pls
    assert inv_deg == [1, 6, 4], inv_deg


def check_realised_midi_is_the_diatonic_mirror() -> None:
    """In C major with the head on C4, [1,3,5] realises to [60,64,67] (up a major
    third, up a perfect fifth); its inversion realises to [60,57,53] (down a MINOR
    third, down a perfect fifth). The fifth mirrors to 7 semitones both ways, the
    third does NOT (4 up vs 3 down) -- the signature of a diatonic (not chromatic)
    inversion. This also exercises degrees_to_midi_with_octave's consistency assert
    on the returned (degree, pitch_level) pair."""
    subj = degrees_to_midi_with_octave(
        degrees=[1, 3, 5], pitch_levels=[0, 2, 4],
        home_key="C", opening_degree=1, opening_octave=4,
    )
    assert subj == [60, 64, 67], subj
    inv_deg, inv_pls = melodic_inversion(
        degrees=[1, 3, 5], pitch_levels=[0, 2, 4], opening_degree=1,
    )
    inv = degrees_to_midi_with_octave(
        degrees=inv_deg, pitch_levels=inv_pls,
        home_key="C", opening_degree=1, opening_octave=4,
    )
    assert inv == [60, 57, 53], inv


def check_honours_explicit_pitch_levels_not_reconstruction() -> None:
    """A rising fifth (pl +4) inverts to a falling fifth (pl -4). Reconstructing
    the level from degrees alone would read [1,5] as a falling FOURTH (the shortest
    diatonic path) and mirror the wrong interval -- this pins that the caller's
    explicit levels drive the result."""
    inv_deg, inv_pls = melodic_inversion(
        degrees=[1, 5], pitch_levels=[0, 4], opening_degree=1,
    )
    assert inv_pls == [0, -4], inv_pls
    assert inv_deg == [1, 4], inv_deg


def check_inversion_is_an_involution() -> None:
    """Inverting twice returns the original realised line."""
    degrees: list[int] = [3, 1, 4, 2]
    pls: list[int] = [0, -2, 1, -1]
    inv_deg, inv_pls = melodic_inversion(
        degrees=degrees, pitch_levels=pls, opening_degree=3,
    )
    back_deg, back_pls = melodic_inversion(
        degrees=inv_deg, pitch_levels=inv_pls, opening_degree=3,
    )
    assert back_deg == degrees, (degrees, back_deg)
    assert back_pls == pls, (pls, back_pls)


def check_non_zero_head_pitch_level_is_rejected() -> None:
    """The head is the pivot: pl[0] must be 0. A non-zero head is a caller bug and
    must fail loud, not silently mis-pivot the reflection."""
    with pytest.raises(AssertionError):
        melodic_inversion(degrees=[3, 5], pitch_levels=[1, 3], opening_degree=3)
