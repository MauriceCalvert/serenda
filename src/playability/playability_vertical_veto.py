"""The vertical veto and the consort-compass consumers. Given a vertical --
the pitches sounding at one offset, grouped by physical body -- decide whether
each body's actuators can hold it (the Instrumentation-conditioned hook a chordal solve
calls before committing a vertical, Phase 3c). Plus the consort voice-compass
readers the seat test (#0098) consumes.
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


def vertical_veto(
    pitches_by_body: dict[str, tuple[int, ...]],
    reach_by_body: dict[str, InstrumentReach],
) -> str | None:
    """Return None if every body can hold its simultaneous pitches; else a
    reason string naming the first body that cannot (the veto). This is the
    Instrumentation-conditioned hook a chordal solve calls before committing a
    vertical (Phase 3c)."""
    for body, pitches in pitches_by_body.items():
        assert body in reach_by_body, (
            f"vertical_veto: no reach model for body {body!r}; "
            f"build reach_by_body from the scoring's bodies"
        )
        if not body_can_hold(pitches=pitches, reach=reach_by_body[body]):
            return (
                f"{body} cannot hold the simultaneity {sorted(pitches)} "
                f"on its {len(reach_by_body[body].actuators)} actuator(s)"
            )
    return None


def reach_for_bodies(bodies: frozenset[str]) -> dict[str, InstrumentReach]:
    """Load the reach model for each physical instrument (body). A body's
    name is its instrument-file stem (voice_instrument_model.md section 3), so the
    harpsichord's two hands resolve to one harpsichord.yaml."""
    return {
        body: load_instrument_reach(INSTRUMENTS_DIR / f"{body}.yaml")
        for body in bodies
    }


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


def tightest_voice_compass(instrumentation: tuple[str, ...]) -> int:
    """The semitone span of the NARROWEST voice in a consort's instrumentation (A006:
    reach the instrument through its data file).

    Each instrumentation voice rides one monophonic body whose single actuator's
    sounding range is its hard playable compass (#0074). The narrowest of
    those compasses is the binding one for a subject every voice must state:
    a subject wider than it cannot be seated in that voice at any octave
    (#0098). Each voice's compass is `hi - lo` in semitones; the subject's
    diatonic-span budget is derived from this by
    `harmony.max_diatonic_span_for_semitones`."""
    return min(hi - lo for lo, hi in voice_compasses(instrumentation=instrumentation))
