"""realize_subject -- the single-voice subject-line render, built for the rondo_perpetuo.

Corrected 2026-09-15: the rondo_perpetuo genre and Form were excised at 5fc1bbd9, which kept this
module as a shared render capability. Nothing in src/ sets `FigurationSpec.subject_line` now, so
the `realize_broken_chord` branch that calls this module never fires.

Split out of realize_broken_chord (M008) so the arpeggio primitive stays the keyboard path and this
carries the violin's continuous melody. STATE a (transformed) subject cell at the bar's downbeat,
seated so its LOWEST note sits on the chord root and LIFTED by the plan's register octave (fitted to
the compass at source), then RUN ON scalewise to the barline in the cell's OWN rhythm -- one
continuous line (the Ronde des Lutins moto perpetuo). A BREATH bar states the cell and STOPS, leaving
a short rest. The notes are passing tones (a scale/turn), NOT chord tones, so they sound the frame
key's diatonic pitch, never a chord snap.
"""
from __future__ import annotations

from fractions import Fraction

from realizer.realize_context import RawNote, RealizeCtx
from realizer.realize_ladder import degree_of_pos

_DIATONIC_STEPS_PER_OCTAVE: int = 7    # a diatonic position rises one octave every 7 steps (skeleton)


def _cumulative(intervals: tuple[int, ...]) -> list[int]:
    """Signed diatonic positions of each note relative to the first (0, i0, i0+i1, ...)."""
    cum: list[int] = [0]
    for iv in intervals:
        cum.append(cum[-1] + iv)
    return cum


def subject_span(*, intervals: tuple[int, ...]) -> int:
    """The diatonic-position REACH of a subject statement -- max(cumulative) - min(cumulative). The
    seat reserves this so the WHOLE line (a scale run climbs, its inversion descends) is born in the
    instrument compass (L003), seated lowest-note-at-root."""
    cum = _cumulative(intervals)
    return max(cum) - min(cum)


def _first_pos(*, ctx: RealizeCtx, cum: list[int]) -> int:
    """Seat the cell lowest-note-on-root, then LIFT it by the plan's register octave -- but FIT to the
    compass at source: drop the lift while the top note would overflow inst_high (re-octave down, the
    #0298 born-in-compass pattern, never a clamp). The lowest note sits on the root (already >=
    inst_low), so lifting only raises the line."""
    root_seat: int = ctx.fig_base_pos - min(cum)
    lift: int = max(0, ctx.register_octave)
    while lift > 0 and ctx.roles.pos_midi(
        root_seat + lift * _DIATONIC_STEPS_PER_OCTAVE + max(cum)  # lawcheck: L028 diatonic positions + octaves*steps, one unit
    ) > ctx.roles.inst_high:
        lift -= 1
    return root_seat + lift * _DIATONIC_STEPS_PER_OCTAVE  # lawcheck: L028 diatonic position + octaves*steps-per-octave, one unit


def _run_on(*, ctx: RealizeCtx, cell, first_pos: int, cum: list[int],
            pos: int, onset: Fraction, out: list[RawNote]) -> None:
    """MOTO PERPETUO run-on: fill any remainder of the bar with a diatonic scale bouncing within the
    statement's compass [lo, hi] (so the line never stops and never overflows the seat), carrying the
    cell's OWN rhythm forward -- the run's note values cycle the cell's durations rather than a flat
    grain, so each bar keeps the subject's rhythmic profile instead of a monotone patter."""
    lo: int = first_pos + min(cum)
    hi: int = first_pos + max(cum)
    step: int = -1 if pos >= hi else 1
    r: int = 0
    while onset < ctx.bar_end and hi > lo:
        nxt = pos + step
        if nxt > hi or nxt < lo:
            step = -step
            nxt = pos + step
        grain: Fraction = cell.durations[r % len(cell.durations)]  # lawcheck: L028 rotation over the cell rhythm by note INDEX, an identity
        out.append((onset, min(grain, ctx.bar_end - onset), ctx.roles.pos_midi(nxt), degree_of_pos(pos=nxt)))
        onset += grain
        pos = nxt
        r += 1


def realize_subject(ctx: RealizeCtx) -> list[RawNote]:
    """State the subject cell at the downbeat (seated + register-lifted), then run on to the barline --
    unless a BREATH bar, which states then STOPS (a short rest). pack_runs' second call
    (notes_before > 0) returns [] -- the bar is already full."""
    if ctx.notes_before > 0:
        return []                                    # already filled this bar
    cell = ctx.subject_cell
    assert cell is not None, "realize_subject called with no subject_cell on the ctx"
    cum = _cumulative(cell.intervals)
    first_pos: int = _first_pos(ctx=ctx, cum=cum)
    out: list[RawNote] = []
    onset = ctx.bar_start
    pos = first_pos
    for k, c in enumerate(cum):
        if onset >= ctx.bar_end:
            break
        pos = first_pos + c
        out.append((onset, min(cell.durations[k], ctx.bar_end - onset),
                    ctx.roles.pos_midi(pos), degree_of_pos(pos=pos)))
        onset += cell.durations[k]
    if not ctx.breathe:
        _run_on(ctx=ctx, cell=cell, first_pos=first_pos, cum=cum, pos=pos, onset=onset, out=out)
    return out
