"""A4 -- cross-staff flagging (notation_output.md S3.7, S9).

The intersection of A1 and A3: a beam group whose members sit on BOTH staves
is a cross-staff group -- flagged here (never revised: A1's staves and A3's
grouping stand), anchored to its first note's staff, and given a hand-set
quantised between-staves beam height (LilyPond `Beam.positions`; MusicXML
leaves slope to the renderer).
"""

from fractions import Fraction

from common.constants import NOTATION_SLOPE_CAP
from output.pitch_letters import staff_step
from output.score_types import NotatedNote

# Between-staves beam resting height, staff spaces from the anchor staff's
# middle line: below an upper-staff anchor, above a lower one. Calibrated by
# eye against rendered output (S12 deferral), pinned by the calibration test.
_BEAM_BASE: Fraction = Fraction(9, 2)


def _snap(value: Fraction, quantum: Fraction) -> Fraction:
    return Fraction(round(value / quantum)) * quantum


def flag_cross_staff(
    *,
    notes: tuple[NotatedNote, ...],
    group_of: list[int | None],
    member_of: list[int | None],
    staff: list[int],
    slope_quantum: Fraction,
) -> tuple[list[bool], list[tuple[Fraction, Fraction] | None]]:
    """(cross_staff, beam_positions) per note, positionally. A chord member (A0's `member_of`) is flagged with
    its group but never chosen as the group's first or last note: the beam's slope and anchor staff are read
    on the chord ANCHORS, the notes that carry the stems (G3d design S7.2 item 3)."""
    cross: list[bool] = [False] * len(notes)
    positions: list[tuple[Fraction, Fraction] | None] = [None] * len(notes)
    members_by_group: dict[int, list[int]] = {}
    for i, g in enumerate(group_of):
        if g is not None and not notes[i].is_rest:
            members_by_group.setdefault(g, []).append(i)
    for members in members_by_group.values():
        if len({staff[i] for i in members}) < 2:
            continue
        anchors: list[int] = [i for i in members if member_of[i] is None]
        first, last = notes[anchors[0]], notes[anchors[-1]]
        rise_spaces: Fraction = Fraction(
            staff_step(last.letter, last.octave)
            - staff_step(first.letter, first.octave), 2,
        )
        slope: Fraction = _snap(
            max(-NOTATION_SLOPE_CAP, min(NOTATION_SLOPE_CAP, rise_spaces / 2)),
            slope_quantum,
        )
        base: Fraction = -_BEAM_BASE if staff[anchors[0]] == 1 else _BEAM_BASE
        for i in members:
            cross[i] = True
            positions[i] = (base, base + slope)
    return cross, positions
