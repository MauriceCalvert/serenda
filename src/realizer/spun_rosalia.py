"""The drawn cell MARCHED as a diatonic sequence -- a rosalia (the develop path).

Split out of spun_cell (M008). The cell module tiles the cell IN PLACE, each
statement re-opening on a rotation anchor of the bar's chord: a STATEMENT of the head.
This module is the other half of the develop/state pair: each successive statement opens
one diatonic step from the last, so the mined motif TRAVELS -- the fortspinnung ``follow``
device (the BWV 779 sequence) in diatonic-position space.

One further thing belongs to marching and to nothing else: the whole-octave wrap that keeps a
travelling anchor born in compass (L003). The agogic LEAN that used to sit beside it is gone
(see the note below); a develop statement now runs at the drawn cell's own rhythm, and the
figure breathes on the planner's DRAWN relief schedule instead.

Determinism (A005): integer arithmetic over the drawn cell; no RNG.
"""

from fractions import Fraction

from common.domain import GestureCell
from register.chord_snap import held_position
from register.skeleton import PosMidi
from common.domain_line_plan import RawNote
from realizer.spun_cell import _cell_positions, _statement_notes

# Each rosalia restatement steps one diatonic degree in the develop direction (a 2nd).
_ROSALIA_STEP: dict[str, int] = {"descend": -1, "ascend": 1}
# Whole-octave wraps the marching anchor may take to stay born-in-compass -- a small bound; a
# compass too narrow for the cell at all is a config error the exit guard then names (L003).
_MAX_OCTAVE_WRAPS: int = 4

# `_articulated` lived here: it lengthened each statement's LAST note to at least
# `_ARTIC_LAST = 1/8` -- "the develop motif LEANS on its last note" -- so a develop span would
# carry a rhythmic profile instead of a solid-16th ribbon. DELETED, not re-valued, for three
# reasons that all point the same way.
#
# 1. It is a HARDCODED MUSICAL PARAMETER (operator ruling: a literal encoding a rhythm decision
#    is a template, not grammar). No corpus stands behind 1/8; it is not in the L029 registry,
#    so the lawcheck never saw it.
# 2. It is a SECOND, UNDRAWN relief mechanism running beside the drawn one. `bar_rhythm_cell`
#    (spun_elaboration) already breathes the figure on the planner's DRAWN relief schedule --
#    corpus-measured at 5.14% pooled / 2.4% median of bars. This fired on every statement of
#    every develop bar: the same idea at a 100% rate with no measurement.
# 3. It BROKE the tiling. A 4x1/16 statement became 5/16, which does not divide a 4/4 bar, so a
#    develop bar laid statements at 0, 5/16, 10/16, 15/16 plus a one-note stub before the
#    barline -- an accent pattern contradicting the metre in every bar, and on the majority of
#    bars (seed 1000's D.trade block develops 12 bars of 15). The figure now tiles at the drawn
#    cell's own rhythm, and `subject_generator.spun_cell.figure_cell_request` guarantees that
#    rhythm divides the bar.
#
# What the lean was reaching for -- a develop span that is not a uniform ribbon -- is the drawn
# relief schedule's job, and rhythmic variety across the piece is development's, not a
# per-statement treatment's.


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
    window: "tuple[Fraction, Fraction] | None" = None, held: "tuple[int, frozenset[int]] | None" = None,
) -> list[RawNote]:
    """Tile the cell across [bar_start, bar_end) as a diatonic SEQUENCE -- a rosalia. Each
    successive statement opens one diatonic *step* from the last (-1 = down, +1 = up), so the
    mined motif MARCHES instead of rotating root/third/fifth in place: the fortspinnung ``follow``
    device (the BWV 779 sequence) in diatonic-position space. Each statement keeps the drawn
    cell's OWN rhythm (the agogic lean is deleted -- see the note above the step table), so a
    statement that divides the bar still divides it here. The anchor re-seats to *start_anchor*
    at each bar (this bar's chord seat) and octave-wraps to stay in compass, so the directed
    gesture stays within the bar's harmony and its instrument.

    ``window`` is ONE CHORD WINDOW of the bar (prelude_break_plan.md S5.3 B3), None for the whole
    bar -- the same contract as `spun_cell.spin_bar_figure`: the cell tiles from the barline, and
    only the statements that START inside the window are made here, the first opening on
    *start_anchor* (this window's chord) and the march running on from it. The tail of a statement
    that began in an earlier window is re-fitted by `spun_refit` (the B3 refit). The whole bar is
    the one-window case and tiles exactly as before.

    ``held`` (a span carrying a sectional rhythm): (the bar chord's root seat, its diatonic chord offsets,
    `register.chord_snap.chord_snap_offsets`) -- a note longer than a sixteenth is snapped to the chord
    (`register.chord_snap.held_position`); the sixteenths march on their literal positions. None: no snap."""
    durs: tuple[Fraction, ...] = cell.durations
    cell_span: Fraction = sum(durs, Fraction(0))
    assert cell_span > 0, f"spun cell has non-positive total duration {cell_span}"
    win_start, win_end = window if window is not None else (bar_start, bar_end)
    notes: list[RawNote] = []
    t: Fraction = bar_start
    anchor: int = start_anchor
    while t < win_end:
        stmt: list[tuple[Fraction, Fraction]] = _statement_notes(
            start=t, durations=durs, limit=bar_end)
        inside: list[tuple[Fraction, Fraction]] = (
            [(o, d) for o, d in stmt if o < win_end] if t >= win_start else [])
        t = t + cell_span
        if not inside:
            continue
        anchor = _in_compass_anchor(
            anchor=anchor, up_reach=up_reach, down_reach=down_reach,
            inst_low=inst_low, inst_high=inst_high, pos_midi=pos_midi)
        positions: list[int] = _cell_positions(
            intervals=cell.intervals, anchor_pos=anchor, onsets=[o for o, _d in inside])
        for (onset, dur), p in zip(inside, positions):
            q: int = p if held is None else held_position(pos=p, duration=dur, base_pos=held[0], offsets=held[1])
            notes.append((onset, dur, pos_midi(q), (q % 7) + 1))
        anchor = anchor + step
    return notes


