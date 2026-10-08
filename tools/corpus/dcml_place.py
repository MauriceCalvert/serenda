"""Lay a DCML score's measures AS WRITTEN on one whole-note axis that keeps the bar grid.

The canonical build reads bars off a metre map (`quantise_rebar`): bar 1 starts at 0 and every
bar after it is one signature-length on. A score's measures do not all fill a bar -- a pickup
holds 1/8 of a 6/8 bar, the measure closing a section holds the rest of it, and in five suite
movements (measured 2026-10-08: 807/5, 808/5, 811/6, 811/7, 815/5) a section's closing part-bar
is followed by a FULL bar rather than the pickup that would complete it. Laying measures end to
end would then put every later bar line mid-bar.

So each measure is placed by DCML's own `mc_offset` -- where in its notated bar it starts: at the
first point at or after the previous measure's end that sits `offset` into a bar of the grid.
A pickup (offset 5/8) lands 5/8 into bar 1, which is the padded upbeat bar a MIDI file writes; a
part-bar completing its predecessor lands right after it; a full bar after an unpaired part-bar
lands on the next bar line, the gap a rest. A metre change starts a new grid at the next bar line
of the old one. Several scores (one movement written as two DCML files, `Menuet I and II`) are
laid one after another, each from a bar line.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from dcml_movement_read import DcmlMovement


@dataclass(frozen=True)
class Layout:
    starts: dict[tuple[int, int], Fraction]          # (part, mc) -> whole notes from the origin
    metres: tuple[tuple[Fraction, int, int], ...]    # (at, num, den), the first at 0
    end: Fraction                                    # where the last measure ends


def lay_out(parts: list[DcmlMovement]) -> Layout:
    starts: dict[tuple[int, int], Fraction] = {}
    metres: list[tuple[Fraction, int, int]] = []
    clock = grid = Fraction(0)
    bar = Fraction(0)
    for part, movement in enumerate(parts):
        clock = _next_bar_line(clock, grid, bar) if bar else clock
        for mc in sorted(movement.measures):
            measure = movement.measures[mc]
            if measure.bar_len != bar or not metres or metres[-1][1:] != measure.metre:
                clock = grid = _next_bar_line(clock, grid, bar) if bar else clock
                bar = measure.bar_len
                metres.append((grid, *measure.metre))
            start = _at_offset(clock, grid, bar, measure.offset)
            starts[(part, mc)] = start
            clock = start + measure.act_dur
    return Layout(starts=starts, metres=_merged(metres), end=clock)


def _at_offset(clock: Fraction, grid: Fraction, bar: Fraction, offset: Fraction) -> Fraction:
    """The first point at or after `clock` lying `offset` into a bar of the grid from `grid`."""
    into = (clock - grid) % bar
    return clock + (offset % bar - into) % bar


def _next_bar_line(clock: Fraction, grid: Fraction, bar: Fraction) -> Fraction:
    return clock + (-(clock - grid)) % bar


def _merged(metres: list[tuple[Fraction, int, int]]) -> tuple[tuple[Fraction, int, int], ...]:
    """Drop a restatement of the metre already in force (a part repeating its signature)."""
    out: list[tuple[Fraction, int, int]] = []
    for at, num, den in metres:
        if not out or out[-1][1:] != (num, den):
            out.append((at, num, den))
    return tuple(out)
