"""The spun figure's strong-beat snap is CHORD-derived, not triad-derived
(planner_authority.md S11.7a, corrected 2026-08-07).

The planner plans four-note chords; the body's renderer could state three. This file pins
`snap_to_chord_tone`'s half of that -- the STRONG-BEAT snap, which pushed every accented
long note onto `_SUPPORT_OFFSETS` {0, 2, 4}.

At the time it was written the other triad assumption, `rotation_anchors`, was DEAD: the
drawn cell spanned a whole bar, so `spin_bar_figure`'s tiling loop ran once, its rotation
index never advanced and only `anchors[0]` was ever read (`device_schedule_cells
._fits_metre`, measured 2026-08-05: 1.00 statements/bar). Unit 2's ranked draw made the
rotation live and unit 3 gave it the chord's own rungs; that half is pinned by
`spun_rotation_ladder_is_chord_derived_test`. The two ladders are separate subjects and
neither file's fixtures cover the other.

Measured on prelude/C/1000: an upper figure opens on the third and walks the drawn cell
(2, 2, 1), so every bar's positions are offsets [2, 4, 6, 7] from the seated root -- third,
fifth, SEVENTH, root. Offset 6 lands on beat 3, a strong beat, at a quarter note (>=
PIECE_VERTICAL_MIN_DURATION), so the snap fired and pushed it to the root. The cell reached
the seventh in every bar and the snap deleted it in every bar: 12 of the body's
`chord_not_stated` faults, one cause.

The rejecting fixtures:

  * `check_an_undeclared_chord_pitch_class_is_REJECTED` fails if the reachability assert is
    removed -- the silent-absent-rung failure mode, which is the one this file exists to
    forbid.
  * the triad checks fail if the derivation is anything other than "which diatonic degree
    sounds a chord tone", since a hard-coded {0, 2, 4} passes them by accident but
    `check_a_seventh_chord_earns_a_SEVENTH_rung` then fails.
  * `check_the_snap_no_longer_deletes_the_seventh` fails on the triad snap, through the
    real note-maker.
"""
from fractions import Fraction

import pytest

from common.domain import GestureCell
from common.testing.dto_builders import a_slot
from realizer.spun_cell import (
    _SUPPORT_OFFSETS,
    spin_bar_figure,
)
from register.chord_snap import chord_snap_offsets
from register.skeleton import key_pos_midi

# The C-major frame every check reads in, and the diatonic position of its tonic: pos 0 is
# degree 1 of octave 0, so `_BASE` seats a C root with an octave of headroom either side.
_KEY: str = "C"
_BASE: int = 35
_PM = key_pos_midi(_KEY)

# The four-note tonic of the measured defect: C E G Bb, the lowered seventh arriving through
# the modal-mixture channel (the slot declares B natural lowered).
_C7_PCS: frozenset[int] = frozenset({0, 4, 7, 10})
_A_NATURAL_PC: int = 9
# A half-diminished vii in C -- B D F A -- reached entirely on naturals, so it needs no
# declared alteration at all and pins that the derivation is not secretly reading a quality.
_VII7_PCS: frozenset[int] = frozenset({11, 2, 5, 9})


def _offsets(*, chord_pcs: frozenset[int],
             raised: frozenset[int] = frozenset(), base_pos: int = _BASE) -> frozenset[int]:
    # There is no `lowered` parameter: the slot declares raises only (#0360).
    return chord_snap_offsets(
        slot=a_slot(chord_pcs=chord_pcs, raised_natural_pcs=raised),
        base_pos=base_pos, pos_midi=_PM)


def check_a_plain_triad_yields_EXACTLY_the_triad_offsets() -> None:
    """The byte-identity gate for the six genres that draw no quality, and for every triad
    bar of the prelude. Two diatonic degrees can never share a pitch class in a natural
    scale, so the derivation can only return the chord's own degrees -- for a triad, the
    same {0, 2, 4} the constant held."""
    for base in (_BASE - 7, _BASE, _BASE + 7):
        got = _offsets(chord_pcs=frozenset({0, 4, 7}), base_pos=base)
        assert got == frozenset(_SUPPORT_OFFSETS), (
            f"base {base}: a C triad must yield the triad offsets "
            f"{sorted(_SUPPORT_OFFSETS)}, got {sorted(got)}")


