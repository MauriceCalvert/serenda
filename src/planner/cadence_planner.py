"""Cadence planner -- places cadences at key arrivals and selects each one
through the canonical cadence policy (finding #0071; cadence_policy.py).
Spec: docs/Tier4_Specs/cadence_planner.md.

The placement (which arrivals close, the budget, overlap) is unchanged.
What changed is the SELECTION: the type now follows the structural slot
(`assign_slot` by role/tension), not a raw-tension type table, so
non-imitative genres no longer collapse to all-PAC; a seeded variant
(A005: RNG in the planner) picks among the slot's permitted types and
among the realisation templates, so cadences vary across positions in one
piece and across seeds. All cadences, including the final PAC at
total_bars, run through `build_cadence_spec`.

This module is a FACADE: the octave-seating (`_octaves_for`) and the
placement helpers (`cadence_budget`, budget demotion, overlap resolution)
live in cadence_planner_octaves.py and cadence_planner_placement.py; they
are re-imported here so the public surface resolves unchanged.
"""

import logging
from pathlib import Path

from cadence.cadence_policy import (
    CadencePolicy,
    assign_slot,
    cadence_for_slot,
    cadence_tells,
    load_policy,
    realise,
)
from cadence.cadence_renderer import CadenceTemplate, load_cadence_template
from common.constants import CADENCE_POLICY_PATH, CADENCE_SLOT_FINAL
from common.constants_cadence import CADENCE_TYPES
from common.domain import CadenceSpec, DramaturgicArc, Scoring
from planner import arc_planner
from planner.cadence_planner_octaves import _octaves_for
from planner.cadence_planner_placement import (
    apply_budget_demotion,
    cadence_budget,
    resolve_overlaps,
)
from planner.key_planner import is_major, key_at_bar
from rng import RngSource
from tracer import NULL_TRACER, Tracer

_logger: logging.Logger = logging.getLogger(__name__)

# Types that resolve THROUGH a dominant to a goal chord, so a cadential
# suspension over that dominant is meaningful (PAC/IAC -> tonic, DC -> vi).
# HC / PHRYGIAN end on the dominant itself, so they carry no suspension.
_AUTHENTIC_RESOLVING: frozenset[str] = frozenset({"PAC", "IAC", "DC"})

# Templates rendered WITHOUT the added cadential suspension (P3): the grande's
# soprano sits degree-3 on the dominant, so a 4-3 suspension prep would re-attack
# a strong-beat 7th (the 727ea56 trap); its grand parallel-thirds descent carries
# its own momentum and needs no suspension. The suspension is a per-template trait,
# not a cadence-type one, so it lives here rather than in _AUTHENTIC_RESOLVING.
_NO_SUSPENSION_TEMPLATES: frozenset[str] = frozenset({"cadenza_grande"})

# Upper bound for the per-cadence variant draws (the value is only ever
# taken modulo a short option list, so any wide range will do).
_VARIANT_MAX: int = 1_000_000


def suspension_for(tension: float, inversion_interval: int) -> str | None:
    """Suspension table; PR-021: no 4-3 at Jv = -7."""
    if tension >= 0.7:
        return "7-6" if inversion_interval == 7 else "4-3"
    if tension >= 0.4:
        return "7-6"
    return None


def build_cadence_spec(
    *,
    bar: int,
    slot: str,
    local_key: str,
    tension: float,
    arc: DramaturgicArc,
    scoring: Scoring,
    total_bars: int,
    metre: tuple[int, int],
    templates_path: Path,
    policy: CadencePolicy,
    inversion_interval: int,
    cadence_rng: RngSource,
    force_template: str | None = None,
) -> CadenceSpec:
    """The canonical per-cadence pipeline shared by every composition_model:
    slot -> (strength, type) -> tells -> realisation template -> octaves.

    Two seeded draws (A005: RNG in the planner) decorrelate the type choice
    from the realisation choice, so two same-type cadences can still wear
    different gestures.

    `force_template` PINS the realisation (a model whose final gesture is fixed
    grammar, e.g. the ritornello's grand tutti close, finding #0148); it must be
    a legal candidate for this slot/type/metre/mode or `realise` asserts. The
    strength/type/tells and the template-driven span all still flow normally.
    """
    is_minor: bool = not is_major(key=local_key)
    is_triple: bool = metre[0] == 3
    is_final: bool = slot == CADENCE_SLOT_FINAL
    type_variant: int = cadence_rng.randint(0, _VARIANT_MAX)
    real_variant: int = cadence_rng.randint(0, _VARIANT_MAX)

    strength, cadence_type = cadence_for_slot(
        policy=policy, slot=slot, variant=type_variant, is_minor=is_minor,
    )
    tells: tuple[str, ...] = cadence_tells(
        policy=policy, ctype=cadence_type, strength=strength, is_triple=is_triple,
    )
    template_name: str = realise(
        policy=policy, ctype=cadence_type, strength=strength, tells=tells,
        metre=metre, variant=real_variant, templates_path=templates_path,
        is_final=is_final, is_minor=is_minor, force_template=force_template,
    )
    # Span follows the CHOSEN TEMPLATE (P3 template-driven span), so a 1-bar
    # light close, a 2-bar full cadence and the 3-bar grande all flow through one
    # path; the renderer asserts template.bars == spec.bars. (Replaces the old
    # type-keyed _bars_for_type, which hardcoded 2 bars for every full cadence.)
    template: CadenceTemplate = load_cadence_template(
        templates_path=templates_path, name=template_name, metre=metre,
    )
    bars: int = template.bars
    suspension: str | None = (
        suspension_for(tension=tension, inversion_interval=inversion_interval)
        if cadence_type in _AUTHENTIC_RESOLVING
        and template_name not in _NO_SUSPENSION_TEMPLATES else None
    )
    octaves: dict[int, list[int]] = _octaves_for(
        template_name=template_name,
        local_key=local_key,
        start_bar=bar - bars + 1,
        arc=arc,
        scoring=scoring,
        total_bars=total_bars,
        metre=metre,
        templates_path=templates_path,
        is_final=is_final,
    )
    return CadenceSpec(
        bar=bar,
        cadence_type=cadence_type,
        local_key=local_key,
        suspension=suspension,
        bars=bars,
        octaves=octaves,
        template=template_name,
        slot=slot,
        strength=strength,
        tells=tells,
    )


