"""The texture plan's closed vocabularies (prelude_voices.md S4.3-S4.4).

Normative closed sets read by the domain type that refuses anything else
(`common.domain_owner_schedule.OwnerSchedule`), the planners that build it
(`planner.device_schedule_owner`, `composition_model.prelude_arch`) and the census that proves it
against the plan (`tools/nvoice_plan_blocks.py`), so they live here per the constants law. Beside
them, one ruled number: R8's keyboard hand span, here until KB3 moves it into the keyboard formation's
`hand_span` (nvoice_parts.md S9.1 S47).
"""
from common.constants_figuration import (
    FIGURE_FAMILY_CORUN,
    FIGURE_FAMILY_DIALOGUE,
    FIGURE_FAMILY_GESTURE,
    FIGURE_FAMILY_LEAPBASS,
    FIGURE_FAMILY_PARALLEL,
    FIGURE_FAMILY_PEDAL,
    FIGURE_FAMILY_SUSPENSION,
    LEAD_STRATEGY_ROTATION,
)

# WHY a body bar has its owner: the rule that put the running figure in that register. One cause
# per bar; a turn is a maximal run of one (owner, cause).
#
# `spin` is the plain state spin: one carrier for the whole device, the soprano (or the drawn solo
# register), and also a trade whose contract zeroes the swap (`fixed_leaping_bass`). The design's
# first list (S4.3) named `gather` and `opening` as well; neither has a producer -- the arch's
# GATHER and HEAD are phases, and the device walk has no opening device -- so they are not in the
# set, and a planner that needs one adds it here with its producer.
OWNER_CAUSE_SWAP_TURN: str = "swap_turn"   # a carrier-swap turn (period_pair)
OWNER_CAUSE_MIGRATION: str = "migration"   # the break plan's migration run sinks the figure to the preset's part
OWNER_CAUSE_SOLO: str = "solo"             # a D.solo block, on the per-piece solo part (#0359)
OWNER_CAUSE_DEVELOP: str = "develop"       # a develop rosalia, on the preset's develop part
OWNER_CAUSE_SPIN: str = "spin"             # a plain state spin (or a trade with no swap)
OWNER_CAUSE_PEDAL: str = "pedal"           # a pedal device: the figure arpeggiates above the held degree
OWNER_CAUSE_PHASE: str = "phase"           # a prelude_arch phase (even_split)
# The imitative and woven Forms' turns (T1a, nvoice_parts.md S10.6 item 117): emitted from the entry plan by
# `planner.entry_rotation_turns` -- a part stating the subject or answer, and an episode's sequence leader.
OWNER_CAUSE_ENTRY: str = "entry"           # the part stating the subject or answer at the latest entry
OWNER_CAUSE_EPISODE: str = "episode"       # an episode's sequence leader (`EpisodeSpec.lead_voice`)
OWNER_CAUSE_SWELL: str = "swell"           # a realised swell panel: the owner held, its principal the CO-RUNNER (A3b)
OWNER_CAUSES: frozenset[str] = frozenset({
    OWNER_CAUSE_SWAP_TURN, OWNER_CAUSE_MIGRATION, OWNER_CAUSE_SOLO, OWNER_CAUSE_DEVELOP,
    OWNER_CAUSE_SPIN, OWNER_CAUSE_PEDAL, OWNER_CAUSE_PHASE, OWNER_CAUSE_ENTRY, OWNER_CAUSE_EPISODE,
    OWNER_CAUSE_SWELL,
})
# The causes whose turn runs TWO parts at once (nvoice_parts.md S4.6): a turn carries a co-owner exactly under one of
# these (`common.domain_owner_schedule`), and a texture preset may list them (`TexturePreset.co_run_causes`).
CO_RUN_CAUSES: frozenset[str] = frozenset({OWNER_CAUSE_SWELL})
# Bach's shortest co-run is two bars (863 b22-23, output/nvoice_parts/a3b/design.md S0.2): a shorter swell panel is
# no event (`planner.swell_corun`), and a phrase end on a co-run's last bar must leave this many bars running
# (`planner.phrase_breath_suit`).
CORUN_MIN_BARS: int = 2

