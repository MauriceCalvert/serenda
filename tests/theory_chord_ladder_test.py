"""Falsifiable tests for the re-homed harmonic-minor + chord-tone-ladder primitives.

Design step 1 / finding 0162 moved ``scale_pcs``/``degree_pc`` (+ the harmonic-minor tuple)
to ``theory.harmony_scale`` and ``chord_tone_ladder``/``seat_on_pc``/``nearest_index`` to
``theory.chord_ladder``. (``chord_pcs``/``triad``/``step_below``/``local_degree`` moved too;
they were deleted 2026-09-15 with the spun_thread renderer, their only reader.) The
behaviour trap the finding names is the minor mode: the harmonic-minor scale (raised
7th) must travel with the functions -- reusing the NATURAL-minor ``MINOR_SCALE_ST``
would silently drop every minor leading tone. Each check ships a fixture the
natural-minor mistake, or a wrong ladder/seat, would fail.
"""
import pytest

from theory.chord_ladder import chord_tone_ladder, nearest_index, seat_on_pc
from theory.harmony_scale import degree_pc, scale_pcs

# A minor = pc 9; its HARMONIC-minor scale: A B C D E F G# (G# = 8, the raised 7th).
_AM_HARMONIC: tuple[int, ...] = (9, 11, 0, 2, 4, 5, 8)


def check_scale_pcs_major():
    """Major is the plain diatonic scale. Falsifiable: a wrong offset tuple differs."""
    assert scale_pcs(0, "major") == (0, 2, 4, 5, 7, 9, 11), scale_pcs(0, "major")


def check_scale_pcs_minor_raises_the_seventh():
    """The minor path is HARMONIC minor: A minor's 7th is G# (8), NOT natural G (7).
    Falsifiable: reusing MINOR_SCALE_ST (natural) yields 7 for the 7th degree."""
    assert scale_pcs(9, "minor") == _AM_HARMONIC, scale_pcs(9, "minor")


def check_degree_pc_minor_leading_tone():
    """Degree 7 of A minor is the leading tone G# (8). Falsifiable: natural minor gives 7."""
    assert degree_pc(9, "minor", 7) == 8, degree_pc(9, "minor", 7)


def check_chord_tone_ladder_only_chord_tones_ascending():
    """The ladder is exactly the chord-tone MIDIs in the window, ascending. Falsifiable:
    a non-chord tone, or a note outside [anchor-half, anchor+half], leaks in."""
    lad = chord_tone_ladder(frozenset({0, 4, 7}), anchor=60, half=12)
    assert lad == sorted(lad), lad
    assert all(m % 12 in {0, 4, 7} for m in lad), lad
    assert all(48 <= m <= 72 for m in lad), lad
    assert 60 in lad and 48 in lad and 72 in lad, lad   # C4, C3, C5


def check_nearest_index_ties_low():
    """``nearest_index`` returns the rung nearest the anchor, ties to the lower. For a
    C-major ladder the tone nearest 62 (D) is E(64) vs C(60): both distance 2 -> the
    LOWER rung C. Falsifiable: a >= comparison would pick E."""
    lad = chord_tone_ladder(frozenset({0, 4, 7}), anchor=62, half=12)
    idx = nearest_index(lad, 62)
    assert lad[idx] == 60, (idx, lad)


def check_seat_on_pc_nearest_target():
    """``seat_on_pc`` seats on the requested pitch class nearest the target. Seating on
    G (pc 7) nearest target 70 picks G4 (67) over G3 (55). Falsifiable: a pc-blind seat
    ignores seat_pc; a target-blind seat picks the wrong octave."""
    lad = chord_tone_ladder(frozenset({0, 4, 7}), anchor=60, half=18)
    idx = seat_on_pc(lad, seat_pc=7, target=70)
    assert lad[idx] == 67, (idx, lad)
    assert lad[idx] % 12 == 7, lad[idx]


def check_seat_on_pc_rejects_non_chord_tone():
    """A pin not present on the ladder (pc 2, D, absent from a C triad) is rejected --
    a dissonant pin cannot ride the chord-tone ladder. Falsifiable: proves the guard bites."""
    lad = chord_tone_ladder(frozenset({0, 4, 7}), anchor=60, half=12)
    with pytest.raises(AssertionError, match="not a chord tone"):
        seat_on_pc(lad, seat_pc=2, target=60)
