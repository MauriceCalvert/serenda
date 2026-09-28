"""A body's REACH: whether one player's actuators can hold a vertical (`body_can_hold`), and the
consort voices' sounding compasses the canon's seat test reads (`voice_compasses`).

What is left of the former vertical veto after the parts core's K1 (nvoice_parts.md S9.1 S91): the veto
itself, its body-name reach loader (a body is a formation id now, not an instrument-file stem) and the
narrowest-compass reader had no production caller and were deleted. These two stay beside
`playability_inner_seat.inner_seat_reach` until K8's `body_reach` absorbs them (the kept census tools and
the canon import them).
"""
from __future__ import annotations

import itertools

from common.constants import INSTRUMENTS_DIR
from playability.playability_reach_model import ActuatorReach, InstrumentReach
from playability.playability_schema_loader import load_instrument_reach


def body_can_hold(pitches: tuple[int, ...], reach: InstrumentReach) -> bool:
    """Can this physical instrument's actuators hold `pitches` together?

    Brute-force feasibility: try every assignment of pitches to actuators
    and accept if any one is legal for all actuators at once. Verticals are
    a handful of notes over one or two actuators, so the search is tiny.
    A single note is trivially holdable (the #0074 range gate owns whether
    it is in compass; this seam owns simultaneity)."""
    if len(pitches) <= 1:
        return True
    n_act: int = len(reach.actuators)
    for assignment in itertools.product(range(n_act), repeat=len(pitches)):
        groups: list[list[int]] = [[] for _ in range(n_act)]
        for pitch, act_idx in zip(pitches, assignment):
            groups[act_idx].append(pitch)
        if all(
            reach.actuators[i].can_hold(tuple(groups[i]))
            for i in range(n_act)
        ):
            return True
    return False


def voice_compasses(instrumentation: tuple[str, ...]) -> list[tuple[int, int]]:
    """The absolute (lo, hi) sounding compass of each consort voice, in instrumentation
    order (A006: reach the instrument through its data file).

    Each instrumentation voice rides one monophonic body whose single actuator's
    sounding range is its hard playable compass (#0074). The subject is stated
    in every voice (and as an octave answer), so the seat test (#0098) reads
    every voice's absolute range, not only the narrowest's width."""
    assert instrumentation, "voice_compasses: instrumentation must name at least one instrument"
    compasses: list[tuple[int, int]] = []
    for name in instrumentation:
        reach: InstrumentReach = load_instrument_reach(
            INSTRUMENTS_DIR / f"{name}.yaml"
        )
        assert len(reach.actuators) == 1, (
            f"voice_compasses: a consort voice rides ONE monophonic actuator, "
            f"but {reach.name!r} has {len(reach.actuators)}; instrumentation is for "
            f"single-line instruments"
        )
        actuator: ActuatorReach = reach.actuators[0]
        compasses.append((actuator.lo, actuator.hi))
    return compasses
