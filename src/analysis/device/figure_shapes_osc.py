"""The oscillate family of shape-claims (F.osc_axis / F.trill / V.turn / V.neighbour).

An OSCILLATION is a run where a single axis pitch recurs on every-other grid position (toks[i]
== toks[i+2]); the interleaved partner may be fixed (a trill) or moving (bariolage / broken-third
-- the corpus's dominant idiom, which v1's |d|<=2 filters wrongly rejected). One detector finds
the runs; a cheap deterministic sub-typer names the figure + mines the axis interval. Pure.
"""
from __future__ import annotations

import collections

from analysis.device.decorated_read import Tok
from analysis.device.figure_run import LEAP_SEMITONES

_TURN_MAX: int = 5          # a turn is a SHORT two-sided circle (<= 5 notes); longer -> a trill
_NEIGHBOUR_MAX: int = 3     # a neighbour is a single one-sided step-away-and-return (<= 3 notes)


def osc_mask(toks: tuple[Tok, ...]) -> list[bool]:
    """Per-index flag: the note takes part in an every-other-repeat (axis at i and i+2, partner
    at i+1). The primitive both the partition and `oscillation_runs` are built on."""
    n = len(toks)
    mask = [False] * n
    for i in range(n - 2):
        if toks[i].midi == toks[i + 2].midi:
            mask[i] = mask[i + 1] = mask[i + 2] = True
    return mask


def oscillation_runs(toks: tuple[Tok, ...]) -> list[list[Tok]]:
    """Maximal contiguous runs of every-other-repeat notes."""
    mask = osc_mask(toks)
    out: list[list[Tok]] = []
    cur: list[Tok] = []
    for i in range(len(toks)):
        if mask[i]:
            cur.append(toks[i])
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def axis_of(run: list[Tok]) -> int:
    """The recurring axis pitch (the most frequent midi in the run)."""
    return collections.Counter(t.midi for t in run).most_common(1)[0][0]


def axis_interval(run: list[Tok]) -> int:
    """The dominant |axis - partner| semitone interval of an oscillation run (0 if none)."""
    axis = axis_of(run)
    gaps = sorted(abs(t.midi - axis) for t in run if t.midi != axis)
    return gaps[len(gaps) // 2] if gaps else 0


def osc_subtype(run: list[Tok]) -> str:
    """Name the oscillation by its axis-partner INTERVAL first (a written-out trill is long AND
    narrow, so length must NOT override): F.osc_axis (wide = bariolage/broken-3rd), then among the
    narrow ones V.turn (short two-sided circle), V.neighbour (short one-sided return), else F.trill
    (sustained narrow alternation).

    A no-partner run (a repeated note: osc_mask fires on midi[i]==midi[i+2]) has a 0 reach and is
    routed to F.trill, whose axis_interval is a classifier-DIAGNOSTIC only (never a shipped recipe
    field -- #0293), so the 0 no longer reaches a distribution the realizer picks from. F.osc_axis
    IS defined by its axis reach, so a 0 there would be a real leak -- asserted below."""
    axis = axis_of(run)
    partners = [t.midi for t in run if t.midi != axis]
    if not partners:
        return "F.trill"
    reach = axis_interval(run)
    if reach >= LEAP_SEMITONES:
        assert reach != 0, "F.osc_axis claimed a 0-semitone reach -- a repeated-note run leaked past the partner guard (#0293)"
        return "F.osc_axis"
    two_sided = any(p > axis for p in partners) and any(p < axis for p in partners)
    if two_sided and len(run) <= _TURN_MAX:
        return "V.turn"
    if not two_sided and len(run) <= _NEIGHBOUR_MAX:
        return "V.neighbour"
    return "F.trill"
