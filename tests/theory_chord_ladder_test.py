"""Falsifiable tests for the re-homed harmonic-minor + chord-tone-ladder primitives.

Design step 1 / finding 0162 moved ``scale_pcs``/``degree_pc``/``chord_pcs``/``triad``/
``step_below`` (+ the harmonic-minor tuple) to ``theory.harmony_scale`` and
``chord_tone_ladder``/``seat_on_pc``/``nearest_index`` to ``theory.chord_ladder``. The
behaviour trap the finding names is the minor mode: the harmonic-minor scale (raised
7th) must travel with the functions -- reusing the NATURAL-minor ``MINOR_SCALE_ST``
would silently drop every minor leading tone. Each check ships a fixture the
natural-minor mistake, or a wrong ladder/seat, would fail.
"""
import pytest

from theory.chord_ladder import chord_tone_ladder, nearest_index, seat_on_pc
from theory.harmony_scale import (
    chord_pcs,
    degree_pc,
    local_degree,
    scale_pcs,
    step_below,
    triad,
)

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


def check_chord_pcs_minor_dominant_carries_the_leading_tone():
    """The V of A minor (degree 5, E) is a MAJOR triad E-G#-B because the 7th is
    raised: pcs {4, 8, 11}, root 4. Falsifiable: natural minor gives the minor v
    E-G-B {4, 7, 11}, no leading tone."""
    pcs, root = chord_pcs(9, "minor", 5)
    assert pcs == frozenset({4, 8, 11}), sorted(pcs)
    assert root == 4, root


def check_triad_is_the_seventhless_chord():
    """``triad`` is ``chord_pcs`` without the 7th. Falsifiable: a seventh leaks in."""
    assert triad(0, "major", 1) == (frozenset({0, 4, 7}), 0), triad(0, "major", 1)


def check_step_below_semitone():
    """One diatonic step below F (pc 5) in A minor is E (a semitone). Falsifiable: a
    fixed -2 would land on D#/Eb, not a scale tone."""
    # F4 = MIDI 65; E4 = 64.
    assert step_below(9, "minor", 65) == 64, step_below(9, "minor", 65)


def check_step_below_augmented_second():
    """One diatonic step below the leading tone G# (pc 8) in A minor is F (pc 5) -- the
    augmented second, THREE semitones, read off the scale. Falsifiable: a fixed -1 or
    -2 lands on G/F#, not the true scale degree below."""
    # G#4 = MIDI 68; F4 = 65.
    assert step_below(9, "minor", 68) == 65, step_below(9, "minor", 68)


def check_step_below_rejects_non_scale_tone():
    """``step_below`` demands a scale tone. Natural G (pc 7) is NOT in A harmonic minor,
    so it is rejected -- proving the guard bites (and that the scale really is harmonic)."""
    with pytest.raises(AssertionError, match="scale tone"):
        step_below(9, "minor", 67)   # G4, pc 7 -- not in harmonic A minor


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


def check_local_degree_minor_leading_tone():
    """The MIDI->degree bridge reads G# (pc 8) as degree 7 in A minor (harmonic).
    Falsifiable: natural minor has no pc 8, so a natural-minor bridge misassigns it."""
    assert local_degree(8, 9, "minor") == 7, local_degree(8, 9, "minor")


def check_local_degree_off_scale_borrows_nearest():
    """An off-scale chromatic pc borrows the nearest degree (defined for every pitch).
    In C major, pc 1 (C#/Db) is one semitone from C(deg 1) and D(deg 2); ties to the
    lower -> degree 1. Falsifiable: an exact-only bridge throws on the chromatic tone."""
    assert local_degree(1, 0, "major") == 1, local_degree(1, 0, "major")
