"""Whether a piece is realised by the WEAVE rather than the block realizer -- the one predicate the driver
routes the body on and the imitative model reads when it plans the grid (the woven surface is laid after
planning, so its entries' sound cannot be read at plan time, #0462). Hoisted out of `driver`."""

from common.constants import WEAVE_LINE_COUNT
from common.domain import GeneratedSubjectPair, ResolvedBrief



# The weave path is ARMED: the plan-driven scheduler ``weaver.weave`` (weaver_implementation_plan.md)
# lays the raw surface, which ``weave_realise`` then breathes (grammar-rest fragmentation) and gates.
# It generalises the ear-approved ``compose_example_a`` itinerary by certification transport -- the
# replacement for the discarded arrange-only scheduler (monotony, nvoice_weave_grammar.md S3.3). The
# register adapter, deployment gate and harmonic-grid handling around it are all exercised; the final
# cadence is laid by a separate close engine, not the weave (design point 6).
WEAVE_SCHEDULER_READY: bool = True


def is_woven(*, brief: ResolvedBrief, pair: GeneratedSubjectPair | None) -> bool:
    """Whether this piece is realised by the weave: an imitative piece whose drawn pair carries a THREE-LINE
    complex (`GeneratedSubjectPair.line_count == WEAVE_LINE_COUNT`: the subject, CS1 and a certified CS2), once
    the weave scheduler is armed (nvoice_parts.md S10.6 item 124). The complex, not the brief's voice count,
    keys the switch: the weave realises the lines the pair carries, so a two-line pair, or a non-imitative
    model, never enters the triple-only weave path; the imitative Form is the only one the weave serves."""
    woven: bool = (
        WEAVE_SCHEDULER_READY
        and brief.composition_model == "imitative"
        and pair is not None
        and pair.line_count == WEAVE_LINE_COUNT)
    return woven
