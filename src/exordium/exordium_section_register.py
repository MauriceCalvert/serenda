"""Per-voice register-band resolution for the exordium section renderer.

Which physical body each voice rides, whether it shares that body, and the
compass band that seats it. Extracted from render_exordium (M008) so the
section renderer stays a thin orchestrator; the logic is byte-identical --
these are the former render_exordium closures lifted to module level with
their inputs passed explicitly.
"""

from common.domain import Scoring
from exordium.exordium_writer import (
    SUBJECT_MIDI_CEILING,
    SUBJECT_MIDI_FLOOR,
)


def body_of(*, scoring: Scoring) -> dict[int, str]:
    """Which body each voice rides. Two voices on one body are a keyboard's
    two hands: hand redistribution within one body is performance practice
    (S001), so they keep the historic shared frame and are spaced by blind
    octave stacking -- byte-identical. A voice alone on its body is a consort
    line: it is seated in ITS OWN instrument's compass so it never stacks
    below its floor (#0079, A006)."""
    return {
        v: (inst.body or inst.name) for v, inst in scoring.assignments.items()
    }


def shares_body(*, scoring: Scoring) -> dict[int, bool]:
    """True per voice when another voice rides the same physical body."""
    bodies: dict[int, str] = body_of(scoring=scoring)
    return {
        v: sum(1 for b in bodies.values() if b == bodies[v]) > 1
        for v in scoring.assignments
    }


def own_body(*, shares: dict[int, bool], voice: int) -> bool:
    """True when this voice rides its own physical instrument (a consort
    line), so it is anchored to that instrument's compass; False when it
    shares a body (a keyboard hand), which keeps the historic frame."""
    return not shares[voice]


def band(*, scoring: Scoring, shares: dict[int, bool], voice: int) -> tuple[int, int]:
    """The register band that seats *voice*. A consort line gets its own
    instrument's planning band; a shared-body keyboard hand keeps the
    historic keyboard frame (the module defaults) the exposition has
    always used (#0079: per-voice only where bodies are distinct)."""
    if not own_body(shares=shares, voice=voice):
        return (SUBJECT_MIDI_FLOOR, SUBJECT_MIDI_CEILING)
    inst = scoring.assignments[voice]
    return (inst.planning_low(), inst.planning_high())
