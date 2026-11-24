"""Cadence planner -- places cadences at key arrivals and selects each one
through the cadence-redesign FAMILY grammar (docs/Tier3_Design/cadence_redesign.md).

The placement (which arrivals close, the budget, overlap) is unchanged. What the
redesign changes is the SELECTION: the final close is a FAMILY drawn over data
(cadence_select.draw_final) -- octave/tenth voicing, the soprano-clausula menu
(including the 1-7-1 neighbour and the imperfect/tenth close), and the minor Picardy
third -- or a retrieved Bach final for a running piece, and every interior joint draws a
LIGHT gesture (cadence_interior_draw.draw_interior), so the ceremonial two-bar close is
unreachable at any interior (D017). A seeded variant (A005: RNG in the planner) drives
each draw, replayed deterministically in the executor: the interiors share one stream in
bar order, and the FINAL draws off its own (planner.cadence_final_draw, #0346), so its
identity and span never depend on how many interiors came before it. All cadences run
through `build_cadence_spec`.

This module is a FACADE: the octave-seating (`_octaves_for`) and the placement
helpers (`cadence_budget`, budget demotion, overlap resolution) live in
cadence_planner_octaves.py and cadence_planner_placement.py; they are re-imported
here so the public surface resolves unchanged.
"""

import logging
from pathlib import Path

from cadence.cadence_grammar import (
    WeightModel,
    load_weight_model,
    templates_for_metre,
)
from cadence.cadence_policy import assign_slot
from cadence.cadence_renderer import CadenceTemplate, load_cadence_template
from cadence.cadence_interior_draw import draw_interior
from cadence.cadence_select import CadenceDraw
from close.close_append import append_final_cadence
from common.constants import (
    CADENCE_SLOT_FINAL,
    CADENCE_STRENGTH_MAX,
    CADENCE_TELL_HEMIOLA,
    CADENCE_TELL_SUSPENSION_4_3,
    CADENCE_TELL_TRILL,
    CADENCE_VARIANT_MAX,
    CADENCE_WEIGHT_PATH,
)
from common.constants_cadence import CADENCE_TYPES
from common.domain import CadenceSpec, DramaturgicArc, RetrievedFinal, Scoring
from planner import arc_planner
from planner.cadence_final_draw import FinalCadence, FinalCadenceRequest, draw_final_cadence
from planner.cadence_final_template_seat import seat_final_template
from planner.cadence_planner_octaves import _octaves_for
from planner.cadence_planner_placement import (
    apply_budget_demotion,
    cadence_budget,
    resolve_overlaps,
)
from planner.key_planner import key_at_bar
from rng import RngSource
from tracer import NULL_TRACER, Tracer

_logger: logging.Logger = logging.getLogger(__name__)

# Legacy strength scalar retained for the tracer/annotation surface only (the weight
# ordinal is now authoritative for the gesture): a final is the full stop, an
# interior is weakened.
_STRENGTH_FINAL: int = CADENCE_STRENGTH_MAX
_STRENGTH_INTERIOR: int = 3