# The TENURE LAWS a texture preset's clock may name (prelude_voices.md S4.4; nvoice_parts.md S4.2), a Form running
# a SET of them (`CompositionModel.tenure_laws`) and its preset choosing one: `period_pair` (device_schedule at
# keyboard N=2: the carrier swap's per-piece period), `even_split` (prelude_arch: the phase bank's near-equal SPIN
# turns) and `rotation` (device_schedule on a new formation, KB3.2: the longest-waiting part at the Form's own events,
# its turns the formation's tenure) -- the ONE rotation law the imitative Forms' lead strategy also names, so ONE
# constant. It supersedes S5's planned `drawn_tenure`.
TENURE_LAW_PERIOD_PAIR: str = "period_pair"
TENURE_LAW_EVEN_SPLIT: str = "even_split"
TENURE_LAW_ROTATION: str = LEAD_STRATEGY_ROTATION
TENURE_LAWS: frozenset[str] = frozenset({TENURE_LAW_PERIOD_PAIR, TENURE_LAW_EVEN_SPLIT, TENURE_LAW_ROTATION})

# The OWNER SELECTORS a texture preset names a turn's owner PART by (nvoice_parts.md S4.1), over the
# formation's own data and never a part name, so one preset serves every formation: `first_in_order` is the
# first part of the formation's part order (`upper` at a keyboard), `foundation` its one foundation part.
OWNER_SELECTOR_FIRST_IN_ORDER: str = "first_in_order"
OWNER_SELECTOR_FOUNDATION: str = "foundation"
OWNER_SELECTORS: frozenset[str] = frozenset({OWNER_SELECTOR_FIRST_IN_ORDER, OWNER_SELECTOR_FOUNDATION})

# The MARKS a planned hand-off carries into its turn (nvoice_parts.md S4.3): the incoming part rests first
# (`entry`), the outgoing one holds or rests (`yield`), the incoming restates the outgoing's last cell (`echo`).
# Planned from T1 on the new formations; at the pre-core genres they are measured and reported, never planned.
HANDOFF_MARK_ENTRY: str = "entry"
HANDOFF_MARK_YIELD: str = "yield"
HANDOFF_MARK_ECHO: str = "echo"
HANDOFF_MARKS: frozenset[str] = frozenset({HANDOFF_MARK_ENTRY, HANDOFF_MARK_YIELD, HANDOFF_MARK_ECHO})
# A mark's POLICY (KB3.3, per mark): guaranteed by its producer, or merely reported (nvoice_parts.md S4.2-S4.3).
HANDOFF_MODE_HARD: str = "hard"
HANDOFF_MODE_REPORT: str = "report"
HANDOFF_MODES: frozenset[str] = frozenset({HANDOFF_MODE_HARD, HANDOFF_MODE_REPORT})

# Whether a preset's texture closes on the held-foundation pre-cadence GATHER (a D.pedal before the close,
# composition_model.device_schedule_gather): the idiom of the prelude family, a texture fact of the preset
# (S95: it was a list of schedule-type names in code, M010).
PRE_CADENCE_GATHER_HELD_FOUNDATION: str = "held_foundation"
PRE_CADENCE_GATHER_NONE: str = "none"
PRE_CADENCE_GATHERS: frozenset[str] = frozenset({PRE_CADENCE_GATHER_HELD_FOUNDATION, PRE_CADENCE_GATHER_NONE})

