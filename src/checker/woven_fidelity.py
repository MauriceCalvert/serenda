"""The plan-fidelity checks' facade (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S7): the CHECKER families' breaches of
one woven piece, in family order, over a chosen ``scope``.

The two families that must reuse the engine's own functions live in ``weave/`` (the spelling re-run, H2; the register
and veto, P1-P4) and the plan-time contract lives in ``planner/``; the checker may import neither (A009), so the
final-surface attestation (``driver_woven_attest``) runs them beside this facade.
"""
from collections.abc import Callable

from checker.cadence_spec_fidelity import cadence_spec_breaches
from checker.woven_cadence_fidelity import cadence_breaches
from checker.woven_device_fidelity import device_breaches
from checker.woven_entry_fidelity import entry_breaches
from checker.woven_fidelity_types import FidelityBreach, FidelityInput
from checker.woven_harmony_fidelity import harmony_breaches
from checker.woven_line_fidelity import line_breaches
from checker.woven_rest_fidelity import rest_breaches
from checker.woven_stage_fidelity import stage_breaches

Family = Callable[[FidelityInput], list[FidelityBreach]]
FAMILIES: dict[str, Family] = {
    "entries": entry_breaches,
    "lines": line_breaches,
    "devices": device_breaches,
    "stamps": cadence_breaches,
    "cadence_spec": lambda inp: cadence_spec_breaches(inp, home_key=inp.pair.home_key),
    "rests": rest_breaches,
    "stages": stage_breaches,
    "harmony": harmony_breaches,
}
ALL: frozenset[str] = frozenset(FAMILIES)


def woven_breaches(inp: FidelityInput, *, scope: frozenset[str] = ALL) -> list[FidelityBreach]:
    """Every breach the families in *scope* find in *inp*, family by family."""
    unknown: frozenset[str] = scope - ALL
    assert not unknown, f"no fidelity family is named {sorted(unknown)}; the families are {sorted(ALL)}"
    return [b for name, family in FAMILIES.items() if name in scope for b in family(inp)]
