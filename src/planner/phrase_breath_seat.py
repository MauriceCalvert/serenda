"""The PLANNED SEAT a phrase breath's runner notes stand on (stage BR, the BR design's S4.2; L025: the register
trajectory owns every octave).

- `anchor`: a chord member at a runner window's planned seat -- `rotation(rw, shift, member)[0]`, today's kept rung
  at the window's seat moved by its bar's shift -- or None where the compass keeps no such member there. A breath's
  landing, hold and tonic are these anchors: the member may be chosen among them, an octave never.
- `same_position`: the position in a window's span coordinates sounding a given natural pitch EXACTLY -- an identity
  lookup between two spans' key maps (the approach and the landing may lie in spans of different keys), never an
  octave choice; None where the pitch is off that key's naturals.
- `raw_note`: a breath note at a position of a window's span coordinates, as the figure builders stamp one.

A breath note before it becomes a RawNote is a `Placed` -- (onset, duration, diatonic position) in its window's
coordinates -- so the clausula's steps are counted in positions, as the figure walks.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants_figuration import DIATONIC_DEGREE_COUNT
from common.domain_line_plan import RawNote
from planner.spun_runner_geometry import RunnerWindow, rotation, seat

# A breath note in its window's span coordinates: (onset, duration, diatonic position).
Placed = tuple[Fraction, Fraction, int]
# How far the identity lookup reads either side of the window's trajectory seat, in octaves: past any compass.
_LOOKUP_OCTAVES: int = 4


def anchor(rw: RunnerWindow, shift: int, member: int) -> int | None:
    """*member*'s anchor at *rw*'s planned seat moved *shift* octaves, or None where the compass keeps none."""
    got = rotation(rw, shift, member)[0]
    return got if (got - seat(rw, shift)) % DIATONIC_DEGREE_COUNT == member else None


def same_position(rw: RunnerWindow, midi: int) -> int | None:
    """The position of *rw*'s span coordinates sounding *midi*, or None where *midi* is off its key's naturals."""
    reach = _LOOKUP_OCTAVES * DIATONIC_DEGREE_COUNT
    return next((p for p in range(rw.base - reach, rw.base + reach + 1) if rw.frame.pos_midi(p) == midi), None)


def raw_note(rw: RunnerWindow, onset: Fraction, end: Fraction, pos: int) -> RawNote:
    """The RawNote sounding *rw*'s position *pos* from *onset* to *end*."""
    return onset, end - onset, rw.frame.pos_midi(pos), pos % DIATONIC_DEGREE_COUNT + 1
