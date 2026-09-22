"""Named soft-cost term functions for the episode solver.

These are the single source of truth for the solver's soft (non-veto) cost
terms. Each is a pure function of its arguments and a `SolverConfig`: it
reads no module-level mutable state and mutates none of its arguments.

Two kinds of term live here:

* **Melodic (voice-internal)** terms -- `step_cost`, `leap_recovery_cost`,
  `zigzag_cost`, `pitch_return_cost`, `run_penalty`, `melodic_tritone_penalty`,
  `chord_tone_cost`, `phrase_position_cost`, `contour_cost`. These are a
  function of one voice's own pitch trajectory. They are the terms unified
  across the sites that priced them (`_voice_melodic_cost` and
  `transition_cost` call them directly; `_find_path` keeps a hand-inlined copy
  as a performance contract, guarded by the equivalence test in
  `tests/solver_cost_equivalence_test.py` so the two cannot drift). They live
  in `episode.solver_costs_melodic`.

* **Pairwise** terms -- `motion_cost`, `direct_perfect_cost`,
  `dissonance_at_departure`, `spacing_cost`, `interval_quality_cost`,
  `voice_crossing_cost`. These price one voice against a partner. The
  orientation frame differs between the leader path (`_find_path`) and the
  pair path (`solve_episode_pair`); those forks are deliberately NOT unified.
  They live in `episode.solver_costs_pairwise`.

* **Beat-octave** term -- `beat_octave_term` (W4): an octave/unison on two
  consecutive beats with a voice moving between them, priced in the joint pair
  solve only. It reads the pair DP's own states and backpointers (the previous
  beat may lie several merged onsets back), so its signature is the pair
  loop's, not a partner's two pitches. It lives in `episode.solver_costs_beat`.

This module is the stable facade: every term is re-exported here so external
callers keep importing from `episode.solver_costs` unchanged.
"""
from __future__ import annotations

from episode.solver_costs_beat import beat_octave_term
from episode.solver_costs_melodic import (
    chord_tone_cost,
    contour_cost,
    leap_recovery_cost,
    melodic_tritone_penalty,
    phrase_position_cost,
    pitch_return_cost,
    run_penalty,
    step_cost,
    zigzag_cost,
)
from episode.solver_costs_pairwise import (
    direct_perfect_cost,
    dissonance_at_departure,
    interval_quality_cost,
    motion_cost,
    spacing_cost,
    voice_crossing_cost,
)

__all__ = [
    "beat_octave_term",
    "chord_tone_cost",
    "contour_cost",
    "direct_perfect_cost",
    "dissonance_at_departure",
    "interval_quality_cost",
    "leap_recovery_cost",
    "melodic_tritone_penalty",
    "motion_cost",
    "phrase_position_cost",
    "pitch_return_cost",
    "run_penalty",
    "spacing_cost",
    "step_cost",
    "voice_crossing_cost",
    "zigzag_cost",
]
