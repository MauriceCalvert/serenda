"""The texture plan's closed vocabularies (prelude_voices.md S4.3-S4.4).

Normative closed sets read by the domain type that refuses anything else
(`common.domain_span_texture.OwnerSchedule`), the planners that build it
(`planner.device_schedule_owner`, `composition_model.prelude_arch`) and the census that proves it
against the plan (`tools/nvoice_plan_blocks.py`), so they live here per the constants law.
"""

# WHY a body bar has its owner: the rule that put the running figure in that register. One cause
# per bar; a turn is a maximal run of one (owner, cause).
#
# `spin` is the plain state spin: one carrier for the whole device, the soprano (or the drawn solo
# register), and also a trade whose contract zeroes the swap (`fixed_leaping_bass`). The design's
# first list (S4.3) named `gather` and `opening` as well; neither has a producer -- the arch's
# GATHER and HEAD are phases, and the device walk has no opening device -- so they are not in the
# set, and a planner that needs one adds it here with its producer.
OWNER_CAUSE_SWAP_TURN: str = "swap_turn"   # a carrier-swap turn (period_pair)
OWNER_CAUSE_MIGRATION: str = "migration"   # the break plan's migration run sinks the figure to the bass
OWNER_CAUSE_SOLO: str = "solo"             # a D.solo block, on the per-piece solo register (#0359)
OWNER_CAUSE_DEVELOP: str = "develop"       # a develop rosalia, soprano-led by definition
OWNER_CAUSE_SPIN: str = "spin"             # a plain state spin (or a trade with no swap)
OWNER_CAUSE_PEDAL: str = "pedal"           # a pedal device: the figure arpeggiates above the held degree
OWNER_CAUSE_PHASE: str = "phase"           # a prelude_arch phase (even_split)
OWNER_CAUSES: frozenset[str] = frozenset({
    OWNER_CAUSE_SWAP_TURN, OWNER_CAUSE_MIGRATION, OWNER_CAUSE_SOLO, OWNER_CAUSE_DEVELOP,
    OWNER_CAUSE_SPIN, OWNER_CAUSE_PEDAL, OWNER_CAUSE_PHASE,
})
