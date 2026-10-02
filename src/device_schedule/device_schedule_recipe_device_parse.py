"""Parse + validate one device recipe (split from grammar_recipes for M008).

Defensive: base_recipes.yaml is external data, assumed faulty until proven otherwise -- every
field is type/range/vocabulary checked with a message that names the fix (S9/S12 must-reject
fixtures: unknown policy, unknown harmony op, bad develop mode, unknown figure in expands).
"""
from __future__ import annotations

from common.constants_figuration import SPIN_DEVICE_FAMILIES
from device_schedule.device_schedule_device_isa import DEVELOP_MODES, HARMONY_OP_PEDAL, HARMONY_OPS, POLICIES
from device_schedule.device_schedule_recipe_types import DeviceRecipe, HarmonyOp

# The spin textures a device may name (data-authored textural contrast): the second-voice families
# render_spun_span supports -- free counterpoint, parallel 6ths, melody+accompaniment. Kept here (not
# common.constants) so the parser rejects a non-spun family (chordal/arpeggio) that the spin policy
# cannot route, or the co-run, which the texture plan alone stamps (planner.texture_corun).
_SPIN_TEXTURES: frozenset[str] = SPIN_DEVICE_FAMILIES


def parse_device(
    name: str, raw: object, *, known_figures: frozenset[str], source: str,
) -> DeviceRecipe:
    """One ``devices:`` entry -> a validated DeviceRecipe."""
    assert isinstance(raw, dict), f"{source}: device {name!r} must be a map, got {type(raw).__name__}"
    policy: object = raw.get("policy")
    assert policy in POLICIES, (
        f"{source}: device {name!r} policy {policy!r} is unknown; known: {sorted(POLICIES)}")
    span: object = raw.get("span_bars")
    assert isinstance(span, int) and span > 0, (
        f"{source}: device {name!r} span_bars must be a positive int, got {span!r}")
    develop: object = raw.get("develop", "state")
    assert develop in DEVELOP_MODES, (
        f"{source}: device {name!r} develop {develop!r} is unknown; known: {sorted(DEVELOP_MODES)}")
    swap: object = raw.get("swap_period_bars")
    assert swap is None or (isinstance(swap, int) and swap > 0), (
        f"{source}: device {name!r} swap_period_bars must be a positive int or absent, got {swap!r}")
    halves: object = raw.get("swap_halves_at")
    assert halves is None or (isinstance(halves, float) and 0.0 < halves < 1.0), (
        f"{source}: device {name!r} swap_halves_at must be a fraction of the piece strictly inside "
        f"(0, 1) or absent, got {halves!r}")
    assert halves is None or swap is not None, (
        f"{source}: device {name!r} sets swap_halves_at {halves!r} but no swap_period_bars, so "
        f"there is no period for it to halve. Give it a swap period, or drop the escalation.")
    bass: object = raw.get("bass_figure")
    assert bass is None or bass in known_figures, (
        f"{source}: device {name!r} bass_figure {bass!r} is not a known figure; known: {sorted(known_figures)}")
    family: object = raw.get("figure_family")
    assert family is None or family in _SPIN_TEXTURES, (
        f"{source}: device {name!r} figure_family {family!r} is not a spin texture; "
        f"known: {sorted(_SPIN_TEXTURES)} (or omit for the default). A spin device's texture must be "
        f"a spun_* family render_spun_span supports.")
    return DeviceRecipe(
        name=name, policy=str(policy), harmony=_harmony(name, raw.get("harmony"), source=source),
        span_bars=int(span), develop=str(develop),
        expands=_expands(name, raw.get("expands", {}), known_figures=known_figures, source=source),
        swap_period_bars=swap, swap_halves_at=halves,
        bass_figure=None if bass is None else str(bass),
        figure_family=None if family is None else str(family))


def _harmony(name: str, raw: object, *, source: str) -> HarmonyOp:
    assert isinstance(raw, dict) and "op" in raw, (
        f"{source}: device {name!r} needs a harmony map carrying an 'op'")
    op: object = raw["op"]
    assert op in HARMONY_OPS, (
        f"{source}: device {name!r} harmony op {op!r} is unknown; known: {sorted(HARMONY_OPS)}")
    assert op != HARMONY_OP_PEDAL or (isinstance(raw.get("degree"), int) and not isinstance(raw.get("degree"), bool)), (
        f"{source}: device {name!r} is a pedal, which holds one scale degree: give its harmony an integer `degree`")
    return HarmonyOp(op=str(op), dir=raw.get("dir"), step=raw.get("step"),
                     degree=raw.get("degree"), strength=raw.get("strength"), locus=raw.get("locus"))


def _expands(
    name: str, raw: object, *, known_figures: frozenset[str], source: str,
) -> tuple[tuple[str, int], ...]:
    assert isinstance(raw, dict) and raw, (
        f"{source}: device {name!r} expands must be a non-empty map of figure->weight")
    for figure, weight in raw.items():
        assert figure in known_figures, (
            f"{source}: device {name!r} expands names unknown figure {figure!r}; known: {sorted(known_figures)}")
        assert isinstance(weight, int) and weight > 0, (
            f"{source}: device {name!r} expands[{figure!r}] must be a positive int weight, got {weight!r}")
    return tuple(sorted((str(v), int(w)) for v, w in raw.items()))
