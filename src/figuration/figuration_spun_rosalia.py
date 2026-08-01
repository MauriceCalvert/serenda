"""The drawn cell MARCHED as a diatonic sequence -- a rosalia (the develop path).

Split out of figuration_spun_cell (M008). The cell module tiles the cell IN PLACE, each
statement re-opening on a rotation anchor of the bar's chord: a STATEMENT of the head.
This module is the other half of the develop/state pair: each successive statement opens
one diatonic step from the last, so the mined motif TRAVELS -- the fortspinnung ``follow``
device (the BWV 779 sequence) in diatonic-position space.

Two further things belong to marching and to nothing else: the agogic LEAN on each
statement's last note (so a develop span carries a rhythmic profile instead of a solid-16th
ribbon), and the whole-octave wrap that keeps a travelling anchor born in compass (L003).

Determinism (A005): integer arithmetic over the drawn cell; no RNG.
"""

from fractions import Fraction

from common.domain import GestureCell
from figuration._skeleton import PosMidi
from figuration.figuration_spun_cell import RawNote, _cell_positions, _statement_notes

# Each rosalia restatement steps one diatonic degree in the develop direction (a 2nd).
_ROSALIA_STEP: dict[str, int] = {"descend": -1, "ascend": 1}
_ARTIC_LAST: Fraction = Fraction(1, 8)   # the develop motif LEANS on its last note (an 8th)
# Whole-octave wraps the marching anchor may take to stay born-in-compass -- a small bound; a
# compass too narrow for the cell at all is a config error the exit guard then names (L003).
_MAX_OCTAVE_WRAPS: int = 4


def _articulated(durations: tuple[Fraction, ...]) -> tuple[Fraction, ...]:
    """The motif's rhythm with an agogic LEAN on its final note (at least an 8th), so a develop
    rosalia ARTICULATES each restatement instead of running solid 16ths -- a developed rhythm
    (a treatment), not the mined contour changed. A no-op if the last note is already long."""
    assert durations, "cannot articulate an empty rhythm"
    return durations[:-1] + (max(durations[-1], _ARTIC_LAST),)


def _in_compass_anchor(
    *, anchor: int, up_reach: int, down_reach: int, inst_low: int, inst_high: int,
    pos_midi: PosMidi,
) -> int:
    """Wrap *anchor* by whole octaves until the cell's whole reach (anchor + up_reach down to
    anchor - down_reach) fits the instrument compass, so a marching rosalia never overshoots the
    born-in-compass bound (L003): at the ceiling it drops an octave and keeps travelling, at the
    floor it leaps one. Bounded; the exit guard is the final net for a pathologically narrow
    compass."""
    a: int = anchor
    for _ in range(_MAX_OCTAVE_WRAPS):
        if pos_midi(a + up_reach) > inst_high:
            a -= 7
        elif pos_midi(a - down_reach) < inst_low:
            a += 7
        else:
            break
    return a


def _spin_bar_rosalia(
    *, cell: GestureCell, start_anchor: int, bar_start: Fraction, bar_end: Fraction,
    pos_midi: PosMidi, step: int, up_reach: int, down_reach: int, inst_low: int, inst_high: int,
) -> list[RawNote]:
    """Tile the cell across [bar_start, bar_end) as a diatonic SEQUENCE -- a rosalia. Each
    successive statement opens one diatonic *step* from the last (-1 = down, +1 = up), so the
    mined motif MARCHES instead of rotating root/third/fifth in place: the fortspinnung ``follow``
    device (the BWV 779 sequence) in diatonic-position space. Each statement is ARTICULATED (an
    agogic lean on its last note) so the develop spans carry a rhythmic profile, not a
    solid-16th ribbon. The anchor re-seats to *start_anchor* at each bar (this bar's chord seat)
    and octave-wraps to stay in compass, so the directed gesture stays within the bar's harmony
    and its instrument."""
    durs: tuple[Fraction, ...] = _articulated(cell.durations)
    cell_span: Fraction = sum(durs, Fraction(0))
    assert cell_span > 0, f"spun cell has non-positive total duration {cell_span}"
    notes: list[RawNote] = []
    t: Fraction = bar_start
    anchor: int = start_anchor
    while t < bar_end:
        anchor = _in_compass_anchor(
            anchor=anchor, up_reach=up_reach, down_reach=down_reach,
            inst_low=inst_low, inst_high=inst_high, pos_midi=pos_midi)
        stmt: list[tuple[Fraction, Fraction]] = _statement_notes(
            start=t, durations=durs, limit=bar_end)
        positions: list[int] = _cell_positions(
            intervals=cell.intervals, anchor_pos=anchor, onsets=[o for o, _d in stmt])
        for (onset, dur), p in zip(stmt, positions):
            notes.append((onset, dur, pos_midi(p), (p % 7) + 1))
        t = t + cell_span
        anchor = anchor + step
    return notes


def spin_bar_descend(
    *, cell: GestureCell, start_anchor: int, bar_start: Fraction, bar_end: Fraction,
    pos_midi: PosMidi, up_reach: int, down_reach: int, inst_low: int, inst_high: int,
) -> list[RawNote]:
    """A DESCENDING rosalia: each statement opens one diatonic step below the last."""
    return _spin_bar_rosalia(
        cell=cell, start_anchor=start_anchor, bar_start=bar_start, bar_end=bar_end,
        pos_midi=pos_midi, step=_ROSALIA_STEP["descend"], up_reach=up_reach,
        down_reach=down_reach, inst_low=inst_low, inst_high=inst_high)


def spin_bar_ascend(
    *, cell: GestureCell, start_anchor: int, bar_start: Fraction, bar_end: Fraction,
    pos_midi: PosMidi, up_reach: int, down_reach: int, inst_low: int, inst_high: int,
) -> list[RawNote]:
    """The MIRROR rosalia: each statement opens one diatonic step ABOVE the last, so
    D.sequence.up genuinely rises rather than folding onto D.sequence.down."""
    return _spin_bar_rosalia(
        cell=cell, start_anchor=start_anchor, bar_start=bar_start, bar_end=bar_end,
        pos_midi=pos_midi, step=_ROSALIA_STEP["ascend"], up_reach=up_reach,
        down_reach=down_reach, inst_low=inst_low, inst_high=inst_high)
