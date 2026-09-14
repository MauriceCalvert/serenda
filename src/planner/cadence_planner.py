"""Cadence planner -- places cadences at key arrivals and selects each one
through the cadence-redesign FAMILY grammar (docs/Tier3_Design/cadence_redesign.md).

The placement (which arrivals close, the budget, overlap) is unchanged. What the
redesign changes is the SELECTION: the final close is a FAMILY drawn over data
(cadence_select.draw_final) -- octave/tenth voicing, the soprano-clausula menu
(including the 1-7-1 neighbour and the imperfect/tenth close), and the minor Picardy
third -- and every interior joint draws a LIGHT gesture (cadence_select.draw_interior),
so the ceremonial two-bar close is unreachable at any interior (D017). A seeded
variant (A005: RNG in the planner) drives the draw, replayed deterministically in the
executor. All cadences run through `build_cadence_spec`.

This module is a FACADE: the octave-seating (`_octaves_for`) and the placement
helpers (`cadence_budget`, budget demotion, overlap resolution) live in
cadence_planner_octaves.py and cadence_planner_placement.py; they are re-imported
here so the public surface resolves unchanged.
"""

import logging
from fractions import Fraction
from pathlib import Path

from cadence.cadence_grammar import (
    WeightModel,
    load_final_family,
    load_weight_model,
    templates_for_metre,
)
from cadence.cadence_policy import assign_slot
from cadence.cadence_renderer import CadenceTemplate, load_cadence_template
from cadence.cadence_retrieval import draw_retrieved_final
from cadence.cadence_select import CadenceDraw, draw_final, draw_interior
from close.close_append import append_final_cadence
from common.constants import (
    CADENCE_FINAL_FAMILY_PATH,
    CADENCE_SLOT_FINAL,
    CADENCE_STRENGTH_MAX,
    CADENCE_TELL_HEMIOLA,
    CADENCE_TELL_SUSPENSION_4_3,
    CADENCE_TELL_TRILL,
    CADENCE_WEIGHT_GRAND,
    CADENCE_WEIGHT_PATH,
)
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

# The default genre final-family profile: an authentic close (the corpus majority,
# sec 4.2). A genre widens it (attacca half/phrygian) or narrows it (plain/grand) via
# its own `final_family:` knob; absent, every genre gets this safe default unchanged.
DEFAULT_FINAL_FAMILY: str = "authentic"

# Templates rendered WITHOUT the added cadential suspension: the grande's soprano
# sits degree-3 on the dominant, so a 4-3 prep would re-attack a strong-beat 7th
# (the 727ea56 trap). The family closes carry a `suspension_ok` flag; this frozenset
# covers the force_template (pinned) path (#0148).
_NO_SUSPENSION_TEMPLATES: frozenset[str] = frozenset({"cadenza_grande"})

# Upper bound for the per-cadence variant draw (taken modulo short option lists).
_VARIANT_MAX: int = 1_000_000

# Legacy strength scalar retained for the tracer/annotation surface only (the weight
# ordinal is now authoritative for the gesture): a final is the full stop, an
# interior is weakened.
_STRENGTH_FINAL: int = CADENCE_STRENGTH_MAX
_STRENGTH_INTERIOR: int = 3


def suspension_for(tension: float, inversion_interval: int) -> str | None:
    """Suspension table; PR-021: no 4-3 at Jv = -7."""
    if tension >= 0.7:
        return "7-6" if inversion_interval == 7 else "4-3"
    if tension >= 0.4:
        return "7-6"
    return None


def _forced_draw(force_template: str, templates_path: Path, metre: tuple[int, int]) -> CadenceDraw:
    """The pinned-final draw (a model whose final gesture is a fixed template rather than
    a seed-varied draw, #0148). Authentic; the weight follows the pinned template's own
    span; the suspension is allowed unless the template forbids it."""
    template: CadenceTemplate = load_cadence_template(
        templates_path=templates_path, name=force_template, metre=metre,
    )
    weight: str = CADENCE_WEIGHT_GRAND if template.bars == 3 else "full"
    return CadenceDraw(
        cadence_type="PAC", template=force_template, weight=weight,
        soprano_close="pinned", voicing="octave", third_quality=None,
        suspension_ok=force_template not in _NO_SUSPENSION_TEMPLATES,
    )


def _tells_for(*, draw: CadenceDraw, weight_model: WeightModel, is_triple: bool,
               suspension: str | None) -> tuple[str, ...]:
    """The period ornaments a cadence carries, from its WEIGHT gesture: the gentle
    suspension attaches wherever one was drawn; the cadential trill is a PERFECT-close
    ornament only (an imperfect/tenth close stays plain, sec 6.2); the hemiola is a
    triple-metre authentic tell. Interior comma/light gestures carry none (their
    gesture rows set trill/hemiola false), so the decoration tapers with weight."""
    gesture = weight_model.gesture[draw.weight]
    tells: list[str] = []
    if suspension is not None:
        tells.append(CADENCE_TELL_SUSPENSION_4_3)
    if gesture.trill and draw.cadence_type == "PAC":
        tells.append(CADENCE_TELL_TRILL)
    if gesture.hemiola and is_triple and draw.cadence_type in ("PAC", "IAC"):
        tells.append(CADENCE_TELL_HEMIOLA)
    return tuple(tells)


