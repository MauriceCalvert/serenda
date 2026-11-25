"""The half-bar clock's mid-statement RE-FIT (prelude_break_plan.md S5.3 *B3 refit*, design (e)).

Where a chord window starts INSIDE a statement of the tiled cell -- every whole-bar cell, and a relief-
augmented half-bar cell -- the statement's notes in the new window are its literal CONTINUATION (the
positions it takes from its own opening on the chord it began on), re-fitted onto the window's chord
STRAND by strand. A running figure is an implied polyphony: BWV 855's low note under its oscillating upper
line, an alternation's axis against its moving line. Each strand keeps its own intervals and moves by one
diatonic shift onto the new chord.

Measured over the preludes slice (91 two-chord duple bars whose running voice states both halves in one
rhythm; swap dialogue in brackets): Bach transposes the second half uniformly in only 0.20 of bars (0.18)
and keeps each note's chord role in 0.27 (0.30), yet a first-half chord tone is a chord tone again in 0.90
and the second half's pulse sounds the new chord in 0.82 (0.88). One shift per strand, the smallest putting
the most pulse notes on the chord, reaches 0.87 (0.95) with the contour kept in 0.96 (0.93). The re-seat this
replaces re-opened the window's FIRST note on the chord's opening tone and ran the intervals on, so where
that note was a figure's low note or its moving line, the other strand sat a step off the chord for the rest
of the bar (Bb_1 b17-19's F5 pulse, Bb_3 b10's axis on B-flat 1, Bb_4 b17's held E-flat 5).

Determinism (A005): a pure function of the cell, the literal notes and the chord; no RNG.
"""
from collections.abc import Callable
from fractions import Fraction

from common.constants import CHROMATIC_RAISE_SEMITONES
from common.domain import GestureCell
from common.domain_line_plan import RawNote
from realizer.spun_cell import _DIATONIC_DEGREES
from register.chord_snap import figure_note_position
from realizer.spun_weave import figure_position
from register.skeleton import PosMidi

# A figure is two strands where the widest gap between its position levels is at least a fourth (three
# diatonic steps): BWV 855's low note under its upper line, BWV 846's arpeggio top over its lower pair. A
# narrower gap is one line moving by steps and thirds.
_STRAND_GAP: int = 3
# The farthest a strand moves. Within a fourth either way every diatonic position reaches a triad tone, so a
# wider search buys nothing but a register jump (Bach's notes move 2.1 steps on average at the change).
_MAX_SHIFT: int = 3
# The pulse is the grid twice the cell's shortest value -- the eighth of a sixteenth figure, the grid the
# corpus measurement read.
_PULSE_FACTOR: int = 2


def cell_strands(*, intervals: tuple[int, ...]) -> tuple[tuple[int, ...], ...]:
    """The statement's note indices grouped by the implied voice each belongs to, TOP strand first: the
    register halves where the widest gap between the cell's position levels is a fourth or more; the even and
    odd notes where every interval turns (an alternation: the axis against the line); else one strand."""
    positions: list[int] = [0]
    for step in intervals:
        positions.append(positions[-1] + step)
    levels: list[int] = sorted(set(positions))
    gap, cut = max(((hi - lo, hi) for lo, hi in zip(levels, levels[1:])), default=(0, 0))
    if gap >= _STRAND_GAP:
        return (tuple(i for i, p in enumerate(positions) if p >= cut),
                tuple(i for i, p in enumerate(positions) if p < cut))
    if len(intervals) < 2 or any(a * b >= 0 for a, b in zip(intervals, intervals[1:])):
        return (tuple(range(len(positions))),)
    even, odd = tuple(range(0, len(positions), 2)), tuple(range(1, len(positions), 2))
    even_mean: Fraction = Fraction(sum(positions[i] for i in even), len(even))
    odd_mean: Fraction = Fraction(sum(positions[i] for i in odd), len(odd))
    return (even, odd) if even_mean >= odd_mean else (odd, even)


def spanning_statement(*, cell: GestureCell, bar_start: Fraction, onset: Fraction) -> "Fraction | None":
    """The start of the statement a window opening at *onset* falls INSIDE, or None where a statement of the
    cell tiled from the barline starts exactly there."""
    span: Fraction = sum(cell.durations, Fraction(0))
    into: Fraction = (onset - bar_start) % span  # lawcheck: L028 whole-note offset folded by the whole-note statement span, one unit
    return None if into == 0 else onset - into


