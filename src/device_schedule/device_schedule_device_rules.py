"""Rule ISA -- scoped constraints, declared and surfaced (S5).

A rule binds a checker to a scope. The executor does NOT reimplement the checkers (A007): the
GLOBAL rules (metric consonance, parallels, role braid) are enforced by ``piece_checker`` post-
realisation (D010/D012), and the realisation LEVERS (role-braid hold cap, picardy) are wired
where they bite. This module's job is the DECLARE side: pick the rules in scope for a body
device / the close phase so the plan tree can surface them with their scope. ``CHECKERS`` is the
closed set the recipe loader validates ``enforce:`` against.
"""
from __future__ import annotations

from device_schedule.device_schedule_recipe_types import Recipes, RuleRecipe

# The closed set of rule checkers (the recipe loader rejects any other ``enforce:``).
CHECKERS: frozenset[str] = frozenset({
    "metric_consonance", "role_braid", "no_parallels", "raise_final_third",
})


def global_rules(recipes: Recipes) -> list[RuleRecipe]:
    """The global-scope rules (in scope for every body device), in declared order."""
    return [r for r in recipes.rules.values() if r.scope.kind == "global"]


def phase_rules(recipes: Recipes, *, phase: str) -> list[RuleRecipe]:
    """The rules scoped to *phase* (e.g. the close), in declared order."""
    return [r for r in recipes.rules.values()
            if r.scope.kind == "phase" and r.scope.at == phase]


def picardy_active(*, is_minor: bool) -> bool:
    """R.picardy (raise the final third) fires only in a MINOR close; in a major piece the
    scope predicate is false and the trace shows it inactive (S5/S10: the trace never claims a
    rule fired that did not)."""
    return is_minor