def _retrieved_final_spec(
    *, bar: int, slot: str, local_key: str, metre: tuple[int, int],
    running_subdivision: Fraction, variant: int, voice_count: int,
) -> CadenceSpec:
    """The FINAL as a real Bach gesture drawn from the corpus vocabulary
    (operator ruling 2026-08-21): appropriate to the piece's mode/metre/motion and
    VOICE COUNT, seed-picked among the fit. No template, octaves or tells -- the
    gesture carries its own; the renderer takes the retrieved path. Its span sets the
    cadence's bar count (a two-bar window closes in two bars, occasionally three)."""
    mode: str = "minor" if not is_major(key=local_key) else "major"
    retrieved = draw_retrieved_final(
        mode=mode, metre=metre, subdivision=running_subdivision, variant=variant,
        voice_count=voice_count)
    assert retrieved.bars in (2, 3), f"retrieved final spans {retrieved.bars} bars"
    return CadenceSpec(
        bar=bar, cadence_type="PAC", local_key=local_key, suspension=None,
        bars=retrieved.bars, octaves={}, template=None, slot=slot,
        strength=_STRENGTH_FINAL, tells=(), weight=None,
        soprano_close=None, voicing="octave", third_quality=None,
        retrieved=retrieved,
    )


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
    inversion_interval: int,
    cadence_rng: RngSource,
    final_family: str = DEFAULT_FINAL_FAMILY,
    force_template: str | None = None,
    running_subdivision: Fraction | None = None,
) -> CadenceSpec:
    """The canonical per-cadence pipeline shared by every composition_model:
    slot -> family draw -> (type, template, weight, voicing, third) -> tells ->
    span -> octaves.

    The FINAL slot draws the whole family (`draw_final`: function, weight,
    octave/tenth voicing, soprano clausula, Picardy third), an interior slot draws a
    light gesture (`draw_interior`). The seeded `variant` (A005) is drawn once here;
    the renderer is then a pure function of the returned spec (no render-time RNG).

    `force_template` PINS the realisation (a model whose final gesture is a fixed
    template rather than a seed-varied draw, #0148); the type/weight/tells
    and the template-driven span still flow normally.
    """
    is_minor: bool = not is_major(key=local_key)
    mode: str = "minor" if is_minor else "major"
    is_triple: bool = metre[0] == 3
    is_final: bool = slot == CADENCE_SLOT_FINAL
    family = load_final_family(CADENCE_FINAL_FAMILY_PATH)
    weight_model: WeightModel = load_weight_model(CADENCE_WEIGHT_PATH)
    available: frozenset[str] = templates_for_metre(templates_path, metre)
    variant: int = cadence_rng.randint(0, _VARIANT_MAX)

    # A running FINAL draws a real Bach gesture instead of a stamped clausula
    # (operator ruling 2026-08-21): the retrieval is appropriate to the piece and
    # seed-picked among the fit, so the close matches the running texture. A
    # forced template (a pinned model final, #0148) still wins.
    if is_final and running_subdivision is not None and force_template is None:
        return _retrieved_final_spec(
            bar=bar, slot=slot, local_key=local_key, metre=metre,
            running_subdivision=running_subdivision, variant=variant,
            voice_count=len(scoring.assignments))

    draw: CadenceDraw = (
        _forced_draw(force_template=force_template, templates_path=templates_path, metre=metre)
        if force_template is not None
        else draw_final(family=family, weight_model=weight_model,
                        profile_name=final_family, mode=mode, available=available, variant=variant)
        if is_final
        else draw_interior(weight_model=weight_model, slot=slot, available=available, variant=variant)
    )

    # Span follows the CHOSEN TEMPLATE (template-driven span); the renderer asserts
    # template.bars == spec.bars. A comma interior is 1 bar, a full close 2, the grand 3.
    template: CadenceTemplate = load_cadence_template(
        templates_path=templates_path, name=draw.template, metre=metre,
    )
    bars: int = template.bars
    gesture = weight_model.gesture[draw.weight]
    # The figure a clausula DECLARES wins over the tension table. The sounded interval
    # is fixed by the template's soprano-degree-over-dominant (a degree-5 soprano over
    # the dominant is a ninth, a degree-3 a sixth, a degree-7 a third), so a clausula
    # written FOR a figure knows its own; `suspension_for` only ever guessed from
    # tension and could never name the ninth. Legacy closes declare nothing and keep
    # the guess, so their specs are byte-identical.
    suspension: str | None = None
    if draw.suspension_ok and gesture.suspension:
        suspension = (
            draw.suspension_figure if draw.suspension_figure is not None
            else suspension_for(tension=tension, inversion_interval=inversion_interval)
        )
    tells: tuple[str, ...] = _tells_for(
        draw=draw, weight_model=weight_model, is_triple=is_triple, suspension=suspension,
    )
    octaves: dict[int, list[int]] = _octaves_for(
        template_name=draw.template,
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
        cadence_type=draw.cadence_type,
        local_key=local_key,
        suspension=suspension,
        bars=bars,
        octaves=octaves,
        template=draw.template,
        slot=slot,
        strength=_STRENGTH_FINAL if is_final else _STRENGTH_INTERIOR,
        tells=tells,
        weight=draw.weight,
        soprano_close=draw.soprano_close,
        voicing=draw.voicing,
        third_quality=draw.third_quality,
    )


