"""Named soft-cost term functions for the episode solver.

These are the single source of truth for the solver's soft (non-veto) cost
terms. Each is a pure function of its arguments and a `SolverConfig`: it
reads no module-level mutable state and mutates none of its arguments.

Two kinds of term live here:

* **Melodic (voice-internal)** terms — `step_cost`, `leap_recovery_cost`,
  `zigzag_cost`, `pitch_return_cost`, `run_penalty`, `melodic_tritone_penalty`,
  `chord_tone_cost`, `phrase_position_cost`, `contour_cost`. These are a
  function of one voice's own pitch trajectory. They are the terms unified
  across the sites that priced them (`_voice_melodic_cost` and
  `transition_cost` call them directly; `_find_path` keeps a hand-inlined copy
  as a performance contract, guarded by the equivalence test in
  `tests/solver_cost_equivalence_test.py` so the two cannot drift).

* **Pairwise** terms — `motion_cost`, `direct_perfect_cost`,
  `dissonance_at_departure`, `spacing_cost`, `interval_quality_cost`,
  `voice_crossing_cost`. These price one voice against a partner. The
  orientation frame differs between the leader path (`_find_path`) and the
  pair path (`solve_episode_pair`); those forks are deliberately NOT unified.
"""
from __future__ import annotations

from episode.solver_types import (
    PERFECT_INTERVAL_CLASSES,
    SolverConfig,
    TRITONE_PAIRS_MAJOR,
    TRITONE_PAIRS_MINOR,
)
from episode.voice_leading import (
    DissonanceClass,
    dissonance_class,
    is_crossed,
)

# ---------------------------------------------------------------------------
# Melodic (voice-internal) terms
# ---------------------------------------------------------------------------


def step_cost(
    prev_pl: int,
    curr_pl: int,
    config: SolverConfig,
) -> float:
    step: int = abs(curr_pl - prev_pl)
    if step < len(config.step_costs):
        return config.step_costs[step]
    return config.step_beyond_octave_base + config.step_beyond_octave_per * (step - 7)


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
# Pairwise terms
# ---------------------------------------------------------------------------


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
    # Classify the vertical via the shared taxonomy (#0090). CONSONANCE returns
    # zero; the tritone surcharge rides only on the TRITONE class, exactly as
    # the former open-coded `is_tritone` flag did. The strong/weak-beat policy
    # below is this caller's own.
    cls: DissonanceClass = dissonance_class(
        upper_degree=follower_degree, lower_degree=leader_degree, mode=mode,
    )
    if cls == DissonanceClass.CONSONANCE:
        return 0.0

    tritone: float = (
        config.tritone_surcharge if cls == DissonanceClass.TRITONE else 0.0
    )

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


def voice_crossing_cost(
    follower_pl: int,
    leader_pl: int,
    is_above: bool,
    config: SolverConfig,
) -> float:
    # `is_above` is the LEADER's side (the kernel's contract), so the FOLLOWER
    # is on the opposite side; a crossing is the follower landing on the wrong
    # side of the leader. The shared predicate decides crossing (#0090); the
    # depth/cost weighting is this caller's own policy.
    if not is_crossed(
        pos=follower_pl, other_pos=leader_pl, pos_is_above=not is_above,
    ):
        return 0.0
    depth: int = abs(follower_pl - leader_pl)
    return config.voice_crossing_base + config.voice_crossing_per_step * depth