def plan_cadences(
    key_journey: list[tuple[int, str]],
    arc: DramaturgicArc,
    total_bars: int,
    metre: tuple[int, int],
    scoring: Scoring,
    templates_path: Path,
    inversion_interval: int,
    cadence_rng: RngSource,
    continuous: bool = False,
    policy_path: Path = CADENCE_POLICY_PATH,
    tracer: Tracer = NULL_TRACER,
) -> list[CadenceSpec]:
    """One cadence per key arrival WITHIN THE BUDGET plus the final
    PAC at total_bars. Arrivals beyond the budget become passing
    modulations (v1.3 item 2): the key changes inside the episode, no
    stamp, no entry after it -- lowest-tension arrivals demote first
    (Bach's inventions modulate more than they close).

    Each surviving arrival's structural role is mapped to a slot
    (`assign_slot`); the type, tells and realisation are then drawn
    through the canonical policy (`build_cadence_spec`). The final close
    is the FINAL slot (always PAC). Placement and demotion are unchanged."""
    assert len(key_journey) >= 1, "empty key journey"

    policy: CadencePolicy = load_policy(policy_path)
    home_key: str = key_journey[0][1]

    # (tension, resolution_bar, slot, local_key) -- slot from role, not type.
    # A CONTINUOUS genre (law D017) inserts no interior cadences at all: every
    # key arrival becomes a passing modulation and only the final PAC closes, so
    # the candidate list stays empty and the budget never runs.
    candidates: list[tuple[float, int, str, str]] = []
    if not continuous:
        for arrival_bar, arrival_key in key_journey[1:]:
            resolution: int = arrival_bar - 1
            if resolution >= total_bars - 1:
                continue  # merges into the final cadence
            tension: float = arc_planner.tension_at(arc=arc, bar=resolution)
            slot: str = assign_slot(is_final=False, is_medial=False, tension=tension)
            local_key: str = key_at_bar(key_journey=key_journey, bar=resolution)
            candidates.append((tension, resolution, slot, local_key))
        candidates = apply_budget_demotion(
            candidates=candidates, total_bars=total_bars, tracer=tracer,
        )

    # Build specs in bar order so the seeded draws are deterministic, then the
    # final close. Demoted candidates above never draw.
    specs: list[CadenceSpec] = []
    for tension, bar, slot, local_key in sorted(candidates, key=lambda c: c[1]):
        specs.append(build_cadence_spec(
            bar=bar, slot=slot, local_key=local_key, tension=tension,
            arc=arc, scoring=scoring, total_bars=total_bars, metre=metre,
            templates_path=templates_path, policy=policy,
            inversion_interval=inversion_interval, cadence_rng=cadence_rng,
        ))
    specs.append(build_cadence_spec(
        bar=total_bars, slot=CADENCE_SLOT_FINAL, local_key=home_key,
        tension=arc_planner.tension_at(arc=arc, bar=total_bars),
        arc=arc, scoring=scoring, total_bars=total_bars, metre=metre,
        templates_path=templates_path, policy=policy,
        inversion_interval=inversion_interval, cadence_rng=cadence_rng,
    ))

    specs = resolve_overlaps(specs=specs)
    for spec in specs:
        _logger.debug(
            "cadence: bar %d %s (%s) slot=%s str=%s tells=%s in %s",
            spec.bar, spec.cadence_type, spec.template, spec.slot,
            spec.strength, spec.tells, spec.local_key,
        )

    assert specs[-1].bar == total_bars and specs[-1].cadence_type in CADENCE_TYPES, (
        f"the last planned cadence must fall at the final bar {total_bars} and be a "
        f"genuine cadence type (operator ruling 2026-07-21: any distinctly audible "
        f"cadence may close a piece, not only a PAC); got {specs[-1].cadence_type!r} "
        f"at bar {specs[-1].bar}"
    )
    return specs
