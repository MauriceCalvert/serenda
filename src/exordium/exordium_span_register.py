"""Per-voice register-band resolution for the exordium span renderer.

Whether each voice shares its physical body, and the compass band that seats it. Extracted
from render_exordium (M008) so the span renderer stays a thin orchestrator; the logic is
byte-identical -- these are the former render_exordium closures lifted to module level with
their inputs passed explicitly. The body is the formation's performer (`Scoring.voice_bodies`,
`PartSpec.body`); a voice sharing its body is seated in the shared-body frame
(`exordium_octave.shared_body_frame`, nvoice_parts.md S10.6 item 120).
"""

from common.domain import Scoring
from exordium.exordium_octave import shared_body_frame


def shares_body(*, scoring: Scoring) -> dict[int, bool]:
    """True per voice when another voice rides the same physical body: the formation's performer
    (`Scoring.voice_bodies`). Two voices on one body are a keyboard's two hands: hand redistribution
    within one body is performance practice (S001), so they keep the shared-body frame and are spaced
    by blind octave stacking. A voice alone on its body is a consort line: it is seated in ITS OWN
    instrument's compass so it never stacks below its floor (#0079, A006)."""
    bodies: dict[int, str] = scoring.voice_bodies()
    return {
        v: sum(1 for b in bodies.values() if b == bodies[v]) > 1
        for v in scoring.assignments
    }


def own_body(*, shares: dict[int, bool], voice: int) -> bool:
    """True when this voice rides its own physical instrument (a consort
    line), so it is anchored to that instrument's compass; False when it
    shares a body (a keyboard hand), which keeps the shared-body frame."""
    return not shares[voice]


def band(*, scoring: Scoring, shares: dict[int, bool], voice: int) -> tuple[int, int]:
    """The register band that seats *voice*. A consort line gets its own
    instrument's planning band; a shared-body keyboard hand keeps the
    shared-body frame (`shared_body_frame`: the default binding's first part's
    planning band, the historic keyboard frame the exposition has always used;
    #0079: per-voice only where bodies are distinct)."""
    if not own_body(shares=shares, voice=voice):
        return shared_body_frame()
    inst = scoring.assignments[voice]
    return (inst.planning_low(), inst.planning_high())