def spin_bar_descend(
    *, cell: GestureCell, start_anchor: int, bar_start: Fraction, bar_end: Fraction,
    pos_midi: PosMidi, up_reach: int, down_reach: int, inst_low: int, inst_high: int,
    window: "tuple[Fraction, Fraction] | None" = None, held: "tuple[int, frozenset[int]] | None" = None,
) -> list[RawNote]:
    """A DESCENDING rosalia: each statement opens one diatonic step below the last."""
    return _spin_bar_rosalia(
        cell=cell, start_anchor=start_anchor, bar_start=bar_start, bar_end=bar_end,
        pos_midi=pos_midi, step=_ROSALIA_STEP["descend"], up_reach=up_reach,
        down_reach=down_reach, inst_low=inst_low, inst_high=inst_high, window=window, held=held)


def spin_bar_ascend(
    *, cell: GestureCell, start_anchor: int, bar_start: Fraction, bar_end: Fraction,
    pos_midi: PosMidi, up_reach: int, down_reach: int, inst_low: int, inst_high: int,
    window: "tuple[Fraction, Fraction] | None" = None, held: "tuple[int, frozenset[int]] | None" = None,
) -> list[RawNote]:
    """The MIRROR rosalia: each statement opens one diatonic step ABOVE the last, so
    D.sequence.up genuinely rises rather than folding onto D.sequence.down."""
    return _spin_bar_rosalia(
        cell=cell, start_anchor=start_anchor, bar_start=bar_start, bar_end=bar_end,
        pos_midi=pos_midi, step=_ROSALIA_STEP["ascend"], up_reach=up_reach,
        down_reach=down_reach, inst_low=inst_low, inst_high=inst_high, window=window, held=held)
