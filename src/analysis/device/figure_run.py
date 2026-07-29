"""Shared melodic predicates + run extraction for the figure shape-classifier (item 1 / DETECT).

The building blocks the `figure_shapes` partition is built from: the step/leap tests, the
figuration-band floor, and `runs()` (maximal sub-sequences of consecutive notes whose adjacent
pairs satisfy a predicate). Pure; no RNG. `STEP_SEMITONES` REUSES the existing project constant
(one of three identical `*_STEP_SEMITONES` = 2 in common/; no fourth duplicate, L017/L002).
"""
from __future__ import annotations

from common.constants import (
    FIGURATION_DENOM_MIN,
    FRAME_DENOM_MAX,
    PIECE_LEAP_MIN_SEMITONES,
    PIECE_STEP_MAX_SEMITONES,
    FIGURE_RUN_MIN_NOTES,
)

from analysis.device.decorated_read import Tok

# These five thresholds are the inverse contract the realizer's
# `assert_run_realizes` must match (recipe_driven_realizer.md S4.0). The four
# cross-package ones are single-sourced in common/constants_piece.py so the
# realizer never imports analysis/ (A009) and never re-declares them (L002/L017);
# the local aliases keep this module's existing call sites unchanged.
STEP_SEMITONES: int = PIECE_STEP_MAX_SEMITONES   # a melodic step is <= a whole tone (2 semitones)
LEAP_SEMITONES: int = PIECE_LEAP_MIN_SEMITONES   # a leap is a minor third or wider
RUN_MIN: int = FIGURE_RUN_MIN_NOTES                # a figuration run needs >= 3 notes to count
FRAME_DENOM: int = FRAME_DENOM_MAX               # rhy denom <= 4 (quarter+) = the sustained frame
FIG_DENOM_MIN: int = FIGURATION_DENOM_MIN        # rhy denom >= 8 (8th+) = the figuration band


def interval(a: Tok, b: Tok) -> int:
    """Signed semitone interval a -> b."""
    return b.midi - a.midi


def is_step(a: Tok, b: Tok) -> bool:
    """A melodic step (1..STEP_SEMITONES semitones, either direction)."""
    return 0 < abs(interval(a, b)) <= STEP_SEMITONES


def is_leap(a: Tok, b: Tok) -> bool:
    """A melodic leap (>= LEAP_SEMITONES semitones)."""
    return abs(interval(a, b)) >= LEAP_SEMITONES


def in_figuration(t: Tok) -> bool:
    """The note sits in the figuration band (8th or faster), not the sustained frame."""
    return t.rhy_denom >= FIG_DENOM_MIN


def runs(toks: tuple[Tok, ...], ok) -> list[list[Tok]]:
    """Maximal runs of consecutive notes whose every adjacent pair satisfies ok(prev, cur)."""
    out: list[list[Tok]] = []
    cur: list[Tok] = list(toks[:1])
    for prev, t in zip(toks, toks[1:]):
        if ok(prev, t):
            cur.append(t)
        else:
            out.append(cur)
            cur = [t]
    if cur:
        out.append(cur)
    return out
