"""The threaded-spin per-bar figure: uniform running semiquavers riding the chord-tone
ladder, threaded across the barline by ``step_below`` and register-renewed by the band
refold.

Replaces the ``spun_gesture`` re-tile on the WHEEL spans (design 4.2, 4.5). The bar opens
ONE diatonic step out of the previous bar's last note (the unbroken thread across the
barline, not a fresh per-bar re-anchor), seats on the CURRENT chord's tone ladder, and
roves the chord by the fort model's contour in uniform semiquavers -- a genuine running
surface decoupled from the model's own note-values (the fort zone may be crotchets/quavers;
the model supplies pitch CONTOUR only, design 4.5). Bounded and safe by construction: the
rove reflects inside the ladder window, which ``refold_anchor`` keeps in compass, so the
range guard is only a net.

Determinism (A005): every pitch is a function of the model, the grid and the seat thread.
"""

from fractions import Fraction

from common.domain import GestureCell
from figuration.spun_thread_seat import LADDER_HALF, refold_anchor
from theory.chord_ladder import chord_tone_ladder, nearest_index
from theory.harmony_scale import snap_to_scale, step_below

# The running currency: uniform semiquavers (design 4.5) -- a fixed subdivision, so the
# body always has a genuine running surface whatever the fort zone's own note-values are.
THREAD_GRAIN: Fraction = Fraction(1, 16)

# A contour interval rides the chord-tone ladder as reach-scaled rungs: one rung for a
# diatonic step, two for a leap (the tower's step/leap reach); zero holds the rung.
_LEAP_RUNGS: int = 2
_STEP_RUNGS: int = 1

# Per-cycle opening rotation (ladder rungs), root/third/fifth-ward: successive contour cycles
# WITHIN a bar open on a different chord tone so they cannot come out byte-identical (a
# balanced contour nets ~0 rungs/cycle, so a plain cumulative walk would loop -- the
# literal_repeat HARD fault, design 6). Period 3, so no two consecutive cycles coincide; the
# per-bar step_below thread de-correlates across bars on top of this.
_CYCLE_ROTATION: tuple[int, ...] = (0, 2, 4)

RawMidi = tuple[Fraction, Fraction, int]   # (onset, duration, midi)


def leap_arch(cell: GestureCell) -> GestureCell:
    """A wide up-then-down ARCH twin of *cell*'s contour -- the Rameau ``pedal_leap``
    low carrier, ported from the tower's ``heads.leaping_head``. Same length and coupled
    rhythm, but every contour interval forced to a LEAP (magnitude ``_LEAP_RUNGS`` so
    ``_rung_move`` steps ``_LEAP_RUNGS`` ladder rungs), the first half ASCENDING and the
    second DESCENDING -- so the low figure sweeps the chord-tone ladder up then arches
    back (a wide broken-chord arpeggio) instead of roving stepwise. The ladder-window
    reflect (``_reflect``) still bounds it in compass, so the reach stays seat-safe.
    Deterministic (A005), a pure function of the cell."""
    n: int = len(cell.intervals)
    assert n >= 1, f"leap_arch needs a cell with >= 1 interval, got {cell!r}"
    half: int = (n + 1) // 2
    ivs: tuple[int, ...] = tuple(
        _LEAP_RUNGS if i < half else -_LEAP_RUNGS for i in range(n)
    )
    return GestureCell(intervals=ivs, durations=cell.durations)


def _rung_move(iv: int) -> int:
    """The signed ladder-rung move for one contour interval: +-1 for a diatonic step,
    +-2 for a leap (|iv| >= 2), 0 for a repeat."""
    if iv == 0:
        return 0
    return ((iv > 0) - (iv < 0)) * (_LEAP_RUNGS if abs(iv) >= 2 else _STEP_RUNGS)


def _reflect(idx: int, hi: int) -> int:
    """``idx`` reflected into ``[0, hi]`` by a triangle wave -- the rove BOUNCES off the
    ladder ends instead of plateauing on the top/bottom rung (a repeated-note plateau reads
    as dead). ``hi == 0`` (a one-rung ladder) collapses to 0. Python's modulo maps negative
    indices correctly, so a downward move past the floor bounces up."""
    if hi <= 0:
        return 0
    period: int = 2 * hi
    k: int = idx % period
    return k if k <= hi else period - k


def thread_bar_figure(
    *, model: GestureCell, pcs: frozenset[int], key_pc: int, mode: str,
    bar_start: Fraction, bar_end: Fraction, fig_low: int, fig_high: int,
    open_target: int, prev_last: int | None, invert: bool,
) -> tuple[list[RawMidi], int]:
    """One bar of the running thread. The bar's anchor threads one diatonic step below the
    previous bar's last note (or ``open_target`` at the span's open), refolded into the
    seat-safe band; the figure seats on the chord tone nearest it and roves the chord by the
    model's contour (inverted when ``invert``, the seam de-correlation) in uniform
    semiquavers. Returns the bar's notes and its last MIDI (threaded to the next bar)."""
    span: Fraction = bar_end - bar_start
    n_ratio: Fraction = span / THREAD_GRAIN
    assert n_ratio.denominator == 1, (
        f"bar length {span} is not a whole number of semiquavers ({THREAD_GRAIN})"
    )
    n: int = int(n_ratio)
    if prev_last is None:
        target: int = open_target
    else:
        target = step_below(key_pc, mode, snap_to_scale(prev_last, key_pc, mode))
    anchor: int = refold_anchor(
        target_midi=target, half=LADDER_HALF, floor=fig_low, ceil=fig_high)
    ladder: list[int] = chord_tone_ladder(pcs, anchor, LADDER_HALF)
    assert ladder, (
        f"empty chord-tone ladder for chord {sorted(pcs)} at anchor {anchor} "
        f"(window +-{LADDER_HALF}) -- the slot chord has no tone in the seat band"
    )
    contour: tuple[int, ...] = (
        tuple(-iv for iv in model.intervals) if invert else model.intervals
    )
    seat: int = nearest_index(ladder, anchor)
    top: int = len(ladder) - 1
    notes: list[RawMidi] = []
    i: int = 0
    cyc: int = 0
    while i < n:
        # Open each cycle on a rotated chord tone off the bar's threaded seat (de-correlation),
        # then ride the contour on the ladder; the reflect bounces off the ends.
        idx: int = _reflect(seat + _CYCLE_ROTATION[cyc % len(_CYCLE_ROTATION)], top)
        notes.append((bar_start + i * THREAD_GRAIN, THREAD_GRAIN, ladder[idx]))
        i += 1
        for iv in contour:
            if i >= n:
                break
            idx = _reflect(idx + _rung_move(iv), top)
            notes.append((bar_start + i * THREAD_GRAIN, THREAD_GRAIN, ladder[idx]))
            i += 1
        cyc += 1
    return notes, notes[-1][2]