# How a preset's running figure ENTERS each bar (docs/Tier3_Design/praeludium_figure_entry.md): `rotation` -- every
# bar opens on its rotation's member at the register trajectory's octave, as every texture did before 2026-09-29;
# `voice_led` -- the planner chooses each whole bar's opening member and leash-admitted octave so the figure
# crosses the barline by the smallest move (fill 1's entry, planner.spun_runner_entry). A texture fact: the figure
# of a pattern prelude arpeggiates a voice-led chord line, where a figure that restates one cell per chord rotates.
FIGURE_ENTRY_ROTATION: str = "rotation"
FIGURE_ENTRY_VOICE_LED: str = "voice_led"
FIGURE_ENTRIES: frozenset[str] = frozenset({FIGURE_ENTRY_ROTATION, FIGURE_ENTRY_VOICE_LED})
# How fill 1 CARRIES the running figure's statements (stage M1c, figure_memory.md S3.2-S3.3; A.0 R19: one value per
# preset): `line` -- every statement chosen over the part, the approved entry programme generalised
# (`planner.spun_runner_line_nodes`); `chorale` -- the arch's statements as voicings of one shape, voice-led
# (`planner.spun_runner_chorale`); `rotation` -- no carry, today's rotation (the arch while CHORALE's design stop
# stands: M1c's STATUS, 2026-10-02).
FIGURE_CARRY_LINE: str = "line"
FIGURE_CARRY_CHORALE: str = "chorale"
FIGURE_CARRY_ROTATION: str = "rotation"
FIGURE_CARRIES: frozenset[str] = frozenset({FIGURE_CARRY_LINE, FIGURE_CARRY_CHORALE, FIGURE_CARRY_ROTATION})
# The principal line's SOLVER (figure_memory.md S4.1): G stands (`greedy`: the suspension and the shadow) or L plans
# it (`planned`). Read by `common.domain_line_plan.LinePlan` and fill 2 (`planner.spun_lines`).
LINE_SOLVERS: frozenset[str] = frozenset({"greedy", "planned"})
# The PROTECTIONS L keeps, in S4.3's order, the hard D013 first: the names a protection key (the line kernel's
# `Mark`) carries (`planner.line_kernel_types`).
LINE_PROTECTIONS: tuple[str, ...] = (
    "d013", "attack", "held", "prefix", "lane", "root", "quality", "apex", "near", "direct", "xyxy", "circle",
    "seventh", "licence", "apex_leap")
# What a residual's `blocked_by` names (`common.domain_line_plan.Residual`), in the order a cure is excluded
# (`planner.line_kernel_probe`, `planner.line_kernel_cures`): the member's line notes cannot move (`fixed`: a
# suspension or shadow note, or the note a shadow's octave joins; `breath`: a phrase breath's fixed point L holds --
# a landing, a hold, the comma's leading tone, its approach note and its resolution, a step into a landing, the
# lower part's onset before its landing, stage BR's `planner.phrase_breath_held`), or no candidate the family's hard
# filters admit removes it (`compass`), or every cure is a move the speller could re-spell around (`spelling`: no
# departure, A.0 R33b); then S4.3's protections; then the domain D_d (A.0 R23); and last `trade`, where a cure passes
# every protection and L's objective declines it (it costs a member elsewhere).
LINE_BLOCKS: tuple[str, ...] = ("fixed", "breath", "compass", "spelling", *LINE_PROTECTIONS, "domain", "trade")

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
# `rotation` draws each turn from the FORMATION's own `tenure` bound (nvoice_parts.md S4.2): no swap population.
POPULATION_REF_FORMATION_TENURE: str = "formation_tenure"
LAW_POPULATION_REFERENCE: dict[str, str] = {
    TENURE_LAW_PERIOD_PAIR: POPULATION_REF_DEVICE_VOCABULARY,
    TENURE_LAW_EVEN_SPLIT: POPULATION_REF_PHASE_BANK,
    TENURE_LAW_ROTATION: POPULATION_REF_FORMATION_TENURE,
}
DEVICE_TABLE_BASE_RECIPES: str = "base_recipes"
DEVICE_TABLE_PHASE_BANK: str = "phase_bank"
DEVICE_TABLE_REFERENCES: frozenset[str] = frozenset({DEVICE_TABLE_BASE_RECIPES, DEVICE_TABLE_PHASE_BANK})
HOLDER_REFERENCES: frozenset[str] = frozenset({"realize_companion_draw"})

