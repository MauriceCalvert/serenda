"""Melodic (voice-internal) soft-cost term functions for the episode solver.

Each term is a pure function of one voice's own pitch trajectory and a
`SolverConfig`: it reads no module-level mutable state and mutates none of its
arguments. These are the terms unified across the sites that priced them
(`_voice_melodic_cost` and `transition_cost` call them directly; `_find_path`
keeps a hand-inlined copy as a performance contract, guarded by the equivalence
test in `tests/solver_cost_equivalence_test.py` so the two cannot drift).

Re-exported through the `episode.solver_costs` facade so external callers keep
their original import path.
"""
from __future__ import annotations

from episode.solver_types import (
    SolverConfig,
    TRITONE_PAIRS_MAJOR,
    TRITONE_PAIRS_MINOR,
)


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
