"""Hard constraints and the tested composite transition cost.

`hard_constraint_cost` and `transition_cost` are the falsifiable REFERENCE
surface for the single-voice cost model: they are production-dead (only tests
call them -- `_find_path` inlines its own hot-loop copy for performance) but
are kept as the documented, unit-tested expression of the rules, and
`transition_cost` is wired to the shared `solver_costs` functions so the
reference cannot drift from the terms `_voice_melodic_cost` also calls.

`_vertical_dissonant`, `_dissonance_treated`, and `_pair_dissonance_cost` are
the oriented (lower->upper) dissonance helpers the joint pair / N-voice solves
use. All functions here are pure: no module-level mutable state, no argument
mutation.

This module is a facade: the implementations live in the `solver_constraints_*`
siblings and are re-imported here so the public path is unchanged.
"""
from __future__ import annotations

from episode.solver_constraints_dissonance import (
    _dissonance_treated,
    _pair_dissonance_cost,
    _vertical_dissonant,
)
from episode.solver_constraints_hard import (
    hard_constraint_cost,
)
from episode.solver_constraints_transition import (
    transition_cost,
)
