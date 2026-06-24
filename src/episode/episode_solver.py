"""Diatonic second-order pathfinder for episode voice generation.

Given a rhythm grid, structural knots (pinned degrees), an existing voice,
and a cost function encoding baroque voice-leading preferences, find the
optimal pitch at every grid position.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path

import yaml

from checker.piece_checker import is_parallel_perfect_pair
from subject_generator.sg_constants import CONSONANT_INTERVAL_CLASSES
from subject_generator.harmony import diatonic_pos_to_midi, wrap_degree
from subject_generator.metre import bar_length

# ---------------------------------------------------------------------------
# Domain constants (section 1.4, 1.5)
# ---------------------------------------------------------------------------

def _dbg(msg: str) -> None:
    import sys
    print(f"[pair-diag] {msg}", file=sys.stderr)


PERFECT_INTERVAL_CLASSES: frozenset[int] = frozenset({0, 4})

TRITONE_PAIRS_MAJOR: frozenset[frozenset[int]] = frozenset({
    frozenset({4, 7}),
})
TRITONE_PAIRS_MINOR: frozenset[frozenset[int]] = frozenset({
    frozenset({2, 6}),
})

INF: float = float("inf")

# ---------------------------------------------------------------------------
# Data types (section 2)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class EpisodeKnot:
    """A structural tone the solver must pass through."""
    onset: Fraction
    degree: int
    pitch_level: int


@dataclass(frozen=True)
class ExistingVoiceGrid:
    """The other voice's degrees and pitch levels at each grid position.

    pitch_levels carry the leader's value SOUNDING AT each grid onset
    (sustain-aware resample). pre_pitch_levels, when supplied, carry the
    leader's value at its latest ATTACK strictly BEFORE each grid onset —
    the leader's vertical at the common offset immediately preceding this
    voice's attack. The parallel-perfect check reads pre_pitch_levels so
    it sees a leader move that lands between this voice's attacks (a
    figure or neighbour during a sustain); the attack-sampled
    pitch_levels alone miss it (the #0023 realised-parallel leak). None =
    fall back to the attack-sampled previous value (no behaviour change)."""
    degrees: tuple[int, ...]
    pitch_levels: tuple[int, ...]
    opening_degree: int
    is_above: bool
    pre_pitch_levels: tuple[int, ...] | None = None


@dataclass(frozen=True)
class FrozenNeighbour:
    """One frozen neighbour voice in a multi-voice solve context
    (three_voice_texture.md T1b sub-step 2). The single-voice solver
    optimises one line against ONE fixed `ExistingVoiceGrid`; the middle
    voice of a three-voice texture must be solved against the frozen OUTER
    PAIR, so `_find_path` folds every pairwise cost term (spacing, crossing,
    dissonance, parallel-perfect) over an ordered tuple of these.

    Carries the same data as `ExistingVoiceGrid` plus `reg_off`, the diatonic
    offset that brings this neighbour's pitch levels into the SOLVED voice's
    realisation frame (#0059): `neighbour.base_pos - solved.base_pos`. Register
    facts (spacing, voice-crossing) are measured on the realised positions, so
    the neighbour's pl is compared as `pl + reg_off`. Pitch-class facts
    (dissonance, parallels) go through `_pl_to_degree` and are anchor-
    independent, so they ignore `reg_off`. When the two voices share an anchor
    (`reg_off == 0`) every comparison reduces to the raw-pl one — so a context
    of one `reg_off == 0` neighbour is byte-identical to the old single
    `ExistingVoiceGrid` path (the two-voice invariant)."""
    degrees: tuple[int, ...]
    pitch_levels: tuple[int, ...]
    opening_degree: int
    is_above: bool
    pre_pitch_levels: tuple[int, ...] | None = None
    reg_off: int = 0


def _neighbour_from_existing(ev: ExistingVoiceGrid) -> FrozenNeighbour:
    """Lift the single-voice `ExistingVoiceGrid` to a one-element frozen
    context with `reg_off == 0` (shared anchor, the two-voice convention)."""
    return FrozenNeighbour(
        degrees=ev.degrees,
        pitch_levels=ev.pitch_levels,
        opening_degree=ev.opening_degree,
        is_above=ev.is_above,
        pre_pitch_levels=ev.pre_pitch_levels,
        reg_off=0,
    )


@dataclass(frozen=True)
class GridPosition:
    onset: Fraction
    duration: Fraction
    beat_strength: str
    is_knot: bool
    knot_pl: int | None
    chord_tones: frozenset[int] | None
    # Findings #0046/#0047: the diatonic degree (in the solve frame) that
    # is the leading tone of a functioning dominant sounding here, or
    # None where no dominant warrants one. Rewarded by leading_tone_bonus.
    leading_tone_degree: int | None = None


@dataclass(frozen=True)
class SolverResult:
    degrees: tuple[int, ...]
    pitch_levels: tuple[int, ...]
    total_cost: float
    cost_breakdown: tuple[dict[str, float], ...]


@dataclass(frozen=True)
class SolverConfig:
    """All tuneable parameters for the solver. Loaded from YAML (A003)."""
    step_costs: tuple[float, ...]
    step_beyond_octave_base: float
    step_beyond_octave_per: float

    contrary_bonus: float
    oblique_bonus: float
    similar_penalty: float
    direct_perfect_cost: float

    leap_no_recovery: float
    zigzag_cost: float
    pitch_return_cost: float
    run_penalty_per_step: float
    run_penalty_threshold: int

    passing_tone_cost: float
    half_resolved_cost: float
    unresolved_dissonance_cost: float
    suspension_reward: float
    suspension_zone_onset: float
    suspension_chain_reward: float
    accented_passing_cost: float
    unprepared_strong_dissonance: float
    moderate_beat_multiplier: float
    tritone_surcharge: float
    melodic_tritone_penalty: float

    spacing_critical: int
    spacing_tight: int
    ideal_spacing_low: int
    ideal_spacing_high: int
    spacing_wide: int
    cost_spacing_critical: float
    cost_spacing_tight: float
    cost_spacing_wide: float
    cost_spacing_extreme: float

    perfect_on_strong_cost: float
    non_chord_tone_cost: float
    leading_tone_bonus: float

    voice_crossing_base: float
    voice_crossing_per_step: float

    cadence_bonus: float
    cadence_onset: float

    contour_cost_per_step: float
    figure_target_cost: float

    beam_width: int
    max_run: int
    max_stasis: int
    max_spacing: int


# ---------------------------------------------------------------------------
# Config loader (section 6.2)
# ---------------------------------------------------------------------------

_DEFAULT_CONFIG_PATH: Path = (
    Path(__file__).resolve().parent.parent.parent / "data" / "episode" / "solver_config.yaml"
)


def load_solver_config(path: Path | None = None) -> SolverConfig:
    """Load solver config from YAML. Default: data/episode/solver_config.yaml."""
    p: Path = path if path is not None else _DEFAULT_CONFIG_PATH
    assert p.exists(), f"Solver config not found: {p}"
    with open(p, encoding="utf-8") as f:
        raw: dict = yaml.safe_load(f)
    return SolverConfig(
        step_costs=tuple(float(x) for x in raw["step_costs"]),
        step_beyond_octave_base=float(raw["step_beyond_octave_base"]),
        step_beyond_octave_per=float(raw["step_beyond_octave_per"]),
        contrary_bonus=float(raw["contrary_bonus"]),
        oblique_bonus=float(raw["oblique_bonus"]),
        similar_penalty=float(raw["similar_penalty"]),
        direct_perfect_cost=float(raw["direct_perfect_cost"]),
        leap_no_recovery=float(raw["leap_no_recovery"]),
        zigzag_cost=float(raw["zigzag_cost"]),
        pitch_return_cost=float(raw["pitch_return_cost"]),
        run_penalty_per_step=float(raw["run_penalty_per_step"]),
        run_penalty_threshold=int(raw["run_penalty_threshold"]),
        passing_tone_cost=float(raw["passing_tone_cost"]),
        half_resolved_cost=float(raw["half_resolved_cost"]),
        unresolved_dissonance_cost=float(raw["unresolved_dissonance_cost"]),
        suspension_reward=float(raw["suspension_reward"]),
        suspension_zone_onset=float(raw["suspension_zone_onset"]),
        suspension_chain_reward=float(raw["suspension_chain_reward"]),
        accented_passing_cost=float(raw["accented_passing_cost"]),
        unprepared_strong_dissonance=float(raw["unprepared_strong_dissonance"]),
        moderate_beat_multiplier=float(raw["moderate_beat_multiplier"]),
        tritone_surcharge=float(raw["tritone_surcharge"]),
        melodic_tritone_penalty=float(raw["melodic_tritone_penalty"]),
        spacing_critical=int(raw["spacing_critical"]),
        spacing_tight=int(raw["spacing_tight"]),
        ideal_spacing_low=int(raw["ideal_spacing_low"]),
        ideal_spacing_high=int(raw["ideal_spacing_high"]),
        spacing_wide=int(raw["spacing_wide"]),
        cost_spacing_critical=float(raw["cost_spacing_critical"]),
        cost_spacing_tight=float(raw["cost_spacing_tight"]),
        cost_spacing_wide=float(raw["cost_spacing_wide"]),
        cost_spacing_extreme=float(raw["cost_spacing_extreme"]),
        perfect_on_strong_cost=float(raw["perfect_on_strong_cost"]),
        non_chord_tone_cost=float(raw["non_chord_tone_cost"]),
        leading_tone_bonus=float(raw["leading_tone_bonus"]),
        voice_crossing_base=float(raw["voice_crossing_base"]),
        voice_crossing_per_step=float(raw["voice_crossing_per_step"]),
        cadence_bonus=float(raw["cadence_bonus"]),
        cadence_onset=float(raw["cadence_onset"]),
        contour_cost_per_step=float(raw["contour_cost_per_step"]),
        figure_target_cost=float(raw["figure_target_cost"]),
        beam_width=int(raw["beam_width"]),
        max_run=int(raw["max_run"]),
        max_stasis=int(raw["max_stasis"]),
        max_spacing=int(raw["max_spacing"]),
    )


# ---------------------------------------------------------------------------
# Pitch level / degree helpers (section 1)
# ---------------------------------------------------------------------------

def _pl_to_degree(pl: int, opening_degree: int) -> int:
    """Convert a pitch level to a 1-based diatonic degree."""
    return ((opening_degree - 1 + pl) % 7) + 1


# ---------------------------------------------------------------------------
# Beat classification (section 4.3)
# ---------------------------------------------------------------------------

def classify_beat(onset: Fraction, metre: tuple[int, int]) -> str:
    bl: Fraction = bar_length(metre=metre)
    bar_offset: Fraction = onset % bl
    if bar_offset == Fraction(0) or bar_offset == bl / 2:
        return "strong"
    beat_unit: Fraction = Fraction(1, metre[1])
    if bar_offset % beat_unit == Fraction(0):
        return "moderate"
    return "weak"


# ---------------------------------------------------------------------------
# Cost sub-functions (section 5)
# ---------------------------------------------------------------------------

def hard_constraint_cost(
    prev_prev_pl: int | None,
    prev_pl: int,
    curr_pl: int,
    leader_prev_pl: int,
    leader_curr_pl: int,
    prev_degree: int,
    curr_degree: int,
    leader_prev_degree: int,
    leader_curr_degree: int,
    config: SolverConfig,
) -> tuple[float, str]:
    # HC1: anti-stasis — no consecutive repeated pitches
    if prev_pl == curr_pl:
        return (INF, "stasis")

    # HC2: spacing ceiling
    if abs(curr_pl - leader_curr_pl) > config.max_spacing:
        return (INF, "spacing_ceiling")

    # Compute motion for both voices
    f_dir: int = curr_pl - prev_pl
    l_dir: int = leader_curr_pl - leader_prev_pl
    both_move: bool = f_dir != 0 and l_dir != 0

    # HC3: parallel perfects
    if both_move:
        prev_iv: int = (prev_degree - leader_prev_degree) % 7
        curr_iv: int = (curr_degree - leader_curr_degree) % 7
        if (
            prev_iv in PERFECT_INTERVAL_CLASSES
            and curr_iv in PERFECT_INTERVAL_CLASSES
            and prev_iv == curr_iv
            and (f_dir > 0) == (l_dir > 0)
        ):
            return (INF, "parallel_perfects")

    # HC6: similar-motion leaps into perfect consonance
    if both_move and (f_dir > 0) == (l_dir > 0):
        f_step: int = abs(f_dir)
        l_step: int = abs(l_dir)
        if f_step >= 2 and l_step >= 2:
            curr_iv_hc6: int = (curr_degree - leader_curr_degree) % 7
            if curr_iv_hc6 in PERFECT_INTERVAL_CLASSES:
                return (INF, "similar_leaps_into_perfect")

    # HC7: strong-beat parallels (same perfect interval on consecutive
    # strong/moderate beats separated by one weak beat)
    # This requires beat-strength context not available here; handled
    # in the transition_cost wrapper which has grid context.

    return (0.0, "")


def step_cost(
    prev_pl: int,
    curr_pl: int,
    config: SolverConfig,
) -> float:
    step: int = abs(curr_pl - prev_pl)
    if step < len(config.step_costs):
        return config.step_costs[step]
    return config.step_beyond_octave_base + config.step_beyond_octave_per * (step - 7)


def motion_cost(
    prev_follower_pl: int,
    curr_follower_pl: int,
    prev_leader_pl: int,
    curr_leader_pl: int,
    config: SolverConfig,
) -> float:
    f_dir: int = curr_follower_pl - prev_follower_pl
    l_dir: int = curr_leader_pl - prev_leader_pl
    if f_dir * l_dir < 0:
        return config.contrary_bonus
    if f_dir == 0 or l_dir == 0:
        return config.oblique_bonus
    return config.similar_penalty


def direct_perfect_cost(
    prev_follower_pl: int,
    curr_follower_pl: int,
    prev_leader_pl: int,
    curr_leader_pl: int,
    curr_follower_degree: int,
    curr_leader_degree: int,
    config: SolverConfig,
) -> float:
    f_dir: int = curr_follower_pl - prev_follower_pl
    l_dir: int = curr_leader_pl - prev_leader_pl
    if f_dir == 0 or l_dir == 0:
        return 0.0
    if f_dir * l_dir < 0:
        return 0.0
    arrival_iv: int = (curr_follower_degree - curr_leader_degree) % 7
    if arrival_iv in PERFECT_INTERVAL_CLASSES:
        return config.direct_perfect_cost
    return 0.0


def leap_recovery_cost(
    prev_prev_pl: int | None,
    prev_pl: int,
    curr_pl: int,
    config: SolverConfig,
) -> float:
    if prev_prev_pl is None:
        return 0.0
    prev_step: int = abs(prev_pl - prev_prev_pl)
    if prev_step < 2:
        return 0.0
    curr_step: int = abs(curr_pl - prev_pl)
    if curr_step != 1:
        return config.leap_no_recovery
    prev_dir: int = prev_pl - prev_prev_pl
    curr_dir: int = curr_pl - prev_pl
    if (prev_dir > 0) != (curr_dir > 0):
        return 0.0
    return config.leap_no_recovery


def zigzag_cost(
    prev_prev_pl: int | None,
    prev_pl: int,
    curr_pl: int,
    config: SolverConfig,
) -> float:
    if prev_prev_pl is None:
        return 0.0
    step_a: int = abs(prev_pl - prev_prev_pl)
    step_b: int = abs(curr_pl - prev_pl)
    if step_a != 1 or step_b != 1:
        return 0.0
    dir_a: int = prev_pl - prev_prev_pl
    dir_b: int = curr_pl - prev_pl
    if dir_a == 0 or dir_b == 0:
        return 0.0
    if (dir_a > 0) != (dir_b > 0):
        return config.zigzag_cost
    return 0.0


def melodic_tritone_penalty(
    prev_prev_pl: int | None,
    prev_pl: int,
    curr_pl: int,
    prev_prev_degree: int | None,
    prev_degree: int,
    mode: str,
    config: SolverConfig,
) -> float:
    """#0062/#0063: price an EXPOSED melodic tritone -- a direct 4<->7
    (major) / 2<->6 (minor) leap, the mode's augmented 4th / diminished 5th,
    that is NOT resolved by step. The tritone leap is prev_prev -> prev; the
    exit is prev -> curr. A tritone filled in by step, or one resolved by
    step on exit, is idiomatic and pays nothing; only the leap-isolated,
    step-unresolved tritone -- the clumsy clang the M0 sixth listening flagged
    (seed 42 bar 16, C5->F#5 in G) -- is surcharged.

    Must live in BOTH melodic-cost paths (`_find_path` solo/leader and
    `_voice_melodic_cost` pair/follower): a term in one alone is corpus-inert
    for any subject whose offending tritone sits in the other voice -- the
    single-cost-path trap that made the prior attempts read as 'inert'
    (#0062, 2026-06-20).

    Wire-but-zeroed: 0.0 by default, armed and calibrated by ear in the lab.
    The threshold is 'ear-sized', not derivable -- a blanket melodic-tritone
    ban perturbs the liked seeds (13/3331), so it must close on an audition,
    not a sweep (no-default-without-audition rule)."""
    if config.melodic_tritone_penalty == 0.0:
        return 0.0
    if prev_prev_pl is None or prev_prev_degree is None:
        return 0.0
    # The tritone must be a direct adjacent leap (a fourth or a fifth);
    # a compound / octave-displaced tritone is a SEPARATE lever (the
    # figure-target / register pull, #0062), not this term.
    leg: int = abs(prev_pl - prev_prev_pl)
    if leg not in (3, 4):
        return 0.0
    tritone_set: frozenset[frozenset[int]] = (
        TRITONE_PAIRS_MAJOR if mode == "major" else TRITONE_PAIRS_MINOR
    )
    if frozenset({prev_prev_degree, prev_degree}) not in tritone_set:
        return 0.0
    # Resolved by step on exit (either direction) -> idiomatic, no surcharge.
    if abs(curr_pl - prev_pl) == 1:
        return 0.0
    return config.melodic_tritone_penalty


def pitch_return_cost(
    prev_prev_pl: int | None,
    curr_pl: int,
    config: SolverConfig,
) -> float:
    if prev_prev_pl is not None and curr_pl == prev_prev_pl:
        return config.pitch_return_cost
    return 0.0


def run_penalty(
    run_count: int,
    config: SolverConfig,
) -> float:
    if run_count > config.run_penalty_threshold:
        return config.run_penalty_per_step * (run_count - config.run_penalty_threshold)
    return 0.0


def dissonance_at_departure(
    follower_degree: int,
    leader_degree: int,
    beat_strength: str,
    approach_pl: int | None,
    departure_pl: int,
    follower_pl: int,
    leader_pl: int,
    mode: str,
    config: SolverConfig,
) -> float:
    interval: int = (follower_degree - leader_degree) % 7

    # Tritone check
    tritone_set: frozenset[frozenset[int]] = (
        TRITONE_PAIRS_MAJOR if mode == "major" else TRITONE_PAIRS_MINOR
    )
    is_tritone: bool = frozenset({follower_degree, leader_degree}) in tritone_set
    tritone: float = config.tritone_surcharge if is_tritone else 0.0

    if not is_tritone and interval in CONSONANT_INTERVAL_CLASSES:
        return 0.0

    # Dissonant interval (or tritone override)
    if beat_strength == "strong":
        # Suspension check
        if (
            approach_pl is not None
            and approach_pl == follower_pl
            and departure_pl == follower_pl - 1
        ):
            return config.suspension_reward + tritone

        # Accented passing tone
        if approach_pl is not None:
            approach_step: int = abs(follower_pl - approach_pl)
            departure_step: int = abs(departure_pl - follower_pl)
            approach_dir: int = follower_pl - approach_pl
            departure_dir: int = departure_pl - follower_pl
            if (
                approach_step == 1
                and departure_step == 1
                and approach_dir != 0
                and departure_dir != 0
                and (approach_dir > 0) == (departure_dir > 0)
            ):
                return config.accented_passing_cost + tritone

        return config.unprepared_strong_dissonance + tritone

    # Weak beat dissonance classification
    approach_by_step: bool = (
        approach_pl is not None and abs(follower_pl - approach_pl) == 1
    )
    departure_by_step: bool = abs(departure_pl - follower_pl) == 1

    if approach_by_step and departure_by_step:
        weak_cost: float = config.passing_tone_cost
    elif approach_by_step or departure_by_step:
        weak_cost = config.half_resolved_cost
    else:
        weak_cost = config.unresolved_dissonance_cost

    if beat_strength == "moderate":
        weak_cost *= config.moderate_beat_multiplier

    return weak_cost + tritone


def spacing_cost(
    follower_pl: int,
    leader_pl: int,
    config: SolverConfig,
) -> float:
    distance: int = abs(follower_pl - leader_pl)

    if distance < config.spacing_critical:
        return (
            config.cost_spacing_critical * (config.spacing_critical - distance)
            + config.cost_spacing_tight * (config.spacing_tight - config.spacing_critical)
        )
    if distance < config.spacing_tight:
        return config.cost_spacing_tight * (config.spacing_tight - distance)
    if distance < config.ideal_spacing_low:
        return 2.0 * (config.ideal_spacing_low - distance)
    if distance <= config.ideal_spacing_high:
        return 0.0
    if distance <= config.spacing_wide:
        return config.cost_spacing_wide * (distance - config.ideal_spacing_high)
    above_wide: float = config.cost_spacing_wide * (config.spacing_wide - config.ideal_spacing_high)
    return above_wide + config.cost_spacing_extreme * (distance - config.spacing_wide)


def interval_quality_cost(
    follower_degree: int,
    leader_degree: int,
    beat_strength: str,
    config: SolverConfig,
) -> float:
    if beat_strength != "strong":
        return 0.0
    iv: int = (follower_degree - leader_degree) % 7
    if iv in PERFECT_INTERVAL_CLASSES:
        return config.perfect_on_strong_cost
    return 0.0


def chord_tone_cost(
    follower_degree: int,
    chord_tones: frozenset[int] | None,
    beat_strength: str,
    config: SolverConfig,
) -> float:
    if beat_strength != "strong":
        return 0.0
    if chord_tones is None:
        return 0.0
    if follower_degree in chord_tones:
        return 0.0
    return config.non_chord_tone_cost


def voice_crossing_cost(
    follower_pl: int,
    leader_pl: int,
    is_above: bool,
    config: SolverConfig,
) -> float:
    if is_above and follower_pl > leader_pl:
        depth: int = follower_pl - leader_pl
        return config.voice_crossing_base + config.voice_crossing_per_step * depth
    if not is_above and follower_pl < leader_pl:
        depth = leader_pl - follower_pl
        return config.voice_crossing_base + config.voice_crossing_per_step * depth
    return 0.0


def phrase_position_cost(
    curr_pl: int,
    target_pl: int,
    phrase_position: float,
    config: SolverConfig,
) -> float:
    if phrase_position < config.cadence_onset:
        return 0.0
    if abs(curr_pl - target_pl) <= 2:
        return config.cadence_bonus * phrase_position
    return 0.0


def contour_cost(
    curr_pl: int,
    contour_target_pl: int,
    config: SolverConfig,
) -> float:
    distance: int = abs(curr_pl - contour_target_pl)
    return config.contour_cost_per_step * distance


# ---------------------------------------------------------------------------
# Composite transition cost (section 5.16)
# ---------------------------------------------------------------------------

def transition_cost(
    prev_prev_pl: int | None,
    prev_pl: int,
    curr_pl: int,
    leader_prev_pl: int,
    leader_curr_pl: int,
    prev_beat_strength: str,
    curr_beat_strength: str,
    prev_prev_beat_strength: str | None,
    run_count: int,
    phrase_position: float,
    target_pl: int,
    contour_target_pl: int,
    chord_tones: frozenset[int] | None,
    mode: str,
    opening_degree: int,
    leader_opening_degree: int,
    config: SolverConfig,
    hard_constraints: bool = True,
    has_leader: bool = True,
    is_above: bool = False,
) -> tuple[float, dict[str, float]]:
    curr_degree: int = _pl_to_degree(pl=curr_pl, opening_degree=opening_degree)
    prev_degree: int = _pl_to_degree(pl=prev_pl, opening_degree=opening_degree)
    leader_curr_degree: int = _pl_to_degree(pl=leader_curr_pl, opening_degree=leader_opening_degree)
    leader_prev_degree: int = _pl_to_degree(pl=leader_prev_pl, opening_degree=leader_opening_degree)

    breakdown: dict[str, float] = {}

    # Hard constraints (pairwise ones only when leader exists)
    suspension_chain: float = 0.0
    if hard_constraints:
        # HC1 with suspension license (v1.1 item 1; zone-gated and
        # chain-rewarded by v1.2 Phase R item 7): a repeat is admitted
        # only as a suspension preparation — into a strong beat
        # dissonant against the leader, never twice in a row, and only
        # in the pre-cadential zone. A preparation that IS the
        # previous resolution (prev reached by step down) is a chain
        # link and earns suspension_chain_reward.
        if prev_pl == curr_pl:
            tritone_set: frozenset[frozenset[int]] = (
                TRITONE_PAIRS_MAJOR if mode == "major" else TRITONE_PAIRS_MINOR
            )
            licensed: bool = (
                has_leader
                and curr_beat_strength == "strong"
                and phrase_position >= config.suspension_zone_onset
                and (prev_prev_pl is None or prev_prev_pl != prev_pl)
                and (
                    frozenset({curr_degree, leader_curr_degree}) in tritone_set
                    or ((curr_degree - leader_curr_degree) % 7)
                    not in CONSONANT_INTERVAL_CLASSES
                )
            )
            if not licensed:
                return (INF, {"hard": INF, "rule": "stasis"})
            if prev_prev_pl is not None and prev_prev_pl == prev_pl + 1:
                suspension_chain = config.suspension_chain_reward
        # Suspension resolution: after a licensed repeat the only legal
        # move is a step down (R015).
        if (
            prev_prev_pl is not None
            and prev_prev_pl == prev_pl
            and curr_pl != prev_pl - 1
        ):
            return (INF, {"hard": INF, "rule": "suspension_resolution"})

        if has_leader and prev_pl != curr_pl:
            hc, rule = hard_constraint_cost(
                prev_prev_pl=prev_prev_pl,
                prev_pl=prev_pl,
                curr_pl=curr_pl,
                leader_prev_pl=leader_prev_pl,
                leader_curr_pl=leader_curr_pl,
                prev_degree=prev_degree,
                curr_degree=curr_degree,
                leader_prev_degree=leader_prev_degree,
                leader_curr_degree=leader_curr_degree,
                config=config,
            )
            if hc == INF:
                return (INF, {"hard": INF, "rule": rule})

            # HC7: strong-beat parallels check
            if prev_prev_beat_strength is not None and prev_prev_pl is not None:
                if (
                    prev_prev_beat_strength in ("strong", "moderate")
                    and curr_beat_strength in ("strong", "moderate")
                    and prev_beat_strength == "weak"
                ):
                    pp_degree: int = _pl_to_degree(pl=prev_prev_pl, opening_degree=opening_degree)
                    leader_pp_degree: int = leader_prev_degree
                    prev_prev_iv: int = (pp_degree - leader_pp_degree) % 7
                    curr_iv: int = (curr_degree - leader_curr_degree) % 7
                    if (
                        prev_prev_iv in PERFECT_INTERVAL_CLASSES
                        and curr_iv in PERFECT_INTERVAL_CLASSES
                        and prev_prev_iv == curr_iv
                    ):
                        return (INF, {"hard": INF, "rule": "strong_beat_parallels"})

    total: float = 0.0

    # Suspension chain reward (item 7): set in the HC1 license above.
    if suspension_chain != 0.0:
        breakdown["suspension_chain"] = suspension_chain
        total += suspension_chain

    # Step cost (melodic, always applies)
    sc: float = step_cost(prev_pl=prev_pl, curr_pl=curr_pl, config=config)
    breakdown["step"] = sc
    total += sc

    # Leap recovery (melodic, always applies)
    lrc: float = leap_recovery_cost(
        prev_prev_pl=prev_prev_pl,
        prev_pl=prev_pl,
        curr_pl=curr_pl,
        config=config,
    )
    breakdown["leap_recovery"] = lrc
    total += lrc

    # Zigzag (melodic, always applies)
    zc: float = zigzag_cost(
        prev_prev_pl=prev_prev_pl,
        prev_pl=prev_pl,
        curr_pl=curr_pl,
        config=config,
    )
    breakdown["zigzag"] = zc
    total += zc

    # Pitch return (melodic, always applies)
    prc: float = pitch_return_cost(
        prev_prev_pl=prev_prev_pl,
        curr_pl=curr_pl,
        config=config,
    )
    breakdown["pitch_return"] = prc
    total += prc

    # Run penalty (melodic, always applies)
    rp: float = run_penalty(run_count=run_count, config=config)
    breakdown["run"] = rp
    total += rp

    # Chord tone (always applies if chord context given)
    ctc: float = chord_tone_cost(
        follower_degree=curr_degree,
        chord_tones=chord_tones,
        beat_strength=curr_beat_strength,
        config=config,
    )
    breakdown["chord_tone"] = ctc
    total += ctc

    # Phrase position (melodic, always applies)
    ppc: float = phrase_position_cost(
        curr_pl=curr_pl,
        target_pl=target_pl,
        phrase_position=phrase_position,
        config=config,
    )
    breakdown["phrase_position"] = ppc
    total += ppc

    # Contour (melodic, always applies)
    cc: float = contour_cost(
        curr_pl=curr_pl,
        contour_target_pl=contour_target_pl,
        config=config,
    )
    breakdown["contour"] = cc
    total += cc

    # Pairwise costs: only when there is an existing voice
    if has_leader:
        # Motion cost
        mc: float = motion_cost(
            prev_follower_pl=prev_pl,
            curr_follower_pl=curr_pl,
            prev_leader_pl=leader_prev_pl,
            curr_leader_pl=leader_curr_pl,
            config=config,
        )
        breakdown["motion"] = mc
        total += mc

        # Direct perfect cost
        dpc: float = direct_perfect_cost(
            prev_follower_pl=prev_pl,
            curr_follower_pl=curr_pl,
            prev_leader_pl=leader_prev_pl,
            curr_leader_pl=leader_curr_pl,
            curr_follower_degree=curr_degree,
            curr_leader_degree=leader_curr_degree,
            config=config,
        )
        breakdown["direct_perfect"] = dpc
        total += dpc

        # Dissonance at departure
        diss: float = dissonance_at_departure(
            follower_degree=prev_degree,
            leader_degree=leader_prev_degree,
            beat_strength=prev_beat_strength,
            approach_pl=prev_prev_pl,
            departure_pl=curr_pl,
            follower_pl=prev_pl,
            leader_pl=leader_prev_pl,
            mode=mode,
            config=config,
        )
        breakdown["dissonance"] = diss
        total += diss

        # Spacing
        spc: float = spacing_cost(
            follower_pl=curr_pl,
            leader_pl=leader_curr_pl,
            config=config,
        )
        breakdown["spacing"] = spc
        total += spc

        # Interval quality
        iqc: float = interval_quality_cost(
            follower_degree=curr_degree,
            leader_degree=leader_curr_degree,
            beat_strength=curr_beat_strength,
            config=config,
        )
        breakdown["interval_quality"] = iqc
        total += iqc

        # Voice crossing
        vcc: float = voice_crossing_cost(
            follower_pl=curr_pl,
            leader_pl=leader_curr_pl,
            is_above=is_above,
            config=config,
        )
        breakdown["voice_crossing"] = vcc
        total += vcc

    return (total, breakdown)


# ---------------------------------------------------------------------------
# Internal functions (section 7)
# ---------------------------------------------------------------------------

def _build_grid(
    rhythm_grid: list[tuple[Fraction, Fraction]],
    knots: list[EpisodeKnot],
    metre: tuple[int, int],
    chord_tones_per_beat: list[frozenset[int]] | None,
    leading_tone_per_beat: list[int | None] | None = None,
) -> list[GridPosition]:
    assert knots[0].onset == rhythm_grid[0][0], (
        f"First knot onset {knots[0].onset} != first grid onset {rhythm_grid[0][0]}"
    )
    assert knots[-1].onset == rhythm_grid[-1][0], (
        f"Last knot onset {knots[-1].onset} != last grid onset {rhythm_grid[-1][0]}"
    )

    knot_map: dict[Fraction, EpisodeKnot] = {k.onset: k for k in knots}
    positions: list[GridPosition] = []

    for idx, (onset, duration) in enumerate(rhythm_grid):
        bs: str = classify_beat(onset=onset, metre=metre)
        knot: EpisodeKnot | None = knot_map.get(onset)
        ct: frozenset[int] | None = (
            chord_tones_per_beat[idx] if chord_tones_per_beat is not None else None
        )
        lt: int | None = (
            leading_tone_per_beat[idx] if leading_tone_per_beat is not None else None
        )
        positions.append(GridPosition(
            onset=onset,
            duration=duration,
            beat_strength=bs,
            is_knot=knot is not None,
            knot_pl=knot.pitch_level if knot is not None else None,
            chord_tones=ct,
            leading_tone_degree=lt,
        ))

    return positions


def _compute_contour_targets(
    grid: list[GridPosition],
    pl_low: int,
    pl_high: int,
    contour_apex: int,
    contour_apex_pos: float,
) -> list[int]:
    midpoint: float = (pl_low + pl_high) / 2.0
    n: int = len(grid)
    targets: list[int] = []

    for i in range(n):
        frac: float = i / max(n - 1, 1)
        if frac <= contour_apex_pos:
            t: float = frac / contour_apex_pos if contour_apex_pos > 0 else 0.0
            val: float = midpoint + contour_apex * t
        else:
            t = (frac - contour_apex_pos) / (1.0 - contour_apex_pos) if contour_apex_pos < 1.0 else 0.0
            val = midpoint + contour_apex * (1.0 - t)

        clamped: int = max(pl_low, min(pl_high, round(val)))
        targets.append(clamped)

    return targets


# State: (prev_pl, curr_pl)
# Run tracking is approximated from trajectory during the forward pass
# to keep state count manageable for beam search performance.
State = tuple[int, int]


def _find_path(
    grid: list[GridPosition],
    neighbours: tuple[FrozenNeighbour, ...],
    pl_low: int,
    pl_high: int,
    opening_degree: int,
    mode: str,
    contour_targets: list[int],
    figure_targets: list[int | None] | None,
    phrase_start: float,
    phrase_end: float,
    final_pl: int | None,
    config: SolverConfig,
    hard_constraints: bool,
    soft_last_window: int = 0,
    soft_last_pull: float = 0.0,
    oriented_intervals: bool = False,
) -> SolverResult | None:
    n: int = len(grid)
    # Oriented interval classes (three_voice_texture.md T1b sub-step 3). The
    # legacy single-neighbour solve measures every vertical class as
    # (this_voice - neighbour) % 7, which is correct only when the neighbour is
    # BELOW (the two-voice follower convention). A middle voice has a neighbour
    # ABOVE it (an outer voice a fifth up reads as a "fourth", class 3, so its
    # parallel fifth slips past the perfect-class veto). When oriented_intervals
    # is set, each neighbour's class is measured lower->upper by its is_above,
    # matching solve_episode_pair. Off by default, so the legacy path (and a
    # below-neighbour, where oriented == legacy) is byte-identical.
    # Soft last knot (three_voice_texture.md T1b sub-step 3): a free computed
    # line (the layered middle voice) has no structural final pitch, only an
    # anchor it is pulled toward. When soft_last_window > 0 the final knot may
    # deviate up to that many diatonic steps from its anchor, paying
    # soft_last_pull per step, so the solver can close on a clean vertical
    # instead of failing on a pinned one — the single-voice analogue of
    # solve_episode_pair's knot_soft_last. Zero (the default) keeps the final
    # knot a hard pin, byte-identical to the old behaviour.
    soft_last: bool = soft_last_window > 0 and n >= 2 and grid[-1].is_knot
    soft_last_anchor: int | None = grid[-1].knot_pl if soft_last else None

    # Frozen multi-voice context (three_voice_texture.md T1b sub-step 2).
    # `neighbours` is empty for a solo line and a one-element tuple for the
    # two-voice case (where it is byte-identical to the old single
    # `ExistingVoiceGrid` path). Every pairwise cost term folds over all
    # neighbours: a hard veto fires if ANY neighbour forbids the move, and the
    # soft costs sum each neighbour's contribution in tuple order. Per-neighbour
    # frozen arrays are hoisted here, out of the hot loop. `nb_pre` resolves the
    # parallel-check pre-attack samples to the attack-sampled pls where a
    # neighbour gives none, so the inner loop reads one array unconditionally
    # (the #0023 realised-parallel leak fix, per neighbour).
    has_leader: bool = len(neighbours) > 0
    n_nb: int = len(neighbours)
    nb_pls: list[tuple[int, ...]] = [nb.pitch_levels for nb in neighbours]
    # Parallel-check "previous" source, read at index t: a neighbour's value at
    # the common offset just BEFORE this voice's attack. Where the neighbour
    # supplies pre_pitch_levels, that array already carries it; otherwise it is
    # the attack-sampled previous, so a one-step right shift puts pitch_levels
    # [t-1] at index t (index 0 is a never-read placeholder — the parallel
    # block runs only for t >= 1).
    nb_pre: list[tuple[int, ...]] = [
        nb.pre_pitch_levels if nb.pre_pitch_levels is not None
        else (nb.pitch_levels[0],) + nb.pitch_levels[:-1]
        for nb in neighbours
    ]
    nb_lod1: list[int] = [nb.opening_degree - 1 for nb in neighbours]
    nb_above: list[bool] = [nb.is_above for nb in neighbours]
    nb_reg: list[int] = [nb.reg_off for nb in neighbours]

    # Precompute constants for the inner loop
    od_minus1: int = opening_degree - 1
    step_costs_tuple: tuple[float, ...] = config.step_costs
    step_costs_len: int = len(step_costs_tuple)
    cfg_leap_no_recovery: float = config.leap_no_recovery
    cfg_zigzag: float = config.zigzag_cost
    cfg_pitch_return: float = config.pitch_return_cost
    cfg_run_threshold: int = config.run_penalty_threshold
    cfg_run_per_step: float = config.run_penalty_per_step
    cfg_contour_per_step: float = config.contour_cost_per_step
    cfg_figure_target: float = config.figure_target_cost
    cfg_max_spacing: int = config.max_spacing
    cfg_beam_width: int = config.beam_width
    cfg_max_run: int = config.max_run
    cfg_contrary: float = config.contrary_bonus
    cfg_oblique: float = config.oblique_bonus
    cfg_similar: float = config.similar_penalty
    cfg_direct_perfect: float = config.direct_perfect_cost
    cfg_cadence_onset: float = config.cadence_onset
    cfg_cadence_bonus: float = config.cadence_bonus
    cfg_nct: float = config.non_chord_tone_cost
    cfg_lt_bonus: float = config.leading_tone_bonus
    cfg_perfect_strong: float = config.perfect_on_strong_cost
    cfg_vc_base: float = config.voice_crossing_base
    cfg_vc_per: float = config.voice_crossing_per_step

    # Spacing config
    sp_crit: int = config.spacing_critical
    sp_tight: int = config.spacing_tight
    sp_il: int = config.ideal_spacing_low
    sp_ih: int = config.ideal_spacing_high
    sp_wide: int = config.spacing_wide
    csp_crit: float = config.cost_spacing_critical
    csp_tight: float = config.cost_spacing_tight
    csp_wide: float = config.cost_spacing_wide
    csp_extreme: float = config.cost_spacing_extreme

    # Dissonance config
    cfg_pt_cost: float = config.passing_tone_cost
    cfg_half_res: float = config.half_resolved_cost
    cfg_unres: float = config.unresolved_dissonance_cost
    cfg_susp: float = config.suspension_reward
    cfg_susp_zone: float = config.suspension_zone_onset
    cfg_susp_chain: float = config.suspension_chain_reward
    cfg_apt: float = config.accented_passing_cost
    cfg_upsd: float = config.unprepared_strong_dissonance
    cfg_mod_mult: float = config.moderate_beat_multiplier
    cfg_tritone: float = config.tritone_surcharge
    cfg_mtp: float = config.melodic_tritone_penalty

    tritone_set: frozenset[frozenset[int]] = (
        TRITONE_PAIRS_MAJOR if mode == "major" else TRITONE_PAIRS_MINOR
    )
    # Precompute tritone as a 7x7 bool lookup for O(1) inner-loop check
    _tri_lookup: list[list[bool]] = [[False] * 8 for _ in range(8)]
    for _tp in tritone_set:
        _tpl: list[int] = sorted(_tp)
        _tri_lookup[_tpl[0]][_tpl[1]] = True
        _tri_lookup[_tpl[1]][_tpl[0]] = True

    # Precompute beat strengths as integers for fast comparison
    # 0=weak, 1=moderate, 2=strong
    _BS_MAP: dict[str, int] = {"weak": 0, "moderate": 1, "strong": 2}
    beat_ints: list[int] = [_BS_MAP[g.beat_strength] for g in grid]

    # Beat 0: must be a knot
    assert grid[0].is_knot, "First grid position must be a knot"
    seed_pl: int = grid[0].knot_pl
    assert seed_pl is not None
    seed_state: State = (seed_pl, seed_pl)

    # cost_map[t] maps State -> cumulative cost
    # pred_map[t] maps State -> predecessor State
    cost_map: list[dict[State, float]] = [{} for _ in range(n)]
    pred_map: list[dict[State, State | None]] = [{} for _ in range(n)]

    cost_map[0][seed_state] = 0.0
    pred_map[0][seed_state] = None

    n_minus1: int = max(n - 1, 1)

    for t in range(1, n):
        gp: GridPosition = grid[t]
        curr_bi: int = beat_ints[t]
        prev_bi: int = beat_ints[t - 1]
        pp_bi: int = beat_ints[t - 2] if t >= 2 else -1

        # Legal pitch levels at this position
        if gp.is_knot:
            assert gp.knot_pl is not None
            if soft_last and t == n - 1:
                # The final knot may deviate within +/- the soft window
                # (clamped to range), paying the pull toward its anchor below.
                legal_pls: list[int] = [
                    pl for pl in range(
                        gp.knot_pl - soft_last_window, gp.knot_pl + soft_last_window + 1
                    )
                    if pl_low <= pl <= pl_high
                ] or [gp.knot_pl]
            else:
                legal_pls = [gp.knot_pl]
        else:
            legal_pls = list(range(pl_low, pl_high + 1))

        phrase_frac: float = phrase_start + (phrase_end - phrase_start) * (t / n_minus1)

        target_pl: int = final_pl if final_pl is not None else (
            grid[-1].knot_pl if grid[-1].knot_pl is not None else 0
        )

        contour_t: int = contour_targets[t]
        figure_t: int | None = (
            figure_targets[t] if figure_targets is not None else None
        )
        chord_t: frozenset[int] | None = gp.chord_tones
        lt_deg: int | None = gp.leading_tone_degree
        # Per-neighbour frozen values at this grid position, hoisted out of
        # the state/candidate loops (they do not depend on the solved voice).
        # `lcv`/`lpv` are each neighbour's sounding pl now / at the previous
        # attack; `lpar` its value at the common offset just before this
        # voice's attack (the #0023 parallel-check previous; equals lpv when
        # no neighbour attack falls in the gap). `lcd`/`lpd`/`lpard` are the
        # diatonic degrees of those (pitch-class facts, anchor-independent).
        # `lreg` is the neighbour brought into the solved voice's realised
        # frame (`pl + reg_off`, #0059) for the register costs only.
        lcv: list[int] = [a[t] for a in nb_pls]
        lpv: list[int] = [a[t - 1] for a in nb_pls]
        lpar: list[int] = [a[t] for a in nb_pre]
        lcd: list[int] = [((nb_lod1[j] + lcv[j]) % 7) + 1 for j in range(n_nb)]
        lpd: list[int] = [((nb_lod1[j] + lpv[j]) % 7) + 1 for j in range(n_nb)]
        lpard: list[int] = [((nb_lod1[j] + lpar[j]) % 7) + 1 for j in range(n_nb)]
        lreg: list[int] = [lcv[j] + nb_reg[j] for j in range(n_nb)]

        curr_cost_map: dict[State, float] = {}
        curr_pred_map: dict[State, State | None] = {}

        prev_items: list[tuple[State, float]] = list(cost_map[t - 1].items())

        for prev_state, prev_cost in prev_items:
            pp_val: int = prev_state[0]
            pv: int = prev_state[1]

            pp_pl: int | None = pp_val if t >= 2 else None

            # Precompute prev degree
            prev_deg: int = ((od_minus1 + pv) % 7) + 1

            for cpl in legal_pls:
                diff: int = cpl - pv

                # Early skip: steps beyond octave are almost always pruned
                abs_diff: int = diff if diff >= 0 else -diff
                if abs_diff > 7 and not gp.is_knot:
                    continue

                # --- Degree computation ---
                curr_deg: int = ((od_minus1 + cpl) % 7) + 1

                # === HARD CONSTRAINTS ===
                chain_reward: float = 0.0
                if hard_constraints:
                    # HC1 with suspension license (v1.1 item 1; v1.2
                    # item 7 adds the pre-cadential zone gate and the
                    # chain reward): a repeat is admitted ONLY as a
                    # suspension preparation — into a strong beat that
                    # is dissonant against the leader, never twice in a
                    # row, and only at phrase positions past the
                    # suspension zone onset. The existing dissonance
                    # machinery then rewards the prepared dissonance
                    # (cfg_susp at the departure evaluation) and the
                    # resolution rule below forces the step down. A
                    # preparation that IS the previous resolution (prev
                    # reached by step down) is a 7-6 chain link.
                    if pv == cpl:
                        # The held pitch must be dissonant against AT LEAST
                        # ONE neighbour to be a suspension preparation; with a
                        # single neighbour this is exactly the old test.
                        diss_any: bool = False
                        for j in range(n_nb):
                            ld_j: int = lcd[j]
                            if oriented_intervals and nb_above[j]:
                                iv_susp: int = (ld_j - curr_deg) % 7
                            else:
                                iv_susp = (curr_deg - ld_j) % 7
                            if (
                                _tri_lookup[curr_deg][ld_j]
                                or iv_susp not in CONSONANT_INTERVAL_CLASSES
                            ):
                                diss_any = True
                                break
                        licensed: bool = (
                            has_leader
                            and curr_bi == 2
                            and phrase_frac >= cfg_susp_zone
                            and (t < 2 or pp_val != pv)
                            and diss_any
                        )
                        if not licensed:
                            continue
                        if t >= 2 and pp_val == pv + 1:
                            chain_reward = cfg_susp_chain
                    # Suspension resolution: after a licensed repeat the
                    # only legal move is a step down (R015: suspensions
                    # resolve downward by step, no exception).
                    if t >= 2 and pp_val == pv and cpl != pv - 1:
                        continue

                    if has_leader and pv != cpl:
                        # Hard vetoes folded over every frozen neighbour: a
                        # move forbidden against ANY of them is infeasible. For
                        # a single neighbour this is exactly the old block.
                        f_dir: int = diff
                        vetoed: bool = False
                        for j in range(n_nb):
                            # HC2: spacing ceiling (realised frame, #0059).
                            sp_dist: int = cpl - lreg[j]
                            if sp_dist < 0:
                                sp_dist = -sp_dist
                            if sp_dist > cfg_max_spacing:
                                vetoed = True
                                break

                            # HC3: parallel perfects. The "previous" neighbour
                            # vertical is taken at the common offset just
                            # before this attack (lpar), so a neighbour move
                            # landing during this voice's sustain is seen
                            # (#0023 realised-parallel leak).
                            l_dir: int = lcv[j] - lpar[j]
                            if f_dir != 0 and l_dir != 0:
                                if oriented_intervals and nb_above[j]:
                                    prev_iv: int = (lpard[j] - prev_deg) % 7
                                    curr_iv: int = (lcd[j] - curr_deg) % 7
                                else:
                                    prev_iv = (prev_deg - lpard[j]) % 7
                                    curr_iv = (curr_deg - lcd[j]) % 7
                                if (
                                    prev_iv in PERFECT_INTERVAL_CLASSES
                                    and curr_iv in PERFECT_INTERVAL_CLASSES
                                ):
                                    if prev_iv == curr_iv and (f_dir > 0) == (l_dir > 0):
                                        vetoed = True
                                        break

                                # HC6: similar-motion leaps into perfect consonance
                                if (f_dir > 0) == (l_dir > 0):
                                    f_step: int = f_dir if f_dir > 0 else -f_dir
                                    l_step: int = l_dir if l_dir > 0 else -l_dir
                                    if f_step >= 2 and l_step >= 2:
                                        curr_iv2 = curr_iv
                                        if curr_iv2 in PERFECT_INTERVAL_CLASSES:
                                            vetoed = True
                                            break
                        if vetoed:
                            continue

                # === SOFT COSTS ===
                total_c: float = chain_reward

                # Step cost
                step: int = diff if diff >= 0 else -diff
                if step < step_costs_len:
                    total_c += step_costs_tuple[step]
                else:
                    total_c += config.step_beyond_octave_base + config.step_beyond_octave_per * (step - 7)

                # Leap recovery
                if pp_pl is not None:
                    ps: int = pv - pp_val
                    if ps < 0:
                        ps = -ps
                    if ps >= 2:
                        cs: int = step
                        if cs != 1:
                            total_c += cfg_leap_no_recovery
                        else:
                            pd: int = pv - pp_val
                            cd: int = diff
                            if (pd > 0) == (cd > 0):
                                total_c += cfg_leap_no_recovery

                    # Zigzag
                    sa: int = ps
                    sb: int = step
                    if sa == 1 and sb == 1:
                        da: int = pv - pp_val
                        db: int = diff
                        if da != 0 and db != 0 and (da > 0) != (db > 0):
                            total_c += cfg_zigzag

                    # Pitch return
                    if cpl == pp_val:
                        total_c += cfg_pitch_return

                    # Exposed melodic tritone (#0062/#0063), wire-but-zeroed:
                    # the leap pp->prev is a 4<->7 tritone left by leap (not
                    # resolved by step). Guarded on the hoisted weight so the
                    # hot DP loop pays nothing when the term is disabled
                    # (the default / swept-corpus case).
                    if cfg_mtp != 0.0:
                        pp_deg_mt: int = ((od_minus1 + pp_val) % 7) + 1
                        total_c += melodic_tritone_penalty(
                            prev_prev_pl=pp_val, prev_pl=pv, curr_pl=cpl,
                            prev_prev_degree=pp_deg_mt, prev_degree=prev_deg,
                            mode=mode, config=config,
                        )

                # Run penalty: omitted from inner loop for performance.
                # Run tracking would multiply state space by 3*max_run.
                # The run_penalty function is exposed for unit testing.

                # Chord tone cost (strong beats only)
                if curr_bi == 2 and chord_t is not None and curr_deg not in chord_t:
                    total_c += cfg_nct

                # Leading-tone bonus (#0046/#0047): reward landing on the
                # functioning dominant's leading-tone degree so spell_lines
                # has a tone to raise. A soft pull at any position in the
                # span (not a knot, D010/cf. #0042), inert at weight 0.
                if lt_deg is not None and curr_deg == lt_deg:
                    total_c += cfg_lt_bonus

                # Phrase position cost
                if phrase_frac >= cfg_cadence_onset:
                    d_target: int = cpl - target_pl
                    if d_target < 0:
                        d_target = -d_target
                    if d_target <= 2:
                        total_c += cfg_cadence_bonus * phrase_frac

                # Figure-target cost (v1_4 Phase F): where a diminution
                # figure shapes this position, its path replaces the
                # generic contour pull.
                if figure_t is not None:
                    d_fig: int = cpl - figure_t
                    if d_fig < 0:
                        d_fig = -d_fig
                    total_c += cfg_figure_target * d_fig
                else:
                    # Contour cost
                    d_cont: int = cpl - contour_t
                    if d_cont < 0:
                        d_cont = -d_cont
                    total_c += cfg_contour_per_step * d_cont

                # Soft last-knot pull: a deviating final knot pays toward its
                # anchor, so the solver keeps the anchor exact unless a clean
                # close needs a step away (inert when soft_last is off).
                if soft_last and t == n - 1 and cpl != soft_last_anchor:
                    d_anchor: int = cpl - soft_last_anchor
                    if d_anchor < 0:
                        d_anchor = -d_anchor
                    total_c += soft_last_pull * d_anchor

                # === PAIRWISE COSTS (only with leader) ===
                # Folded over every frozen neighbour: each contributes its full
                # pairwise cost, summed in tuple order. For a single neighbour
                # (the two-voice case) the loop runs once and every term is
                # added in the same order as the old block, so the result is
                # byte-identical. Register costs (spacing, crossing) read the
                # neighbour in the realised frame (lreg, #0059); pitch-class
                # costs (motion, direct-perfect, dissonance, interval-quality)
                # are anchor-independent.
                if has_leader:
                    f_dir2: int = diff
                    for j in range(n_nb):
                        lc_j2: int = lcv[j]
                        lp_j2: int = lpv[j]
                        lcd_j: int = lcd[j]
                        lpd_j: int = lpd[j]
                        lreg_j: int = lreg[j]
                        above_j: bool = nb_above[j]
                        l_dir2: int = lc_j2 - lp_j2

                        # Motion cost
                        if f_dir2 * l_dir2 < 0:
                            total_c += cfg_contrary
                        elif f_dir2 == 0 or l_dir2 == 0:
                            total_c += cfg_oblique
                        else:
                            total_c += cfg_similar

                        # Direct perfect cost
                        if f_dir2 != 0 and l_dir2 != 0 and f_dir2 * l_dir2 > 0:
                            if oriented_intervals and above_j:
                                arr_iv: int = (lcd_j - curr_deg) % 7
                            else:
                                arr_iv = (curr_deg - lcd_j) % 7
                            if arr_iv in PERFECT_INTERVAL_CLASSES:
                                total_c += cfg_direct_perfect

                        # Dissonance at departure (evaluate prev note)
                        if oriented_intervals and above_j:
                            iv_prev: int = (lpd_j - prev_deg) % 7
                        else:
                            iv_prev = (prev_deg - lpd_j) % 7
                        is_tri: bool = _tri_lookup[prev_deg][lpd_j]
                        tri_cost: float = cfg_tritone if is_tri else 0.0

                        if is_tri or iv_prev not in CONSONANT_INTERVAL_CLASSES:
                            if prev_bi == 2:  # strong
                                if pp_pl is not None and pp_pl == pv and cpl == pv - 1:
                                    total_c += cfg_susp + tri_cost
                                elif pp_pl is not None:
                                    a_s: int = pv - pp_pl
                                    d_s: int = cpl - pv
                                    if a_s < 0:
                                        a_s = -a_s
                                    d_s_abs: int = d_s if d_s >= 0 else -d_s
                                    if (
                                        a_s == 1 and d_s_abs == 1
                                        and (pv - pp_pl) != 0 and d_s != 0
                                        and ((pv - pp_pl) > 0) == (d_s > 0)
                                    ):
                                        total_c += cfg_apt + tri_cost
                                    else:
                                        total_c += cfg_upsd + tri_cost
                                else:
                                    total_c += cfg_upsd + tri_cost
                            else:
                                a_by_step: bool = pp_pl is not None and abs(pv - pp_pl) == 1
                                d_by_step: bool = abs(cpl - pv) == 1
                                if a_by_step and d_by_step:
                                    wc: float = cfg_pt_cost
                                elif a_by_step or d_by_step:
                                    wc = cfg_half_res
                                else:
                                    wc = cfg_unres
                                if prev_bi == 1:  # moderate
                                    wc *= cfg_mod_mult
                                total_c += wc + tri_cost

                        # Spacing cost (realised frame)
                        sp_d: int = cpl - lreg_j
                        if sp_d < 0:
                            sp_d = -sp_d
                        if sp_d < sp_crit:
                            total_c += csp_crit * (sp_crit - sp_d) + csp_tight * (sp_tight - sp_crit)
                        elif sp_d < sp_tight:
                            total_c += csp_tight * (sp_tight - sp_d)
                        elif sp_d < sp_il:
                            total_c += 2.0 * (sp_il - sp_d)
                        elif sp_d <= sp_ih:
                            pass
                        elif sp_d <= sp_wide:
                            total_c += csp_wide * (sp_d - sp_ih)
                        else:
                            total_c += csp_wide * (sp_wide - sp_ih) + csp_extreme * (sp_d - sp_wide)

                        # Interval quality (strong beats)
                        if curr_bi == 2:
                            if oriented_intervals and above_j:
                                iv_q: int = (lcd_j - curr_deg) % 7
                            else:
                                iv_q = (curr_deg - lcd_j) % 7
                            if iv_q in PERFECT_INTERVAL_CLASSES:
                                total_c += cfg_perfect_strong

                        # Voice crossing (realised frame)
                        if above_j and cpl > lreg_j:
                            depth: int = cpl - lreg_j
                            total_c += cfg_vc_base + cfg_vc_per * depth
                        elif not above_j and cpl < lreg_j:
                            depth = lreg_j - cpl
                            total_c += cfg_vc_base + cfg_vc_per * depth

                cum: float = prev_cost + total_c
                new_state: State = (pv, cpl)

                if new_state not in curr_cost_map or cum < curr_cost_map[new_state]:
                    curr_cost_map[new_state] = cum
                    curr_pred_map[new_state] = prev_state

        # Beam prune
        if len(curr_cost_map) > cfg_beam_width:
            sorted_states: list[tuple[State, float]] = sorted(
                curr_cost_map.items(), key=lambda x: x[1]
            )
            pruned_cost: dict[State, float] = {}
            pruned_pred: dict[State, State | None] = {}
            for i in range(cfg_beam_width):
                s, c = sorted_states[i]
                pruned_cost[s] = c
                pruned_pred[s] = curr_pred_map[s]
            curr_cost_map = pruned_cost
            curr_pred_map = pruned_pred

        cost_map[t] = curr_cost_map
        pred_map[t] = curr_pred_map

        if not curr_cost_map:
            return None

    # Termination: find lowest-cost state at final beat. A soft last knot has
    # no fixed target (its anchor only pulls), so any windowed final pl wins on
    # cost — do not pin the termination to the anchor.
    final_target: int | None = final_pl
    if final_target is None and grid[-1].is_knot and not soft_last:
        final_target = grid[-1].knot_pl

    best_state: State | None = None
    best_cost: float = INF

    for state, c in cost_map[n - 1].items():
        if final_target is not None and state[1] != final_target:
            continue
        if c < best_cost:
            best_cost = c
            best_state = state

    # If no state matches the final target, take the best regardless
    if best_state is None:
        for state, c in cost_map[n - 1].items():
            if c < best_cost:
                best_cost = c
                best_state = state

    if best_state is None:
        return None

    # Backtrack
    path_states: list[State] = [best_state]
    for t in range(n - 1, 0, -1):
        pred: State | None = pred_map[t].get(path_states[-1])
        assert pred is not None, f"Backtrack failed at position {t}"
        path_states.append(pred)
    path_states.reverse()

    pitch_levels: list[int] = []
    degrees: list[int] = []
    breakdowns: list[dict[str, float]] = [{}] * n

    for st in path_states:
        pl: int = st[1]
        pitch_levels.append(pl)
        degrees.append(((od_minus1 + pl) % 7) + 1)

    return SolverResult(
        degrees=tuple(degrees),
        pitch_levels=tuple(pitch_levels),
        total_cost=best_cost,
        cost_breakdown=tuple(breakdowns),
    )


# ---------------------------------------------------------------------------
# Public API (section 6)
# ---------------------------------------------------------------------------

def solve_episode_voice(
    rhythm_grid: list[tuple[Fraction, Fraction]],
    knots: list[EpisodeKnot],
    existing_voice: ExistingVoiceGrid | None,
    pl_low: int,
    pl_high: int,
    opening_degree: int,
    metre: tuple[int, int],
    mode: str,
    chord_tones_per_beat: list[frozenset[int]] | None = None,
    leading_tone_per_beat: list[int | None] | None = None,
    figure_targets: list[int | None] | None = None,
    phrase_position_start: float = 0.0,
    phrase_position_end: float = 1.0,
    final_pl: int | None = None,
    contour_apex: int = 4,
    contour_apex_pos: float = 0.65,
    config: SolverConfig | None = None,
    hard_constraints: bool = True,
    frozen_neighbours: tuple[FrozenNeighbour, ...] | None = None,
    soft_last_window: int = 0,
    soft_last_pull: float = 0.0,
    oriented_intervals: bool = False,
) -> SolverResult | None:
    """Find the optimal diatonic path through the rhythm grid.

    Returns None if hard constraints block all transitions — the caller
    should retry with a lighter transform.

    hard_constraints=False is the renderer's leader-aware FALLBACK
    mode (v1.3, #0008 class 4): pairwise blocks cannot fail the
    solve, but the soft costs (direct perfects, motion, dissonance,
    spacing) still steer away from octave-locking — a leaderless
    fallback used to copy the leader's contour as organum.

    `frozen_neighbours` (three_voice_texture.md T1b sub-step 2) solves this
    voice against an ordered tuple of frozen neighbours — the middle voice of
    a three-voice texture against its frozen outer pair. Every pairwise cost
    folds over all of them. It is mutually exclusive with `existing_voice`
    (the two-voice convenience), which lifts to a single reg_off==0 neighbour.
    """
    # Assertions (section 8)
    assert len(rhythm_grid) >= 2, f"rhythm_grid must have >= 2 positions, got {len(rhythm_grid)}"
    assert len(knots) >= 2, f"knots must have >= 2 entries, got {len(knots)}"

    # Knots strictly increasing
    for i in range(1, len(knots)):
        assert knots[i].onset > knots[i - 1].onset, (
            f"Knot onsets not strictly increasing: {knots[i - 1].onset} >= {knots[i].onset}"
        )

    # Knot onsets must correspond to grid onsets
    grid_onsets: set[Fraction] = {onset for onset, _ in rhythm_grid}
    for k in knots:
        assert k.onset in grid_onsets, (
            f"Knot onset {k.onset} not in rhythm_grid onsets"
        )

    # First/last alignment
    assert knots[0].onset == rhythm_grid[0][0], (
        f"First knot onset {knots[0].onset} != first grid onset {rhythm_grid[0][0]}"
    )
    assert knots[-1].onset == rhythm_grid[-1][0], (
        f"Last knot onset {knots[-1].onset} != last grid onset {rhythm_grid[-1][0]}"
    )

    # Build the frozen multi-voice context. An explicit `frozen_neighbours`
    # (the three-voice middle solved against its outer pair) takes precedence;
    # otherwise a single `existing_voice` lifts to a one-element reg_off==0
    # context (byte-identical to the old single-neighbour path); a bare solo is
    # the empty tuple.
    assert not (existing_voice is not None and frozen_neighbours is not None), (
        "Pass existing_voice OR frozen_neighbours, never both"
    )
    if frozen_neighbours is not None:
        neighbours: tuple[FrozenNeighbour, ...] = frozen_neighbours
    elif existing_voice is not None:
        neighbours = (_neighbour_from_existing(existing_voice),)
    else:
        neighbours = ()

    # Every neighbour's per-position arrays must align with the grid.
    for nb in neighbours:
        assert len(nb.degrees) == len(rhythm_grid), (
            f"neighbour has {len(nb.degrees)} degree entries, "
            f"grid has {len(rhythm_grid)}"
        )
        assert len(nb.pitch_levels) == len(rhythm_grid), (
            f"neighbour has {len(nb.pitch_levels)} pitch_level entries, "
            f"grid has {len(rhythm_grid)}"
        )
        assert (
            nb.pre_pitch_levels is None
            or len(nb.pre_pitch_levels) == len(rhythm_grid)
        ), (
            f"neighbour pre_pitch_levels has {len(nb.pre_pitch_levels or ())} "
            f"entries, grid has {len(rhythm_grid)}"
        )

    # Chord tones length
    if chord_tones_per_beat is not None:
        assert len(chord_tones_per_beat) == len(rhythm_grid), (
            f"chord_tones_per_beat has {len(chord_tones_per_beat)} entries, "
            f"grid has {len(rhythm_grid)}"
        )

    # Leading-tone targets length (#0046/#0047)
    if leading_tone_per_beat is not None:
        assert len(leading_tone_per_beat) == len(rhythm_grid), (
            f"leading_tone_per_beat has {len(leading_tone_per_beat)} entries, "
            f"grid has {len(rhythm_grid)}"
        )

    # Figure targets length (v1_4 Phase F)
    if figure_targets is not None:
        assert len(figure_targets) == len(rhythm_grid), (
            f"figure_targets has {len(figure_targets)} entries, "
            f"grid has {len(rhythm_grid)}"
        )

    # Opening position reachable
    assert pl_low <= 0 <= pl_high, (
        f"Opening position (pl=0) not in range [{pl_low}, {pl_high}]"
    )

    # Widen range to include all knot PLs — the skeleton is authoritative.
    for k in knots:
        pl_low = min(pl_low, k.pitch_level)
        pl_high = max(pl_high, k.pitch_level)

    # Load config
    cfg: SolverConfig = config if config is not None else load_solver_config()

    # Build grid
    grid: list[GridPosition] = _build_grid(
        rhythm_grid=rhythm_grid,
        knots=knots,
        metre=metre,
        chord_tones_per_beat=chord_tones_per_beat,
        leading_tone_per_beat=leading_tone_per_beat,
    )

    # Contour targets
    contour_targets: list[int] = _compute_contour_targets(
        grid=grid,
        pl_low=pl_low,
        pl_high=pl_high,
        contour_apex=contour_apex,
        contour_apex_pos=contour_apex_pos,
    )

    result: SolverResult | None = _find_path(
        grid=grid,
        neighbours=neighbours,
        pl_low=pl_low,
        pl_high=pl_high,
        opening_degree=opening_degree,
        mode=mode,
        contour_targets=contour_targets,
        figure_targets=figure_targets,
        phrase_start=phrase_position_start,
        phrase_end=phrase_position_end,
        final_pl=final_pl,
        config=cfg,
        hard_constraints=hard_constraints,
        soft_last_window=soft_last_window,
        soft_last_pull=soft_last_pull,
        oriented_intervals=oriented_intervals,
    )

    return result


# ---------------------------------------------------------------------------
# Joint pair solve (#0057 / #0054 / #0044 / #0050 / #0051 / #0052)
# ---------------------------------------------------------------------------
#
# The per-voice solve above optimises one voice against a FIXED partner. On
# the realised episode surface that leaves two leaks the checker then flags
# (D013, R015): the leader is solved blind to the follower (it has no partner
# to be checked against), and the follower sees only an attack-sampled
# resample of the leader, so a leader diminution landing during a follower
# sustain (or vice versa) realises a parallel / strong-beat dissonance that
# neither solve saw. The renderer used to detect these post-hoc and suppress
# diminutions ("repair") -- an illegal downstream fix (D008/D010).
#
# `solve_episode_pair` removes the leak at source: both voices are optimised
# TOGETHER on the merged grid (the sorted union of their attack onsets). On
# that grid every position is a common offset, so the realised vertical is
# always (leader_pl, follower_pl) and the hard constraints -- parallel
# perfects and unprepared strong-beat dissonance -- are checked on the TRUE
# realised surface (D013). A vertical the constraints forbid is infeasible by
# construction (D010 prevention, A005 deterministic). A conflict between two
# pinned knots makes the solve infeasible (returns None): that residue is a
# planner defect (#0054 -- re-pitch the knot), not a solver one.


@dataclass(frozen=True)
class PairVoiceInput:
    """One voice's problem for the joint pair solve.

    Mirrors the per-voice `solve_episode_voice` arguments. `is_above` is the
    register contract (this voice should sound above its partner); it drives
    the voice-crossing cost only.
    """
    rhythm_grid: list[tuple[Fraction, Fraction]]
    knots: list[EpisodeKnot]
    pl_low: int
    pl_high: int
    opening_degree: int
    is_above: bool
    # The voice's diatonic anchor `opening_octave * 7 + (opening_degree - 1)`,
    # the same base the renderer realises MIDI with (`base_pos + pl`). A pitch
    # level is an offset from THIS voice's own base; the two voices anchor at
    # different positions. Register costs (spacing, crossing) are facts about
    # the realised positions and MUST be measured in the shared frame
    # `base_pos + pl`, not the per-voice pl frame (#0059). Pitch-class facts
    # (dissonance, parallels) use `_pl_to_degree` and are anchor-independent,
    # so they are unaffected.
    base_pos: int
    chord_tones_per_beat: list[frozenset[int]] | None = None
    leading_tone_per_beat: list[int | None] | None = None
    figure_targets: list[int | None] | None = None
    contour_apex: int = 4
    contour_apex_pos: float = 0.65
    final_pl: int | None = None
    # #0054: soft interior knots. When knot_window > 0, this voice's INTERIOR
    # knots (not the first or last anchor) may deviate up to knot_window
    # diatonic steps from the skeleton pitch, paying knot_pull per step. The
    # skeleton stays authoritative wherever counterpoint permits; a knot
    # yields the minimal step only when a hard rule (parallel / strong-beat
    # dissonance) would otherwise make the pinned vertical infeasible -- the
    # planner-side "pick the nearest legal level" realised through the solve.
    knot_window: int = 0
    knot_pull: float = 0.0
    # When True, the LAST knot is also soft (within knot_window). Used for a
    # directed free tail, whose final knot is a target the tail steers toward
    # rather than a hard structural pin -- so it may yield the minimal step to
    # keep the realised surface clean. The first knot stays the hard anchor
    # (the continuity seed from the previous repetition).
    knot_soft_last: bool = False


def _vertical_dissonant(upper_degree: int, lower_degree: int, mode: str) -> bool:
    """True when the diatonic vertical (upper voice over lower voice) is
    dissonant. The interval class MUST be measured lower->upper: a fifth read
    from the bass is class 4 (consonant), but the same pair read top-down is
    class 3 (a fourth, dissonant). Tritones are dissonant regardless."""
    interval: int = (upper_degree - lower_degree) % 7
    tritone_set: frozenset[frozenset[int]] = (
        TRITONE_PAIRS_MAJOR if mode == "major" else TRITONE_PAIRS_MINOR
    )
    if frozenset({upper_degree, lower_degree}) in tritone_set:
        return True
    return interval not in CONSONANT_INTERVAL_CLASSES


def _dissonance_treated(
    approach_pl: int | None, voice_pl: int, departure_pl: int,
) -> bool:
    """True when a voice treats a dissonance it holds correctly: a
    suspension (held from the approach, resolving down by step) or an
    accented passing tone (step in, step out, one direction). Orientation-
    independent -- it concerns one voice's own melodic motion."""
    if (
        approach_pl is not None
        and approach_pl == voice_pl
        and departure_pl == voice_pl - 1
    ):
        return True
    if approach_pl is not None:
        a_step: int = abs(voice_pl - approach_pl)
        d_step: int = abs(departure_pl - voice_pl)
        a_dir: int = voice_pl - approach_pl
        d_dir: int = departure_pl - voice_pl
        if (
            a_step == 1 and d_step == 1
            and a_dir != 0 and d_dir != 0
            and (a_dir > 0) == (d_dir > 0)
        ):
            return True
    return False


def _pair_dissonance_cost(
    upper_degree: int,
    lower_degree: int,
    beat_strength: str,
    approach_pl: int | None,
    voice_pl: int,
    departure_pl: int,
    mode: str,
    config: SolverConfig,
) -> float:
    """Soft cost of an oriented vertical dissonance, attributed to the
    resolving voice (`voice_pl` = its sounding pl, `approach_pl`/`departure_pl`
    its prior/next attack). Mirrors `dissonance_at_departure` but with the
    interval measured lower->upper. The strong-beat ERROR case is hard-vetoed
    upstream; this still prices the prepared/passing strong dissonances."""
    interval: int = (upper_degree - lower_degree) % 7
    tritone_set: frozenset[frozenset[int]] = (
        TRITONE_PAIRS_MAJOR if mode == "major" else TRITONE_PAIRS_MINOR
    )
    is_tritone: bool = frozenset({upper_degree, lower_degree}) in tritone_set
    tritone: float = config.tritone_surcharge if is_tritone else 0.0
    if not is_tritone and interval in CONSONANT_INTERVAL_CLASSES:
        return 0.0
    if beat_strength == "strong":
        if (
            approach_pl is not None
            and approach_pl == voice_pl
            and departure_pl == voice_pl - 1
        ):
            return config.suspension_reward + tritone
        if approach_pl is not None:
            a_step: int = abs(voice_pl - approach_pl)
            d_step: int = abs(departure_pl - voice_pl)
            a_dir: int = voice_pl - approach_pl
            d_dir: int = departure_pl - voice_pl
            if (
                a_step == 1 and d_step == 1
                and a_dir != 0 and d_dir != 0
                and (a_dir > 0) == (d_dir > 0)
            ):
                return config.accented_passing_cost + tritone
        return config.unprepared_strong_dissonance + tritone
    approach_by_step: bool = (
        approach_pl is not None and abs(voice_pl - approach_pl) == 1
    )
    departure_by_step: bool = abs(departure_pl - voice_pl) == 1
    if approach_by_step and departure_by_step:
        weak: float = config.passing_tone_cost
    elif approach_by_step or departure_by_step:
        weak = config.half_resolved_cost
    else:
        weak = config.unresolved_dissonance_cost
    if beat_strength == "moderate":
        weak *= config.moderate_beat_multiplier
    return weak + tritone


@dataclass(frozen=True)
class PairBoundary:
    """The next repetition's pinned opening vertical, for the cross-rep
    boundary veto (#0023, prevention at source). The joint solve rejects a
    final vertical whose realised motion into this opening forms a parallel
    perfect -- the per-rep solve's one blind spot, since rep N+1's opening is
    fixed and outside rep N's grid. The follower's soft last knot guarantees a
    non-paralleling final vertical exists. MIDI is computed via the same
    (base_pos + pl) realisation the renderer uses, so the check sees the
    pitches that will actually sound."""
    next_leader_midi: int
    next_follower_midi: int
    leader_base_pos: int
    follower_base_pos: int
    root_pc: int
    scale: tuple[int, ...]


# Joint state: (leader_pp, leader_pv, follower_pp, follower_pv) -- each
# voice's two most recent ATTACK pitch levels (pv = currently sounding).
PairState = tuple[int, int, int, int]


# --- Tractability-spike instrumentation (v1.7 Phase 1 gate) ----------------
# When this sink is a list, `solve_episode_pair` appends one dict per call
# recording the real K=2 problem dimensions and the UNPRUNED reachable-state
# count per column (captured before the beam prune). This is the empirical
# baseline the joint-K spike (`joint_tractability.py`) validates its own K=2
# count against, and the real-input source it builds the joint-3 problem from.
# Default None: the production solve pays nothing and is byte-identical.
PAIR_SPIKE_SINK: list[dict] | None = None


def solve_episode_pair(
    leader: PairVoiceInput,
    follower: PairVoiceInput,
    metre: tuple[int, int],
    mode: str,
    phrase_position_start: float = 0.0,
    phrase_position_end: float = 1.0,
    config: SolverConfig | None = None,
    boundary: PairBoundary | None = None,
    debug_label: str | None = None,
) -> tuple[SolverResult, SolverResult] | None:
    """Co-optimise both episode voices on the merged grid.

    Returns (leader_result, follower_result) sampled at each voice's OWN
    grid, or None when the hard constraints admit no path -- a pinned-knot
    conflict the planner must resolve (#0054). The melodic costs of each
    voice fire at that voice's attacks; the pairwise costs and the hard
    parallel / strong-beat-dissonance vetoes fire on the realised vertical at
    every merged position.

    The follower is the voice licensed to suspend (a repeated pitch into a
    dissonant strong beat that then resolves down by step); the leader, like
    a cantus, may never repeat. The dissonance at a departed vertical is
    attributed to whichever voice attacks next (the resolver).
    """
    cfg: SolverConfig = config if config is not None else load_solver_config()

    # --- per-voice grids (reuse the single-voice builder) ---
    l_grid_pos: list[GridPosition] = _build_grid(
        rhythm_grid=leader.rhythm_grid, knots=leader.knots, metre=metre,
        chord_tones_per_beat=leader.chord_tones_per_beat,
        leading_tone_per_beat=leader.leading_tone_per_beat,
    )
    f_grid_pos: list[GridPosition] = _build_grid(
        rhythm_grid=follower.rhythm_grid, knots=follower.knots, metre=metre,
        chord_tones_per_beat=follower.chord_tones_per_beat,
        leading_tone_per_beat=follower.leading_tone_per_beat,
    )

    # Widen pl ranges to include all knot pls (the skeleton is authoritative).
    l_low: int = min([leader.pl_low] + [k.pitch_level for k in leader.knots])
    l_high: int = max([leader.pl_high] + [k.pitch_level for k in leader.knots])
    f_low: int = min([follower.pl_low] + [k.pitch_level for k in follower.knots])
    f_high: int = max([follower.pl_high] + [k.pitch_level for k in follower.knots])

    l_contour: list[int] = _compute_contour_targets(
        grid=l_grid_pos, pl_low=l_low, pl_high=l_high,
        contour_apex=leader.contour_apex, contour_apex_pos=leader.contour_apex_pos,
    )
    f_contour: list[int] = _compute_contour_targets(
        grid=f_grid_pos, pl_low=f_low, pl_high=f_high,
        contour_apex=follower.contour_apex, contour_apex_pos=follower.contour_apex_pos,
    )

    l_onset_idx: dict[Fraction, int] = {
        gp.onset: i for i, gp in enumerate(l_grid_pos)
    }
    f_onset_idx: dict[Fraction, int] = {
        gp.onset: i for i, gp in enumerate(f_grid_pos)
    }

    merged: list[Fraction] = sorted(set(l_onset_idx) | set(f_onset_idx))
    assert merged[0] == l_grid_pos[0].onset == f_grid_pos[0].onset, (
        "Both voices must open on the merged grid's first onset"
    )
    assert l_grid_pos[0].is_knot and f_grid_pos[0].is_knot, (
        "Both voices' first grid position must be a knot (the seed vertical)"
    )

    n: int = len(merged)
    beat: list[str] = [classify_beat(onset=o, metre=metre) for o in merged]

    def _voice_legal(
        grid_pos: list[GridPosition], lo: int, hi: int, window: int,
        soft_last: bool,
    ) -> tuple[list[list[int]], list[int | None]]:
        """Per-grid-index (legal pls, knot anchor). A non-knot ranges freely;
        a knot is the singleton skeleton pl -- except a soft knot (window > 0)
        which may deviate within +/-window and pays the knot_pull toward its
        anchor (#0054). Interior knots are soft; the last knot is soft only
        when soft_last; the first knot (the seed) is always the hard anchor."""
        gn: int = len(grid_pos)
        legal: list[list[int]] = []
        anchor: list[int | None] = []
        for i, gp in enumerate(grid_pos):
            if not gp.is_knot:
                legal.append(list(range(lo, hi + 1)))
                anchor.append(None)
                continue
            assert gp.knot_pl is not None
            kpl: int = gp.knot_pl
            is_interior: bool = 0 < i < gn - 1
            is_soft_last: bool = soft_last and i == gn - 1 and i > 0
            if window > 0 and (is_interior or is_soft_last):
                win: list[int] = [
                    pl for pl in range(kpl - window, kpl + window + 1)
                    if lo <= pl <= hi
                ]
                legal.append(win if win else [kpl])
                anchor.append(kpl)
            else:
                legal.append([kpl])
                anchor.append(None)
        return legal, anchor

    l_legal, l_anchor = _voice_legal(
        l_grid_pos, l_low, l_high, leader.knot_window, leader.knot_soft_last,
    )
    f_legal, f_anchor = _voice_legal(
        f_grid_pos, f_low, f_high, follower.knot_window, follower.knot_soft_last,
    )

    l_od: int = leader.opening_degree
    f_od: int = follower.opening_degree
    # Register frame offset (#0059): a follower pl `f_c` realises at diatonic
    # position `follower.base_pos + f_c`, a leader pl `l_c` at
    # `leader.base_pos + l_c`. Spacing and crossing are facts about those
    # realised positions, so compare the follower in the leader's frame by
    # adding `reg_off = follower.base_pos - leader.base_pos` to every follower
    # pl. When the two voices share an anchor (`reg_off = 0`) the comparison
    # is the raw-pl one, so same-octave pairs are byte-identical.
    reg_off: int = follower.base_pos - leader.base_pos
    # A soft last knot is not a hard termination target -- its knot_pull
    # already steers toward the anchor while leaving it free to yield a step.
    l_final: int | None = (
        None if leader.knot_soft_last and leader.knot_window > 0
        else (leader.final_pl if leader.final_pl is not None
              else l_grid_pos[-1].knot_pl)
    )
    f_final: int | None = (
        None if follower.knot_soft_last and follower.knot_window > 0
        else (follower.final_pl if follower.final_pl is not None
              else f_grid_pos[-1].knot_pl)
    )

    n_minus1: int = max(n - 1, 1)
    inf: float = INF

    # Seed: both voices attack the first onset (both knots).
    l_seed: int = l_grid_pos[0].knot_pl
    f_seed: int = f_grid_pos[0].knot_pl
    assert l_seed is not None and f_seed is not None
    seed: PairState = (l_seed, l_seed, f_seed, f_seed)

    cost_map: list[dict[PairState, float]] = [{} for _ in range(n)]
    pred_map: list[dict[PairState, PairState | None]] = [{} for _ in range(n)]
    cost_map[0][seed] = 0.0
    pred_map[0][seed] = None

    # Spike: per-column unpruned reachable-state counts (None = inactive).
    spike_cols: list[dict] | None = [] if PAIR_SPIKE_SINK is not None else None

    for p in range(1, n):
        o: Fraction = merged[p]
        bs: str = beat[p]
        prev_bs: str = beat[p - 1]
        phrase_frac: float = phrase_position_start + (
            (phrase_position_end - phrase_position_start) * (p / n_minus1)
        )
        phrase_frac_prev: float = phrase_position_start + (
            (phrase_position_end - phrase_position_start) * ((p - 1) / n_minus1)
        )

        l_i: int | None = l_onset_idx.get(o)
        f_i: int | None = f_onset_idx.get(o)
        l_att: bool = l_i is not None
        f_att: bool = f_i is not None

        l_cands_base: list[int] | None = l_legal[l_i] if l_att else None
        f_cands_base: list[int] | None = f_legal[f_i] if f_att else None
        l_anchor_p: int | None = l_anchor[l_i] if l_att else None
        f_anchor_p: int | None = f_anchor[f_i] if f_att else None
        # pp is "real" (history exists) only from a voice's 3rd attack on,
        # matching the single-voice t>=2 rule (its grid index >= 2).
        l_pp_real: bool = l_att and l_i >= 2
        f_pp_real: bool = f_att and f_i >= 2

        curr_cost: dict[PairState, float] = {}
        curr_pred: dict[PairState, PairState | None] = {}

        for st, base_cost in cost_map[p - 1].items():
            l_pp, l_pv, f_pp, f_pv = st
            l_cands: list[int] = l_cands_base if l_att else [l_pv]
            f_cands: list[int] = f_cands_base if f_att else [f_pv]

            l_pv_deg: int = _pl_to_degree(pl=l_pv, opening_degree=l_od)
            f_pv_deg: int = _pl_to_degree(pl=f_pv, opening_degree=f_od)

            for l_c in l_cands:
                l_c_deg: int = _pl_to_degree(pl=l_c, opening_degree=l_od)
                l_dir: int = l_c - l_pv
                for f_c in f_cands:
                    f_dir: int = f_c - f_pv

                    # --- HARD: spacing ceiling (HC2) ---
                    # Register distance in the realised frame (#0059).
                    f_c_reg: int = f_c + reg_off
                    if abs(l_c - f_c_reg) > cfg.max_spacing:
                        continue

                    f_c_deg: int = _pl_to_degree(pl=f_c, opening_degree=f_od)

                    # Oriented vertical (lower voice up): consonance/perfect
                    # class is direction-sensitive, so measure from whichever
                    # voice is the register bass to the voice above it. The
                    # leader's register contract (is_above) fixes the order.
                    if leader.is_above:
                        up_c_deg, lo_c_deg = l_c_deg, f_c_deg
                        up_pv_deg, lo_pv_deg = l_pv_deg, f_pv_deg
                    else:
                        up_c_deg, lo_c_deg = f_c_deg, l_c_deg
                        up_pv_deg, lo_pv_deg = f_pv_deg, l_pv_deg
                    curr_iv: int = (up_c_deg - lo_c_deg) % 7

                    # --- HARD: anti-stasis / suspension license ---
                    # Leader, like a cantus, may never repeat its sounding
                    # pitch on an attack.
                    if l_att and l_c == l_pv:
                        continue
                    f_repeat: bool = f_att and f_c == f_pv
                    susp_chain: float = 0.0
                    if f_repeat:
                        licensed: bool = (
                            bs == "strong"
                            and phrase_frac >= cfg.suspension_zone_onset
                            and (not f_pp_real or f_pp != f_pv)
                            and _vertical_dissonant(up_c_deg, lo_c_deg, mode)
                        )
                        if not licensed:
                            continue
                        if f_pp_real and f_pp == f_pv + 1:
                            susp_chain = cfg.suspension_chain_reward
                    # Suspension resolution: after a licensed follower repeat
                    # (its previous two attacks equal), the only legal next
                    # follower move is a step down (R015).
                    if (
                        f_att and f_pp_real and f_pp == f_pv
                        and f_c != f_pv - 1
                    ):
                        continue

                    both_move: bool = l_dir != 0 and f_dir != 0

                    # --- HARD: parallel perfects (HC3) on realised vertical ---
                    if both_move:
                        prev_iv: int = (up_pv_deg - lo_pv_deg) % 7
                        if (
                            prev_iv in PERFECT_INTERVAL_CLASSES
                            and curr_iv in PERFECT_INTERVAL_CLASSES
                            and prev_iv == curr_iv
                            and (f_dir > 0) == (l_dir > 0)
                        ):
                            continue
                        # HC6: similar-motion leaps into a perfect consonance
                        if (
                            (f_dir > 0) == (l_dir > 0)
                            and abs(f_dir) >= 2 and abs(l_dir) >= 2
                            and curr_iv in PERFECT_INTERVAL_CLASSES
                        ):
                            continue

                    # --- HARD: unprepared strong-beat dissonance (R015) on
                    # the DEPARTED vertical -- CADENCE-SCOPED (D012). The
                    # checker errors on an unprepared strong dissonance only at
                    # an authentic cadence and downgrades it to a warning
                    # elsewhere; D012 forbids applying the Fux-strict rule
                    # uniformly. So this is hard only in the pre-cadential zone
                    # (phrase_frac >= cadence_onset); outside it the dissonance
                    # stays a soft cost. "Unprepared" must be PROVABLE: it
                    # requires knowing the resolver's approach. When the only
                    # attacking voice has no in-solve approach history (the
                    # seed vertical, or a first attack -- its preparation is
                    # cross-boundary, e.g. the previous repetition's note),
                    # the dissonance is not provably unprepared, so it is not
                    # vetoed. Otherwise it is legal only where an attacker with
                    # known approach treats it (suspension or accented passing). ---
                    if (
                        prev_bs == "strong"
                        and phrase_frac_prev >= cfg.cadence_onset
                        and _vertical_dissonant(up_pv_deg, lo_pv_deg, mode)
                    ):
                        treated: bool = (
                            f_att and _dissonance_treated(
                                approach_pl=(f_pp if f_pp_real else None),
                                voice_pl=f_pv, departure_pl=f_c,
                            )
                        ) or (
                            l_att and _dissonance_treated(
                                approach_pl=(l_pp if l_pp_real else None),
                                voice_pl=l_pv, departure_pl=l_c,
                            )
                        )
                        approach_known: bool = (
                            (f_att and f_pp_real) or (l_att and l_pp_real)
                        )
                        if approach_known and not treated:
                            continue

                    # === SOFT COSTS ===
                    c: float = base_cost + susp_chain

                    # Soft-knot pull (#0054): a deviating interior knot pays
                    # toward its skeleton pitch, so the solve keeps the
                    # skeleton exact unless a hard rule forces a step away.
                    if l_anchor_p is not None and l_c != l_anchor_p:
                        c += leader.knot_pull * abs(l_c - l_anchor_p)
                    if f_anchor_p is not None and f_c != f_anchor_p:
                        c += follower.knot_pull * abs(f_c - f_anchor_p)

                    # Leader melodic (only when it attacks)
                    if l_att:
                        c += _voice_melodic_cost(
                            pp=(l_pp if l_pp_real else None), pv=l_pv, cc=l_c,
                            deg=l_c_deg, beat=bs, phrase_frac=phrase_frac,
                            final_pl=l_final,
                            chord_tones=l_grid_pos[l_i].chord_tones,
                            lt_deg=l_grid_pos[l_i].leading_tone_degree,
                            figure_t=(leader.figure_targets[l_i]
                                      if leader.figure_targets is not None else None),
                            contour_t=l_contour[l_i], cfg=cfg,
                            pp_deg=(_pl_to_degree(pl=l_pp, opening_degree=l_od)
                                    if l_pp_real else None),
                            pv_deg=l_pv_deg, mode=mode,
                        )
                    if f_att:
                        c += _voice_melodic_cost(
                            pp=(f_pp if f_pp_real else None), pv=f_pv, cc=f_c,
                            deg=f_c_deg, beat=bs, phrase_frac=phrase_frac,
                            final_pl=f_final,
                            chord_tones=f_grid_pos[f_i].chord_tones,
                            lt_deg=f_grid_pos[f_i].leading_tone_degree,
                            figure_t=(follower.figure_targets[f_i]
                                      if follower.figure_targets is not None else None),
                            contour_t=f_contour[f_i], cfg=cfg,
                            pp_deg=(_pl_to_degree(pl=f_pp, opening_degree=f_od)
                                    if f_pp_real else None),
                            pv_deg=f_pv_deg, mode=mode,
                        )

                    # Pairwise costs on the realised vertical (oriented).
                    c += motion_cost(
                        prev_follower_pl=f_pv, curr_follower_pl=f_c,
                        prev_leader_pl=l_pv, curr_leader_pl=l_c, config=cfg,
                    )
                    # Direct motion into a perfect consonance (similar motion).
                    if (
                        both_move and (f_dir > 0) == (l_dir > 0)
                        and curr_iv in PERFECT_INTERVAL_CLASSES
                    ):
                        c += cfg.direct_perfect_cost
                    c += spacing_cost(follower_pl=f_c_reg, leader_pl=l_c, config=cfg)
                    # Perfect consonance on a strong beat (soft taste cost).
                    if bs == "strong" and curr_iv in PERFECT_INTERVAL_CLASSES:
                        c += cfg.perfect_on_strong_cost
                    # Voice crossing: is_above means the LEADER sounds above
                    # the follower (the kernel's contract). Measured in the
                    # realised frame so an actual register inversion is seen
                    # even when the voices anchor in different octaves (#0059).
                    c += voice_crossing_cost(
                        follower_pl=f_c_reg, leader_pl=l_c,
                        is_above=leader.is_above, config=cfg,
                    )
                    # Dissonance soft cost on the departed vertical (oriented),
                    # attributed to the resolver (the voice attacking now).
                    # Weak/moderate dissonances stay soft; the strong-beat
                    # ERROR case was already hard-vetoed above.
                    if f_att:
                        c += _pair_dissonance_cost(
                            upper_degree=up_pv_deg, lower_degree=lo_pv_deg,
                            beat_strength=prev_bs,
                            approach_pl=(f_pp if f_pp_real else None),
                            voice_pl=f_pv, departure_pl=f_c,
                            mode=mode, config=cfg,
                        )
                    elif l_att:
                        c += _pair_dissonance_cost(
                            upper_degree=up_pv_deg, lower_degree=lo_pv_deg,
                            beat_strength=prev_bs,
                            approach_pl=(l_pp if l_pp_real else None),
                            voice_pl=l_pv, departure_pl=l_c,
                            mode=mode, config=cfg,
                        )

                    new_l_pp: int = l_pv if l_att else l_pp
                    new_l_pv: int = l_c if l_att else l_pv
                    new_f_pp: int = f_pv if f_att else f_pp
                    new_f_pv: int = f_c if f_att else f_pv
                    ns: PairState = (new_l_pp, new_l_pv, new_f_pp, new_f_pv)

                    if ns not in curr_cost or c < curr_cost[ns]:
                        curr_cost[ns] = c
                        curr_pred[ns] = st

        # Spike: capture the UNPRUNED reachable-state count for this column,
        # plus the predecessor count and candidate-vertical sizes that produced
        # it, before the beam prune discards the tail.
        if spike_cols is not None:
            spike_cols.append({
                "merged_pos": p,
                "beat": bs,
                "prev_states": len(cost_map[p - 1]),
                "l_cands": len(l_cands_base) if l_att else 1,
                "f_cands": len(f_cands_base) if f_att else 1,
                "unpruned_states": len(curr_cost),
            })

        # Beam prune
        if len(curr_cost) > cfg.beam_width:
            top = sorted(curr_cost.items(), key=lambda x: x[1])[:cfg.beam_width]
            curr_cost = {s: cc for s, cc in top}
            curr_pred = {s: curr_pred[s] for s, _cc in top}

        if not curr_cost:
            if debug_label is not None:
                _dbg(
                    f"{debug_label}: pair DP died at merged pos {p} "
                    f"onset={o} beat={bs} prev_beat={prev_bs} "
                    f"l_att={l_att} l_cands={l_cands_base} "
                    f"f_att={f_att} f_cands={f_cands_base} "
                    f"prev_states={len(cost_map[p - 1])}"
                )
            return None
        cost_map[p] = curr_cost
        pred_map[p] = curr_pred

    # Termination: prefer states matching both voices' final pls, and (when a
    # boundary is given) not paralleling into the next rep's pinned opening.
    def _boundary_ok(st: PairState) -> bool:
        if boundary is None:
            return True
        last_l: int = diatonic_pos_to_midi(
            pos=boundary.leader_base_pos + st[1],
            root_pc=boundary.root_pc, scale=boundary.scale,
        )
        last_f: int = diatonic_pos_to_midi(
            pos=boundary.follower_base_pos + st[3],
            root_pc=boundary.root_pc, scale=boundary.scale,
        )
        return not is_parallel_perfect_pair(
            a1=last_l, b1=last_f,
            a2=boundary.next_leader_midi, b2=boundary.next_follower_midi,
        )

    def _pick(require_final: bool, require_boundary: bool) -> PairState | None:
        chosen: PairState | None = None
        lo: float = inf
        for st, c in cost_map[n - 1].items():
            if require_final and l_final is not None and st[1] != l_final:
                continue
            if require_final and f_final is not None and st[3] != f_final:
                continue
            if require_boundary and not _boundary_ok(st):
                continue
            if c < lo:
                lo = c
                chosen = st
        return chosen

    # Final-pl match + boundary-clean is the ideal; relax the boundary, then
    # the final-pl match, before giving up (the soft last knot almost always
    # offers a boundary-clean final vertical).
    best: PairState | None = (
        _pick(require_final=True, require_boundary=True)
        or _pick(require_final=False, require_boundary=True)
        or _pick(require_final=True, require_boundary=False)
        or _pick(require_final=False, require_boundary=False)
    )
    if best is None:
        return None
    best_cost: float = cost_map[n - 1][best]

    # Backtrack the merged path, then sample each voice at its own grid.
    path: list[PairState] = [best]
    for p in range(n - 1, 0, -1):
        pr: PairState | None = pred_map[p].get(path[-1])
        assert pr is not None, f"Pair backtrack failed at merged position {p}"
        path.append(pr)
    path.reverse()

    l_pls_by_onset: dict[Fraction, int] = {}
    f_pls_by_onset: dict[Fraction, int] = {}
    for p, st in enumerate(path):
        l_pls_by_onset[merged[p]] = st[1]
        f_pls_by_onset[merged[p]] = st[3]

    l_pls: list[int] = [l_pls_by_onset[gp.onset] for gp in l_grid_pos]
    f_pls: list[int] = [f_pls_by_onset[gp.onset] for gp in f_grid_pos]
    l_degs: list[int] = [_pl_to_degree(pl=pl, opening_degree=l_od) for pl in l_pls]
    f_degs: list[int] = [_pl_to_degree(pl=pl, opening_degree=f_od) for pl in f_pls]

    leader_result: SolverResult = SolverResult(
        degrees=tuple(l_degs), pitch_levels=tuple(l_pls),
        total_cost=best_cost, cost_breakdown=tuple({} for _ in l_pls),
    )
    follower_result: SolverResult = SolverResult(
        degrees=tuple(f_degs), pitch_levels=tuple(f_pls),
        total_cost=best_cost, cost_breakdown=tuple({} for _ in f_pls),
    )

    if PAIR_SPIKE_SINK is not None:
        assert spike_cols is not None
        PAIR_SPIKE_SINK.append({
            "n": n,
            "l_domain": l_high - l_low + 1,
            "f_domain": f_high - f_low + 1,
            "beam_width": cfg.beam_width,
            "columns": spike_cols,
            "leader": leader,
            "follower": follower,
            "metre": metre,
            "mode": mode,
        })

    return (leader_result, follower_result)


def _voice_melodic_cost(
    pp: int | None,
    pv: int,
    cc: int,
    deg: int,
    beat: str,
    phrase_frac: float,
    final_pl: int | None,
    chord_tones: frozenset[int] | None,
    lt_deg: int | None,
    figure_t: int | None,
    contour_t: int,
    cfg: SolverConfig,
    pp_deg: int | None,
    pv_deg: int,
    mode: str,
) -> float:
    """A single voice's melodic (voice-internal) cost for an attack moving
    pv -> cc. Mirrors the melodic terms of `transition_cost`; the run penalty
    is omitted to match `_find_path`'s inner loop. pp_deg/pv_deg/mode are
    threaded only for the exposed-melodic-tritone term (#0062/#0063), which
    must price the follower path too -- the leader-only wiring was inert for
    seed 42 (its tritone is in the follower voice)."""
    total: float = step_cost(prev_pl=pv, curr_pl=cc, config=cfg)
    total += leap_recovery_cost(prev_prev_pl=pp, prev_pl=pv, curr_pl=cc, config=cfg)
    total += zigzag_cost(prev_prev_pl=pp, prev_pl=pv, curr_pl=cc, config=cfg)
    total += pitch_return_cost(prev_prev_pl=pp, curr_pl=cc, config=cfg)
    total += melodic_tritone_penalty(
        prev_prev_pl=pp, prev_pl=pv, curr_pl=cc,
        prev_prev_degree=pp_deg, prev_degree=pv_deg, mode=mode, config=cfg,
    )
    total += chord_tone_cost(
        follower_degree=deg, chord_tones=chord_tones,
        beat_strength=beat, config=cfg,
    )
    if lt_deg is not None and deg == lt_deg:
        total += cfg.leading_tone_bonus
    if final_pl is not None:
        total += phrase_position_cost(
            curr_pl=cc, target_pl=final_pl,
            phrase_position=phrase_frac, config=cfg,
        )
    if figure_t is not None:
        total += cfg.figure_target_cost * abs(cc - figure_t)
    else:
        total += contour_cost(curr_pl=cc, contour_target_pl=contour_t, config=cfg)
    return total


# ---------------------------------------------------------------------------
# Joint N-voice solve (approach A — v1.7 Phase 5c / #0081)
# ---------------------------------------------------------------------------
#
# `solve_episode_pair` co-optimises TWO voices on the merged grid; the third
# (consort middle) voice was layered reactively against the frozen outer pair
# (`episode_renderer._layer_middle_voice`), and that reactive layer is exactly
# what falls silent in #0081. OD-1 ruled approach A — the joint solve over
# co-equal contenders — the destination. `solve_episode_joint` is that solve,
# generalised to K co-equal FREE voices.
#
# It is the EPISODE solver: during an episode no voice states the subject, so
# all present voices are co-equal contenders (K = voice_count). A voice that is
# legitimately PRIOR — a continuo bass, a ground bass, a voice currently
# stating the subject — is NOT a contender; it stays frozen context on the
# existing `solve_episode_voice(frozen_neighbours=...)` path (the continuo-bass
# exception, OD-1). So this function takes only free voices and no frozen
# context: K here is the co-equal count, < voice_count whenever a prior voice
# is present.
#
# The model is `solve_episode_pair`'s, lifted from one pair to every pair:
#   * each free voice's full melodic cost via `_voice_melodic_cost` (the SAME
#     follower-path cost every voice now pays — consolidating the two-cost-path
#     trap, [[episode-solver-two-cost-paths]]: a term in only one path is inert
#     for the others, and in a joint solve every voice is its own line);
#   * every PAIRWISE term (motion, direct-perfect, dissonance, voice-crossing,
#     perfect-on-strong) summed over all C(K,2) pairs, oriented by realised
#     register (#0059); spacing (hard ceiling + soft cost) between ADJACENT
#     voices in realised order only — soprano-to-bass distance is not a spacing
#     fault, only neighbour distance is;
#   * the hard vetoes — anti-stasis/suspension per voice, parallel-perfect
#     (HC3) and similar-leap-into-perfect (HC6) over all pairs, pre-cadential
#     strong-beat dissonance (R015, D012 cadence-scoped) over all pairs.
# Beam-pruned per column exactly as the pair solve, so the joint state space
# stays bounded (A005: deterministic, no RNG; the beam is order-stable).
JointState = tuple[int, ...]  # flat (pp0, pv0, pp1, pv1, ...), one pair per voice


def _joint_legal_anchor(
    grid_pos: list[GridPosition], lo: int, hi: int, window: int, soft_last: bool,
) -> tuple[list[list[int]], list[int | None]]:
    """Per-grid-index (legal pls, soft-knot anchor) for one free voice. Mirrors
    `solve_episode_pair._voice_legal`: a non-knot ranges freely; a knot is its
    singleton skeleton pl, except a soft interior knot (or the last knot when
    soft_last) which may deviate within +/-window and pays the pull toward its
    anchor (#0054). The first knot (the seed) is always the hard anchor."""
    gn: int = len(grid_pos)
    legal: list[list[int]] = []
    anchor: list[int | None] = []
    for i, gp in enumerate(grid_pos):
        if not gp.is_knot:
            legal.append(list(range(lo, hi + 1)))
            anchor.append(None)
            continue
        assert gp.knot_pl is not None
        kpl: int = gp.knot_pl
        is_interior: bool = 0 < i < gn - 1
        is_soft_last: bool = soft_last and i == gn - 1 and i > 0
        if window > 0 and (is_interior or is_soft_last):
            win: list[int] = [
                pl for pl in range(kpl - window, kpl + window + 1) if lo <= pl <= hi
            ]
            legal.append(win if win else [kpl])
            anchor.append(kpl)
        else:
            legal.append([kpl])
            anchor.append(None)
    return legal, anchor


def solve_episode_joint(
    voices: list[PairVoiceInput],
    metre: tuple[int, int],
    mode: str,
    phrase_position_start: float = 0.0,
    phrase_position_end: float = 1.0,
    config: SolverConfig | None = None,
    debug_label: str | None = None,
) -> tuple[SolverResult, ...] | None:
    """Co-optimise K co-equal free voices on their merged attack grid
    (approach A, OD-1). `voices` is in nominal register order, TOP FIRST
    (index 0 = highest); that order is the voice-crossing contract (voice a
    should sound above voice b for a < b). Returns one SolverResult per voice,
    sampled at that voice's OWN grid, or None when the hard constraints admit
    no path. K=2 is handled by `solve_episode_pair` (untouched, byte-identical
    corpus); the renderer routes here only at K>=3.

    Each voice's melodic cost fires at its own attacks; the pairwise costs and
    the hard parallel / strong-beat-dissonance vetoes fire on the realised
    vertical at every merged position, folded over all voice pairs. The
    register frame is shared (#0059): a voice's pl `c` realises at diatonic
    position `voices[i].base_pos + c`, so spacing and crossing compare realised
    positions, while pitch-class facts (dissonance, parallels) go through
    `_pl_to_degree` and are anchor-independent. A free voice may suspend
    (repeat into a licensed strong-beat dissonance resolving down by step) —
    voice-agnostic (D011), unlike the pair where only the follower may.
    """
    cfg: SolverConfig = config if config is not None else load_solver_config()
    k: int = len(voices)
    assert k >= 2, "joint solve needs at least two co-equal voices"

    grids: list[list[GridPosition]] = [
        _build_grid(
            rhythm_grid=v.rhythm_grid, knots=v.knots, metre=metre,
            chord_tones_per_beat=v.chord_tones_per_beat,
            leading_tone_per_beat=v.leading_tone_per_beat,
        )
        for v in voices
    ]
    lows: list[int] = [
        min([v.pl_low] + [kn.pitch_level for kn in v.knots]) for v in voices
    ]
    highs: list[int] = [
        max([v.pl_high] + [kn.pitch_level for kn in v.knots]) for v in voices
    ]
    contours: list[list[int]] = [
        _compute_contour_targets(
            grid=grids[i], pl_low=lows[i], pl_high=highs[i],
            contour_apex=voices[i].contour_apex,
            contour_apex_pos=voices[i].contour_apex_pos,
        )
        for i in range(k)
    ]
    onset_idx: list[dict[Fraction, int]] = [
        {gp.onset: j for j, gp in enumerate(grids[i])} for i in range(k)
    ]
    merged: list[Fraction] = sorted(set().union(*[set(d) for d in onset_idx]))
    n: int = len(merged)
    assert all(merged[0] == grids[i][0].onset for i in range(k)), (
        "every voice must open on the merged grid's first onset"
    )
    assert all(grids[i][0].is_knot for i in range(k)), (
        "every voice's first grid position must be a knot (the seed vertical)"
    )
    beat: list[str] = [classify_beat(onset=o, metre=metre) for o in merged]

    legals: list[list[list[int]]] = []
    anchors: list[list[int | None]] = []
    for i in range(k):
        lg, an = _joint_legal_anchor(
            grids[i], lows[i], highs[i], voices[i].knot_window,
            voices[i].knot_soft_last,
        )
        legals.append(lg)
        anchors.append(an)

    ods: list[int] = [v.opening_degree for v in voices]
    bases: list[int] = [v.base_pos for v in voices]
    pulls: list[float] = [v.knot_pull for v in voices]
    # A soft last knot is steered by its pull, not pinned as a hard final.
    finals: list[int | None] = [
        None if voices[i].knot_soft_last and voices[i].knot_window > 0
        else (voices[i].final_pl if voices[i].final_pl is not None
              else grids[i][-1].knot_pl)
        for i in range(k)
    ]

    n_minus1: int = max(n - 1, 1)

    seeds: list[int] = [grids[i][0].knot_pl for i in range(k)]
    assert all(s is not None for s in seeds), "every voice must open on a knot"
    seed: JointState = tuple(x for s in seeds for x in (s, s))

    cost_map: list[dict[JointState, float]] = [{} for _ in range(n)]
    pred_map: list[dict[JointState, JointState | None]] = [{} for _ in range(n)]
    cost_map[0][seed] = 0.0
    pred_map[0][seed] = None

    tritone_set: frozenset[frozenset[int]] = (
        TRITONE_PAIRS_MAJOR if mode == "major" else TRITONE_PAIRS_MINOR
    )

    for p in range(1, n):
        o: Fraction = merged[p]
        bs: str = beat[p]
        prev_bs: str = beat[p - 1]
        phrase_frac: float = phrase_position_start + (
            (phrase_position_end - phrase_position_start) * (p / n_minus1)
        )
        phrase_frac_prev: float = phrase_position_start + (
            (phrase_position_end - phrase_position_start) * ((p - 1) / n_minus1)
        )

        idx: list[int | None] = [onset_idx[i].get(o) for i in range(k)]
        att: list[bool] = [idx[i] is not None for i in range(k)]
        pp_real: list[bool] = [att[i] and idx[i] >= 2 for i in range(k)]
        cand_base: list[list[int] | None] = [
            legals[i][idx[i]] if att[i] else None for i in range(k)
        ]
        anchor_p: list[int | None] = [
            anchors[i][idx[i]] if att[i] else None for i in range(k)
        ]
        chord_t: list[frozenset[int] | None] = [
            grids[i][idx[i]].chord_tones if att[i] else None for i in range(k)
        ]
        lt_deg: list[int | None] = [
            grids[i][idx[i]].leading_tone_degree if att[i] else None
            for i in range(k)
        ]
        figure_t: list[int | None] = [
            (voices[i].figure_targets[idx[i]]
             if att[i] and voices[i].figure_targets is not None else None)
            for i in range(k)
        ]
        contour_t: list[int] = [
            contours[i][idx[i]] if att[i] else 0 for i in range(k)
        ]

        curr_cost: dict[JointState, float] = {}
        curr_pred: dict[JointState, JointState | None] = {}

        for st, base_cost in cost_map[p - 1].items():
            pv: list[int] = [st[2 * i + 1] for i in range(k)]
            pp: list[int] = [st[2 * i] for i in range(k)]
            cands: list[list[int]] = [
                cand_base[i] if att[i] else [pv[i]] for i in range(k)
            ]
            pv_deg: list[int] = [
                _pl_to_degree(pl=pv[i], opening_degree=ods[i]) for i in range(k)
            ]

            for combo in product(*cands):
                # --- HARD: anti-stasis / suspension license (per voice) ---
                vetoed: bool = False
                susp_chain: float = 0.0
                for i in range(k):
                    if not att[i]:
                        continue
                    # Suspension resolution: a voice that repeated last attack
                    # (it suspended) may only step down now (R015).
                    if pp_real[i] and pp[i] == pv[i] and combo[i] != pv[i] - 1:
                        vetoed = True
                        break
                    if combo[i] != pv[i]:
                        continue
                    # A repeat is admitted only as a licensed suspension: a
                    # strong beat in the suspension zone, dissonant against at
                    # least one other sounding voice, not already chained.
                    if not (bs == "strong" and phrase_frac >= cfg.suspension_zone_onset):
                        vetoed = True
                        break
                    if pp_real[i] and pp[i] == pv[i]:
                        vetoed = True
                        break
                    deg_i: int = pv_deg[i]
                    diss_any: bool = False
                    for j in range(k):
                        if j == i:
                            continue
                        deg_j: int = _pl_to_degree(pl=combo[j], opening_degree=ods[j])
                        r_i: int = bases[i] + combo[i]
                        r_j: int = bases[j] + combo[j]
                        up_d, lo_d = (deg_i, deg_j) if r_i >= r_j else (deg_j, deg_i)
                        if (
                            frozenset({deg_i, deg_j}) in tritone_set
                            or (up_d - lo_d) % 7 not in CONSONANT_INTERVAL_CLASSES
                        ):
                            diss_any = True
                            break
                    if not diss_any:
                        vetoed = True
                        break
                    if pp_real[i] and pp[i] == pv[i] + 1:
                        susp_chain += cfg.suspension_chain_reward
                if vetoed:
                    continue

                r_now: list[int] = [bases[i] + combo[i] for i in range(k)]
                r_prev: list[int] = [bases[i] + pv[i] for i in range(k)]
                degs_now: list[int] = [
                    _pl_to_degree(pl=combo[i], opening_degree=ods[i]) for i in range(k)
                ]

                # --- HARD: spacing ceiling between adjacent voices (realised) ---
                order: list[int] = sorted(range(k), key=lambda i: r_now[i])
                for a, b in zip(order, order[1:]):
                    if r_now[b] - r_now[a] > cfg.max_spacing:
                        vetoed = True
                        break
                if vetoed:
                    continue

                # --- HARD: all-pair parallel-perfect (HC3) and HC6 ---
                for a in range(k):
                    for b in range(a + 1, k):
                        a_dir: int = combo[a] - pv[a]
                        b_dir: int = combo[b] - pv[b]
                        if a_dir == 0 or b_dir == 0:
                            continue
                        if (a_dir > 0) != (b_dir > 0):
                            continue
                        if r_now[a] >= r_now[b]:
                            up, lo = a, b
                        else:
                            up, lo = b, a
                        prev_iv: int = (
                            _pl_to_degree(pl=pv[up], opening_degree=ods[up])
                            - _pl_to_degree(pl=pv[lo], opening_degree=ods[lo])
                        ) % 7
                        curr_iv: int = (degs_now[up] - degs_now[lo]) % 7
                        if (
                            prev_iv in PERFECT_INTERVAL_CLASSES
                            and curr_iv in PERFECT_INTERVAL_CLASSES
                            and prev_iv == curr_iv
                        ):
                            vetoed = True
                            break
                        if (
                            abs(a_dir) >= 2 and abs(b_dir) >= 2
                            and curr_iv in PERFECT_INTERVAL_CLASSES
                        ):
                            vetoed = True
                            break
                    if vetoed:
                        break
                if vetoed:
                    continue

                # --- HARD: pre-cadential strong-beat dissonance (R015, D012
                # cadence-scoped) on the departed vertical, over all pairs. The
                # dissonance must be provably unprepared: a resolver (an
                # attacking voice in the pair) with a known approach must treat
                # it (suspension / accented passing), else it is vetoed. When no
                # attacker has an in-solve approach the preparation is
                # cross-boundary and the vertical is not provably unprepared. ---
                if prev_bs == "strong" and phrase_frac_prev >= cfg.cadence_onset:
                    for a in range(k):
                        for b in range(a + 1, k):
                            if r_prev[a] >= r_prev[b]:
                                up, lo = a, b
                            else:
                                up, lo = b, a
                            up_pd: int = _pl_to_degree(pl=pv[up], opening_degree=ods[up])
                            lo_pd: int = _pl_to_degree(pl=pv[lo], opening_degree=ods[lo])
                            if not _vertical_dissonant(up_pd, lo_pd, mode):
                                continue
                            approach_known: bool = False
                            treated: bool = False
                            for v_idx in (a, b):
                                if not att[v_idx]:
                                    continue
                                if pp_real[v_idx]:
                                    approach_known = True
                                if _dissonance_treated(
                                    approach_pl=(pp[v_idx] if pp_real[v_idx] else None),
                                    voice_pl=pv[v_idx], departure_pl=combo[v_idx],
                                ):
                                    treated = True
                            if approach_known and not treated:
                                vetoed = True
                                break
                        if vetoed:
                            break
                    if vetoed:
                        continue

                # === SOFT COSTS ===
                c: float = base_cost + susp_chain

                # Soft-knot pull (#0054): a deviating soft knot pays toward its
                # skeleton pitch.
                for i in range(k):
                    if anchor_p[i] is not None and combo[i] != anchor_p[i]:
                        c += pulls[i] * abs(combo[i] - anchor_p[i])

                # Each attacking voice's full melodic cost (the consolidated
                # follower-path cost — every co-equal voice pays it).
                for i in range(k):
                    if not att[i]:
                        continue
                    c += _voice_melodic_cost(
                        pp=(pp[i] if pp_real[i] else None), pv=pv[i], cc=combo[i],
                        deg=degs_now[i], beat=bs, phrase_frac=phrase_frac,
                        final_pl=finals[i],
                        chord_tones=chord_t[i], lt_deg=lt_deg[i],
                        figure_t=figure_t[i], contour_t=contour_t[i], cfg=cfg,
                        pp_deg=(_pl_to_degree(pl=pp[i], opening_degree=ods[i])
                                if pp_real[i] else None),
                        pv_deg=pv_deg[i], mode=mode,
                    )

                # Pairwise costs on the realised vertical, summed over all pairs.
                # Spacing is adjacent-only (handled inside via realised order
                # being irrelevant to the soft curve — every pair's distance is
                # priced, but the hard ceiling above already bounds non-adjacent
                # pairs; the soft spacing curve on a wide soprano-bass pair adds
                # only the benign "wide" term, matching the pair solve's single
                # pairing being the adjacent one).
                for a in range(k):
                    for b in range(a + 1, k):
                        if r_now[a] >= r_now[b]:
                            up, lo = a, b
                        else:
                            up, lo = b, a
                        up_cd: int = degs_now[up]
                        lo_cd: int = degs_now[lo]
                        curr_iv2: int = (up_cd - lo_cd) % 7
                        a_dir2: int = combo[a] - pv[a]
                        b_dir2: int = combo[b] - pv[b]

                        c += motion_cost(
                            prev_follower_pl=pv[b], curr_follower_pl=combo[b],
                            prev_leader_pl=pv[a], curr_leader_pl=combo[a], config=cfg,
                        )
                        if (
                            a_dir2 != 0 and b_dir2 != 0 and (a_dir2 > 0) == (b_dir2 > 0)
                            and curr_iv2 in PERFECT_INTERVAL_CLASSES
                        ):
                            c += cfg.direct_perfect_cost
                        if bs == "strong" and curr_iv2 in PERFECT_INTERVAL_CLASSES:
                            c += cfg.perfect_on_strong_cost

                # Spacing soft cost: adjacent realised pairs only.
                for a, b in zip(order, order[1:]):
                    c += spacing_cost(
                        follower_pl=r_now[b], leader_pl=r_now[a], config=cfg,
                    )

                # Voice crossing: nominal order is the contract (a above b for
                # a < b); cost when the realised register inverts it (#0059).
                for a in range(k):
                    for b in range(a + 1, k):
                        c += voice_crossing_cost(
                            follower_pl=r_now[b], leader_pl=r_now[a],
                            is_above=True, config=cfg,
                        )

                # Dissonance soft cost on the departed vertical (oriented),
                # attributed once per pair to a resolving attacker.
                for a in range(k):
                    for b in range(a + 1, k):
                        resolver: int | None = (
                            a if att[a] else (b if att[b] else None)
                        )
                        if resolver is None:
                            continue
                        if r_prev[a] >= r_prev[b]:
                            up, lo = a, b
                        else:
                            up, lo = b, a
                        c += _pair_dissonance_cost(
                            upper_degree=_pl_to_degree(pl=pv[up], opening_degree=ods[up]),
                            lower_degree=_pl_to_degree(pl=pv[lo], opening_degree=ods[lo]),
                            beat_strength=prev_bs,
                            approach_pl=(pp[resolver] if pp_real[resolver] else None),
                            voice_pl=pv[resolver], departure_pl=combo[resolver],
                            mode=mode, config=cfg,
                        )

                ns: JointState = tuple(
                    x
                    for i in range(k)
                    for x in ((pv[i], combo[i]) if att[i] else (pp[i], pv[i]))
                )
                if ns not in curr_cost or c < curr_cost[ns]:
                    curr_cost[ns] = c
                    curr_pred[ns] = st

        if len(curr_cost) > cfg.beam_width:
            top = sorted(curr_cost.items(), key=lambda x: x[1])[:cfg.beam_width]
            curr_cost = {s: cc for s, cc in top}
            curr_pred = {s: curr_pred[s] for s, _cc in top}

        if not curr_cost:
            if debug_label is not None:
                _dbg(
                    f"{debug_label}: joint DP died at merged pos {p} onset={o} "
                    f"beat={bs} att={att} prev_states={len(cost_map[p - 1])}"
                )
            return None
        cost_map[p] = curr_cost
        pred_map[p] = curr_pred

    # Termination: prefer states matching every voice's final pl (a hard last
    # knot); relax to lowest cost when no state matches (soft-last voices).
    def _pick(require_final: bool) -> JointState | None:
        chosen: JointState | None = None
        lo_c: float = INF
        for st, cc in cost_map[n - 1].items():
            if require_final and any(
                finals[i] is not None and st[2 * i + 1] != finals[i]
                for i in range(k)
            ):
                continue
            if cc < lo_c:
                lo_c = cc
                chosen = st
        return chosen

    best: JointState | None = _pick(require_final=True) or _pick(require_final=False)
    if best is None:
        return None
    best_cost: float = cost_map[n - 1][best]

    path: list[JointState] = [best]
    for p in range(n - 1, 0, -1):
        pr: JointState | None = pred_map[p].get(path[-1])
        assert pr is not None, f"joint backtrack failed at merged position {p}"
        path.append(pr)
    path.reverse()

    results: list[SolverResult] = []
    for i in range(k):
        pls_by_onset: dict[Fraction, int] = {
            merged[p]: st[2 * i + 1] for p, st in enumerate(path)
        }
        pls: list[int] = [pls_by_onset[gp.onset] for gp in grids[i]]
        degs: list[int] = [
            _pl_to_degree(pl=pl, opening_degree=ods[i]) for pl in pls
        ]
        results.append(SolverResult(
            degrees=tuple(degs), pitch_levels=tuple(pls),
            total_cost=best_cost, cost_breakdown=tuple({} for _ in pls),
        ))
    return tuple(results)