def plan_cadences(
    key_journey: list[tuple[int, str]],
    arc: DramaturgicArc,
    body_bars: int,
    metre: tuple[int, int],
    scoring: Scoring,
    templates_path: Path,
    inversion_interval: int,
    cadence_rng: RngSource,
    continuous: bool = False,
    final_family: str = DEFAULT_FINAL_FAMILY,
    running_subdivision: Fraction | None = None,
    tracer: Tracer = NULL_TRACER,
) -> list[CadenceSpec]:
    """One cadence per key arrival WITHIN THE BUDGET (inside the body) plus the final close,
    APPENDED past the body by the close engine: planned at ``body_bars`` (the body's last bar) and
    re-placed to resolve at ``body_bars + its span`` (close_append, unified_close.md Stage 3).
    Arrivals beyond the budget become passing modulations (v1.3 item 2):
    the key changes inside the episode, no stamp -- lowest-tension arrivals demote
    first (Bach's inventions modulate more than they close).

    Each surviving arrival's structural role is mapped to a slot (`assign_slot`) and
    drawn as a LIGHT interior gesture; the final close is the FINAL slot, drawn as the
    genre's `final_family` (authentic by default, an attacca genre may draw half/
    Phrygian). Placement and demotion are unchanged."""
    assert len(key_journey) >= 1, "empty key journey"
    home_key: str = key_journey[0][1]

    # (tension, resolution_bar, slot, local_key) -- slot from role, not type.
    # A CONTINUOUS genre (D017) inserts no interior cadences at all: every key
    # arrival becomes a passing modulation and only the final closes, so the
    # candidate list stays empty and the budget never runs.
    candidates: list[tuple[float, int, str, str]] = []
    if not continuous:
        for arrival_bar, arrival_key in key_journey[1:]:
            resolution: int = arrival_bar - 1
            if resolution >= body_bars - 1:
                continue  # merges into the final cadence
            tension: float = arc_planner.tension_at(arc=arc, bar=resolution)
            slot: str = assign_slot(is_final=False, is_medial=False, tension=tension)
            local_key: str = key_at_bar(key_journey=key_journey, bar=resolution)
            candidates.append((tension, resolution, slot, local_key))
        candidates = apply_budget_demotion(
            candidates=candidates, total_bars=body_bars, tracer=tracer,
        )

    # Build specs in bar order so the seeded draws are deterministic, then the final -- planned
    # AT the body's last bar (its tension and register seat read the body arc's end) and then
    # APPENDED past it by the close engine, so it resolves at body_bars + its own span.
    specs: list[CadenceSpec] = []
    for tension, bar, slot, local_key in sorted(candidates, key=lambda c: c[1]):
        specs.append(build_cadence_spec(
            bar=bar, slot=slot, local_key=local_key, tension=tension,
            arc=arc, scoring=scoring, total_bars=body_bars, metre=metre,
            templates_path=templates_path, inversion_interval=inversion_interval,
            cadence_rng=cadence_rng, final_family=final_family,
        ))
    specs.append(build_cadence_spec(
        bar=body_bars, slot=CADENCE_SLOT_FINAL, local_key=home_key,
        tension=arc_planner.tension_at(arc=arc, bar=body_bars),
        arc=arc, scoring=scoring, total_bars=body_bars, metre=metre,
        templates_path=templates_path, inversion_interval=inversion_interval,
        cadence_rng=cadence_rng, final_family=final_family,
        running_subdivision=running_subdivision,
    ))

    specs = append_final_cadence(cadences=resolve_overlaps(specs=specs), body_bars=body_bars)
    for spec in specs:
        _logger.debug(
            "cadence: bar %d %s (%s) slot=%s weight=%s voicing=%s third=%s tells=%s in %s",
            spec.bar, spec.cadence_type, spec.template, spec.slot,
            spec.weight, spec.voicing, spec.third_quality, spec.tells, spec.local_key,
        )

    assert specs[-1].bar == body_bars + specs[-1].bars and specs[-1].cadence_type in CADENCE_TYPES, (
        f"the last planned cadence must be the APPENDED final, resolving {specs[-1].bars} bars past "
        f"the body's last bar {body_bars}, and a genuine cadence type (operator ruling 2026-07-21: "
        f"any distinctly audible cadence may close a piece); got {specs[-1].cadence_type!r} at bar "
        f"{specs[-1].bar}"
    )
    return specs