def suspension_for(tension: float, inversion_interval: int) -> str | None:
    """Suspension table; PR-021: no 4-3 at Jv = -7.

    `inversion_interval` is the SUBJECT's inversion distance, handed down by
    `formal_planner.plan` as `brief.inversion_distances[0]` -- not by a
    `SubjectPair` (that spec sentence was stale, #0479).

    **The Jv = -7 branch is the only one any genre reaches today (#0479).** The
    four subject-less Forms (periodic, device_schedule, prelude_arch, solo_line)
    pass a literal 7 because they have no subject to invert, and every genre in
    `data/genres/` that DOES state the knob also opens it with 7 (invention,
    duetto and the canons `[7]`, sinfonia `[7, 7]`, the accompanied canons and
    the canon engine `[7, 9]`). So the `else "4-3"` arm is unreachable repo-wide
    and this table collapses to "7-6" above 0.4: the literal decides nothing a
    real subject knob would decide differently. Kept as written because a genre
    stating `[9]` or `[11]` re-opens the arm the moment one exists.

    This is a reachability fact about today's roster, NOT a licence to drop the
    parameter -- PR-021 is a real invertibility constraint (`pair_rules.md`).
    """
    if tension >= 0.7:
        return "7-6" if inversion_interval == 7 else "4-3"
    if tension >= 0.4:
        return "7-6"
    return None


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
    *, bar: int, slot: str, local_key: str, retrieved: RetrievedFinal,
) -> CadenceSpec:
    """The FINAL as a real Bach gesture drawn from the corpus vocabulary
    (operator ruling 2026-08-21; drawn by `cadence_final_draw.draw_final_cadence`): appropriate
    to the piece's mode/metre/motion and VOICE COUNT, seed-picked among the fit. No template,
    octaves or tells -- the gesture carries its own; the renderer takes the retrieved path. Its
    span sets the cadence's bar count (a two-bar window closes in two bars, occasionally three)."""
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
    final: FinalCadenceRequest | None = None,
    carried: bool = False,
    exclude: frozenset[str] = frozenset(),
    interior_type: str | None = None,
    recent: tuple[str, ...] = (),
) -> CadenceSpec:
    """The canonical per-cadence pipeline shared by every composition_model:
    slot -> draw -> (type, template, weight, voicing, third) -> tells -> span -> octaves.

    An INTERIOR slot draws a light gesture (`draw_interior`) with a variant off `cadence_rng`,
    the interiors' shared seeded stream (A005); *interior_type* is a close the planner names (an imperfect or a
    deceptive carried close, `cadence_interior_draw.draw_interior`'s *function*) and *recent* the piece's gestures so far,
    in order. The FINAL slot takes `final` -- the model's
    `final_cadence_request` -- and builds `cadence_final_draw.draw_final_cadence`'s draw: a
    retrieved Bach final for a running piece (operator ruling 2026-08-21), else the whole family
    (function, weight, octave/tenth voicing, soprano clausula, Picardy third) or a pinned template
    (#0148). That draw is off the final's OWN stream: it never touches `cadence_rng`, so it
    cannot depend on how many interiors came before it, and the length routes that read its span
    read the very same draw (#0346). The renderer is then a pure function of the returned spec
    (no render-time RNG).
    """
    is_triple: bool = metre[0] == 3
    is_final: bool = slot == CADENCE_SLOT_FINAL
    assert is_final == (final is not None), (
        f"a {slot!r} cadence was built {'without' if is_final else 'with'} a final-cadence "
        f"request: the FINAL is drawn from the model's request off its own stream, and an "
        f"interior off the shared cadence stream, never the other way round (#0346)")
    assert final is None or (final.local_key, final.metre, final.voice_count) == (
        local_key, metre, len(scoring.assignments)), (
        f"the final-cadence request names {final.local_key} {final.metre} with "
        f"{final.voice_count} voices, but the spine places the final in {local_key} {metre} with "
        f"{len(scoring.assignments)}: the request is the one statement of the final (#0346)")
    weight_model: WeightModel = load_weight_model(CADENCE_WEIGHT_PATH)
    chosen: FinalCadence | None = (
        draw_final_cadence(request=final, templates_path=templates_path)
        if final is not None else None)
    if chosen is not None and chosen.retrieved is not None:
        return _retrieved_final_spec(
            bar=bar, slot=slot, local_key=local_key, retrieved=chosen.retrieved)
    drawn: CadenceDraw | None = (
        chosen.draw if chosen is not None
        else draw_interior(weight_model=weight_model, slot=slot,
                           available=templates_for_metre(templates_path, metre),
                           variant=cadence_rng.randint(0, CADENCE_VARIANT_MAX),
                           carried=carried, exclude=exclude, function=interior_type, recent=recent)
    )
    assert drawn is not None, "a template final carries its draw (FinalCadence.__post_init__)"
    draw: CadenceDraw = drawn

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
    spec = CadenceSpec(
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
    return seat_final_template(spec=spec, metre=metre, templates_path=templates_path, scoring=scoring)


def plan_cadences(
    key_journey: list[tuple[int, str]],
    arc: DramaturgicArc,
    body_bars: int,
    metre: tuple[int, int],
    scoring: Scoring,
    templates_path: Path,
    inversion_interval: int,
    cadence_rng: RngSource,
    final: FinalCadenceRequest,
    continuous: bool = False,
    carried: bool = False,
    tracer: Tracer = NULL_TRACER,
) -> list[CadenceSpec]:
    """One cadence per key arrival WITHIN THE BUDGET (inside the body) plus the final close,
    APPENDED past the body by the close engine: planned at ``body_bars`` (the body's last bar) and
    re-placed to resolve at ``body_bars + its span`` (close_append, unified_close.md Stage 3).
    Arrivals beyond the budget become passing modulations (v1.3 item 2):
    the key changes inside the episode, no stamp -- lowest-tension arrivals demote
    first (Bach's inventions modulate more than they close).

    Each surviving arrival's structural role is mapped to a slot (`assign_slot`) and
    drawn as a LIGHT interior gesture off ``cadence_rng``; the final close is the FINAL slot,
    built from ``final`` -- the model's `final_cadence_request`: a retrieved Bach final for a
    running piece, else the genre's `final_family` (authentic by default, an attacca genre may
    draw half/Phrygian) -- off the final's OWN seeded stream, so it is the same final whatever
    the interiors and the body length (#0346). Placement and demotion are unchanged."""
    assert len(key_journey) >= 1, "empty key journey"
    home_key: str = key_journey[0][1]

    # (tension, resolution_bar, slot, local_key) -- slot from role, not type.
    # A CONTINUOUS genre (D017) inserts no interior cadences at all: every key
    # arrival becomes a passing modulation and only the final closes, so the
    # candidate list stays empty and the budget never runs. `carried` (#0490) is the
    # other answer for a running texture: it KEEPS the arrivals and draws each as the
    # running comma, which states the cadence in the bass and lets the soprano run into
    # it. The FINAL is never carried -- it is the one hard close (D017).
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
    # The gestures this piece has already sounded. Two interior arrivals stamped from the SAME
    # template are one event said twice (blind Bob, #0490), so a carried draw takes a member the
    # piece has not used while one is fresh -- the exhibition law, here over the cadence family.
    sounded: set[str] = set()
    for tension, bar, slot, local_key in sorted(candidates, key=lambda c: c[1]):
        specs.append(build_cadence_spec(
            bar=bar, slot=slot, local_key=local_key, tension=tension,
            arc=arc, scoring=scoring, total_bars=body_bars, metre=metre,
            templates_path=templates_path, inversion_interval=inversion_interval,
            cadence_rng=cadence_rng, carried=carried, exclude=frozenset(sounded),
        ))
        sounded.add(specs[-1].template)
    specs.append(build_cadence_spec(
        bar=body_bars, slot=CADENCE_SLOT_FINAL, local_key=home_key,
        tension=arc_planner.tension_at(arc=arc, bar=body_bars),
        arc=arc, scoring=scoring, total_bars=body_bars, metre=metre,
        templates_path=templates_path, inversion_interval=inversion_interval,
        cadence_rng=cadence_rng, final=final,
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