# A SEAT's part in a span (prelude_voices.md S4.3 SeatRole): its ROLE -- R the runner, C a companion
# line, H a held voice, T tacet -- its CLASS (the runner, the principal companion, a secondary) and its
# MATERIAL. At N=2 a span has one runner and one principal; secondaries join at S2. The material set is
# the design's closed set (`quote` removed by Q3). A T seat RESTS: its material is `rest`, and no other
# seat's is -- it is not rendered (S1.4 B1) and not scripted (B3). `dropped_after_render`, S1.0 C7's
# render-and-drop, was retired at S1.4 B1.
SEAT_ROLE_RUNNER: str = "R"
SEAT_ROLE_COMPANION: str = "C"
SEAT_ROLE_HELD: str = "H"
SEAT_ROLE_TACET: str = "T"
SEAT_ROLES: frozenset[str] = frozenset({SEAT_ROLE_RUNNER, SEAT_ROLE_COMPANION, SEAT_ROLE_HELD, SEAT_ROLE_TACET})
SEAT_CLASS_RUNNER: str = "runner"
SEAT_CLASS_PRINCIPAL: str = "principal"
SEAT_CLASS_SECONDARY: str = "secondary"
SEAT_CLASSES: frozenset[str] = frozenset({SEAT_CLASS_RUNNER, SEAT_CLASS_PRINCIPAL, SEAT_CLASS_SECONDARY})
SEAT_MATERIAL_FIGURE: str = "figure"
# A seat that RESTS, the one material of a T seat (a D.solo span's non-runner, `(T, rest)`): not rendered
# since S1.4 B1 -- the solo renders its runner alone (realizer.realize_spun_delegate) -- and not scripted
# since B3 (planner.register_script_costs_spans.tacet_nodes).
SEAT_MATERIAL_REST: str = "rest"
SEAT_MATERIALS: frozenset[str] = frozenset({
    SEAT_MATERIAL_FIGURE, "peer", "held", "suspension", "shadow", "leap", "pedal_holder", "line", "corun",
    SEAT_MATERIAL_REST,
})

# The PRINCIPAL companion's row per span FAMILY (prelude_voices.md S4.6; E, C2): its role, its material and
# the id of the strike rule its family computes at plan time (fill 2) against the fixed runner -- restated exactly
# from HEAD's families, which keep computing the rules; the plan RECORDS which one each span runs. Kept
# apart from `planner.root_pin`'s window table, which answers a different question (where the root is
# stated). A span whose family is not a row is refused by name (L021).
# - held support and suspension: every strong beat of the window and the window's start (spun_request);
# - the peer: every strong-beat runner onset, then its drawn slots, a window starting inside the bar, a
#   silent bar's downbeat (spun_peer, spun_dialogue);
# - the leaping bass: every beat; the parallel shadow: locked to the runner;
# - the pedal holder: its per-bar holder class (drone or walk, realize_companion_draw).
STRIKE_HELD: str = "strong_beats_and_window_start"
STRIKE_PEER: str = "runner_strong_onsets_and_drawn_slots"
STRIKE_LEAP: str = "every_beat"
STRIKE_SHADOW: str = "locked_to_runner"
STRIKE_PEDAL_HOLDER: str = "holder_class_per_bar"
# - the co-runner: its planned derivation at the turn's pace (output/nvoice_parts/a3b/design.md S3.2-S3.4), a
#   RUNNER's role -- the second part running at once (A3b).
STRIKE_CORUN: str = "planned_corun_pace"
PRINCIPAL_BY_FAMILY: dict[str, tuple[str, str, str]] = {
    FIGURE_FAMILY_CORUN:      (SEAT_ROLE_RUNNER, "corun", STRIKE_CORUN),
    FIGURE_FAMILY_DIALOGUE:   (SEAT_ROLE_COMPANION, "peer", STRIKE_PEER),
    FIGURE_FAMILY_GESTURE:    (SEAT_ROLE_HELD, "held", STRIKE_HELD),
    FIGURE_FAMILY_SUSPENSION: (SEAT_ROLE_HELD, "suspension", STRIKE_HELD),
    FIGURE_FAMILY_PARALLEL:   (SEAT_ROLE_COMPANION, "shadow", STRIKE_SHADOW),
    FIGURE_FAMILY_LEAPBASS:   (SEAT_ROLE_COMPANION, "leap", STRIKE_LEAP),
    FIGURE_FAMILY_PEDAL:      (SEAT_ROLE_HELD, "pedal_holder", STRIKE_PEDAL_HOLDER),
}

