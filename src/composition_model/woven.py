"""Whether a piece is realised by the WEAVE rather than the block realizer -- the one predicate the driver
routes the body on and the imitative model reads when it plans the grid (the woven sinfonia lays its surface
after planning, so its entries' sound cannot be read at plan time, #0462). Hoisted out of `driver`."""

from common.domain import GeneratedSubjectPair, ResolvedBrief


# The woven N-voice realizer (weave_realizer_wiring) drives the 3-voice imitative genre -- the
# sinfonia -- whose drawn pair carries a certified CS2 triple. Every other genre (invention, the
# figuration Forms, ...) keeps the block realizer; the switch is per-genre by construction.
WOVEN_VOICE_COUNT: int = 3

# The weave path is ARMED: the plan-driven scheduler ``weaver.weave`` (weaver_implementation_plan.md)
# lays the raw surface, which ``weave_realise`` then breathes (grammar-rest fragmentation) and gates.
# It generalises the ear-approved ``compose_example_a`` itinerary by certification transport -- the
# replacement for the discarded arrange-only scheduler (monotony, nvoice_weave_grammar.md S3.3). The
# register adapter, deployment gate and harmonic-grid handling around it are all exercised; the final
# cadence is laid by a separate close engine, not the weave (design point 6).
WEAVE_SCHEDULER_READY: bool = True


def is_woven(*, brief: ResolvedBrief, pair: GeneratedSubjectPair | None) -> bool:
    """Whether this piece is realised by the weave: a 3-voice imitative genre whose pair carries a
    CS2 triple (the sinfonia), once the weave scheduler is armed. The pair-CS2 test keeps the switch
    honest -- a 2-voice pair, or a non-imitative model, never enters the triple-only weave path."""
    return (
        WEAVE_SCHEDULER_READY
        and brief.composition_model == "imitative"
        and brief.voice_count == WOVEN_VOICE_COUNT
        and pair is not None
        and pair.cs2_degrees is not None)