def check_a_seventh_chord_earns_a_SEVENTH_rung() -> None:
    """The change itself: the seventh is a chord tone of a seventh chord, so a strong beat
    landing on it already satisfies the diminution rule and must not be snapped away.

    The rung is at diatonic offset 5, not 6 (#0360). C7's seventh is pitch class 10, and
    sharp-side that is a RAISED A -- degree 6 of the frame -- never a lowered B. The pitch
    the figure sounds is the same B-flat either way; the DEGREE it reaches it through is
    the one the flat channel used to move, and the snap works in degrees."""
    got = _offsets(chord_pcs=_C7_PCS, raised=frozenset({_A_NATURAL_PC}))
    assert got == frozenset({0, 2, 4, 5}), (
        f"C7 must add its seventh to the triad as the RAISED SIXTH degree (offset 5), "
        f"got {sorted(got)}")


def check_an_all_NATURAL_seventh_chord_needs_no_declared_alteration() -> None:
    """vii in C is B D F A -- every tone a natural of the frame. The derivation reads which
    degree SOUNDS a chord tone, so it finds the seventh here with no alteration declared."""
    got = _offsets(chord_pcs=_VII7_PCS, base_pos=_BASE + 6)   # seated on B, degree 7
    assert got == frozenset({0, 2, 4, 6}), (
        f"a half-diminished vii seated on its own root must yield root/third/fifth/seventh, "
        f"got {sorted(got)}")


def check_a_RAISED_chord_tone_maps_back_to_its_own_degree() -> None:
    """An altered triad is still a triad. The raise is declared on the natural pc, so the
    altered tone is reached at the degree it alters and the offsets are unmoved -- which is
    why an altered triad bar must stay byte-identical too."""
    got = _offsets(chord_pcs=frozenset({0, 4, 8}), raised=frozenset({7}))
    assert got == frozenset(_SUPPORT_OFFSETS), (
        f"an augmented tonic (G raised to G#) must still yield the triad offsets, "
        f"got {sorted(got)}")


def check_an_undeclared_chord_pitch_class_is_REJECTED() -> None:
    """THE REJECT FIXTURE. A slot planning Bb while declaring no lowering names a pitch class
    no diatonic degree of the frame can reach. Inferring around it would ship the silent
    absent rung -- the failure mode this campaign has now found four times: the chord would
    simply lose a tone, quietly, and `chord_not_stated` would report it bars later with no
    trace of the cause. It must throw where the disagreement is."""
    with pytest.raises(AssertionError, match="no diatonic degree"):
        _offsets(chord_pcs=_C7_PCS)


def check_the_snap_no_longer_deletes_the_seventh() -> None:
    """The property that actually matters, through the real note-maker: the measured cell
    (2, 2, 1) opened on the THIRD, whose beat-3 note is the chord's seventh. Falsifiable on
    the triad snap, which returned the root instead."""
    cell = GestureCell(intervals=(2, 2, 1), durations=(Fraction(1, 4),) * 4)
    # The cell walks (+2, +2, +1) from its anchor, so beat 3 sits four degrees above it.
    # The seventh's rung is offset 5 sharp-side (#0360), so the anchor is the SECOND degree
    # -- the anchor is scaffolding for landing beat 3 on the seventh, which is the property.
    anchor: int = _BASE + 1
    notes = spin_bar_figure(
        cell=cell, anchors=[anchor], base_pos=_BASE, bar_start=Fraction(0),
        bar_end=Fraction(1), metre=(4, 4), pos_midi=_PM,
        snap_offsets=_offsets(chord_pcs=_C7_PCS, raised=frozenset({_A_NATURAL_PC})),
    )
    assert len(notes) == 4, f"the cell must tile the bar exactly once, got {len(notes)} notes"
    assert notes[2][2] == _PM(_BASE + 5), (
        f"beat 3 must keep the seventh {_PM(_BASE + 5)} rather than snap to a triad tone, "
        f"got {notes[2][2]}")


def check_the_triad_snap_still_pulls_a_NON_chord_tone_home() -> None:
    """The diminution rule is kept, not loosened: on a triad the same beat-3 seventh is not
    a chord tone and is still snapped. Without this the change would read as 'the snap was
    switched off', which is the misreading that would undo it."""
    cell = GestureCell(intervals=(2, 2, 1), durations=(Fraction(1, 4),) * 4)
    notes = spin_bar_figure(
        cell=cell, anchors=[_BASE + 2], base_pos=_BASE, bar_start=Fraction(0),
        bar_end=Fraction(1), metre=(4, 4), pos_midi=_PM,
        snap_offsets=_offsets(chord_pcs=frozenset({0, 4, 7})),
    )
    assert notes[2][2] == _PM(_BASE + 7), (
        f"on a plain triad beat 3 must still snap off the seventh to the root above "
        f"{_PM(_BASE + 7)}, got {notes[2][2]}")