def refit_tail(
    *, literal: list[RawNote], cell: GestureCell, stmt_start: Fraction, bar_start: Fraction,
    base_pos: int, chord_offsets: frozenset[int], snap_offsets: "frozenset[int] | None",
    metre: tuple[int, int], pos_midi: PosMidi, inst_low: int, inst_high: int,
    held_offsets: "frozenset[int] | None" = None,
) -> list[RawNote]:
    """The literal continuation's notes (*literal*: the statement's notes inside the new window, as it tiles
    on the chord it began on) re-fitted onto the window's chord, whose diatonic offsets above *base_pos* are
    *chord_offsets*: every strand moves by its own `_strand_shift`. The strong-beat snap (*snap_offsets*, the
    elaborate path) then applies exactly as it does to a statement seated in the window, and so does the held
    clause where *held_offsets* is handed (a sectional-rhythm span, `register.chord_snap.figure_note_position`)."""
    onsets: list[Fraction] = [stmt_start + sum(cell.durations[:k], Fraction(0))
                              for k in range(len(cell.durations))]
    grid: Fraction = _PULSE_FACTOR * min(cell.durations)
    tail: list[tuple[Fraction, Fraction, int, int]] = [
        (o, d, figure_position(midi=m, degree=g, pos_midi=pos_midi), onsets.index(o))
        for o, d, m, g in literal]
    def emitted_position(onset: Fraction, duration: Fraction, position: int) -> int:
        return figure_note_position(pos=position, onset=onset, duration=duration, metre=metre, base_pos=base_pos,
                                    offsets=snap_offsets, held_offsets=held_offsets)

    shift: dict[int, int] = {}
    for rank, strand in enumerate(cell_strands(intervals=cell.intervals)):
        events = [(o, d, p) for o, d, p, k in tail if k in strand]
        members = [(o, p) for o, _, p in events]
        on_pulse: list[int] = [p for o, p in members if (o - bar_start) % grid == 0]  # lawcheck: L028 whole-note offset folded by the whole-note pulse grid, one unit
        chosen: int = _strand_shift(
            positions=[p for _o, p in members], pulse=on_pulse or [p for _o, p in members],
            base_pos=base_pos, offsets=chord_offsets, top=rank == 0, pos_midi=pos_midi,
            inst_low=inst_low, inst_high=inst_high,
            snapped=lambda step: [emitted_position(o, d, p + step) for o, d, p in events])
        shift.update({k: chosen for k in strand})
    out: list[RawNote] = []
    for o, d, p, k in tail:
        q = emitted_position(o, d, p + shift[k])
        out.append((o, d, pos_midi(q), (q % _DIATONIC_DEGREES) + 1))
    return out


def _strand_shift(
    *, positions: list[int], pulse: list[int], base_pos: int, offsets: frozenset[int], top: bool,
    pos_midi: PosMidi, inst_low: int, inst_high: int,
    snapped: Callable[[int], list[int]] | None = None,
) -> int:
    """One strand's diatonic shift: the one within `_MAX_SHIFT` putting the most *pulse* notes on the chord,
    the smallest such, and at a tie INWARD -- the top strand down, a strand below it up (Bach's top note went
    down at such a tie 17 of 18 times, his bottom note up 9 of 11 in the swap dialogue). Every shift, including zero, must keep its snapped pitches inside the compass. Non-zero shifts reserve chromatic headroom."""
    order: list[int] = sorted(range(-_MAX_SHIFT, _MAX_SHIFT + 1), key=lambda s: (abs(s), s if top else -s))
    best, best_hits = None, -1
    for s in order:
        emitted = snapped(s) if snapped is not None else [p + s for p in positions]
        ceiling = inst_high - CHROMATIC_RAISE_SEMITONES if s else inst_high
        if not all(inst_low <= pos_midi(p) <= ceiling for p in emitted):
            continue
        hits: int = sum((p + s - base_pos) % _DIATONIC_DEGREES in offsets for p in pulse)
        if hits > best_hits:
            best, best_hits = s, hits
    assert best is not None, "No chord-window strand shift keeps the snapped figure inside the instrument compass."
    return best
