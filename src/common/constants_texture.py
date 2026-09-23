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

# The TENURE LAWS a texture preset's clock may name (prelude_voices.md S4.4), each Form running
# exactly one at N=2: `period_pair` (device_schedule: the carrier swap's per-piece period) and
# `even_split` (prelude_arch: the phase bank's near-equal SPIN turns). S5's `drawn_tenure` joins
# when its producer exists.
TENURE_LAW_PERIOD_PAIR: str = "period_pair"
TENURE_LAW_EVEN_SPLIT: str = "even_split"
TENURE_LAWS: frozenset[str] = frozenset({TENURE_LAW_PERIOD_PAIR, TENURE_LAW_EVEN_SPLIT})

# What a preset REFERENCES instead of restating (RQ2, ruled 2026-09-23; L017: one home per number).
# At N=2 every value a preset needs already has a home the engine reads, so the preset names the home
# and restates nothing; S2's N=3 presets list their measured rows instead.
# - the clock's population: the device vocabulary's one swap period (base_recipes.yaml
#   `swap_period_bars` / `swap_halves_at`, with the ratio and coprime key of constants_two_voice_texture),
#   or the phase bank's turn length (constants_phase_bank_arch.SPIN_SWAP_BARS). Each law takes its own.
# - the device table (one principal family per device): the recipes' own (base_recipes.yaml
#   `figure_family`, under the contract), or the phase bank's authored families (prelude_arch).
# - the holder weights: the pedal holder's drone/walk pick (realizer.realize_companion_draw).
POPULATION_REF_DEVICE_VOCABULARY: str = "device_vocabulary"
POPULATION_REF_PHASE_BANK: str = "phase_bank"
LAW_POPULATION_REFERENCE: dict[str, str] = {
    TENURE_LAW_PERIOD_PAIR: POPULATION_REF_DEVICE_VOCABULARY,
    TENURE_LAW_EVEN_SPLIT: POPULATION_REF_PHASE_BANK,
}
DEVICE_TABLE_REFERENCES: frozenset[str] = frozenset({"base_recipes", "phase_bank"})
HOLDER_REFERENCES: frozenset[str] = frozenset({"realize_companion_draw"})
