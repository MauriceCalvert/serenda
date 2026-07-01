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
"""

import logging
from fractions import Fraction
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
from common.constants import (
    CADENCE_BUDGET_BARS_PER,
    CADENCE_POLICY_PATH,
    CADENCE_SLOT_FINAL,
    PIECE_MAX_SPACING_SEMITONES,
)
from common.domain import CadenceSpec, DramaturgicArc, Scoring
from planner import arc_planner, entry_planner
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

# Final templates whose soprano is a LONG stepwise descent to the tonic (P3): they
# must seat the whole line in one register and land on a low-mid tonic, NOT fold
# the tail up an octave when the arc's narrow raised final register cuts off the
# bottom of the descent (a folded 6-5-4 | 3-2-1 breaks the grand descent's whole
# identity). _octaves_for floors their soprano register at the instrument bottom
# and anchors the top note at the band apex so every step has its lower octave.
# cadenza_piana (a shorter 4-3-2-1) is intentionally NOT here: its seating is
# operator-approved (P2) and lands the tonic in the upper register by design.
_DESCENT_FINAL_TEMPLATES: frozenset[str] = frozenset({"cadenza_grande"})

# Upper bound for the per-cadence variant draws (the value is only ever
# taken modulo a short option list, so any wide range will do).
_VARIANT_MAX: int = 1_000_000

# How far below the soprano's closing register the FINAL cadence grounds its
# bass root (P1.3): two octaves, vs the interior tenth+ (16). The final thus
# resolves on a low, resonant root, clearly outweighing every interior joint --
# without dropping to the very bottom of the compass (which can read hollow in a
# two-voice texture). Clamped to the instrument floor.
_FINAL_BASS_DROP: int = 24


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
) -> CadenceSpec:
    """The canonical per-cadence pipeline shared by every composition_model:
    slot -> (strength, type) -> tells -> realisation template -> octaves.

    Two seeded draws (A005: RNG in the planner) decorrelate the type choice
    from the realisation choice, so two same-type cadences can still wear
    different gestures.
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
        is_final=is_final, is_minor=is_minor,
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


def _octaves_for(
    template_name: str,
    local_key: str,
    start_bar: int,
    arc: DramaturgicArc,
    scoring: Scoring,
    total_bars: int,
    metre: tuple[int, int],
    templates_path: Path,
    is_final: bool,
) -> dict[int, list[int]]:
    """Explicit per-note octaves for both template voices (L025).

    The FINAL close grounds its bass on a low root (cadence_notes.md P1.3):
    instead of the #0038 upward coupling, the bass register is widened down to
    the instrument floor and the first bass note aimed there, so the sustained
    final tonic resolves low rather than in the arc's raised final-bar register.
    The no-crossing cap (below the soprano's lowest note, L004) still holds; the
    spacing ceiling is a warning, and a low root under a resolving soprano is
    idiomatic. Deterministic (A005)."""
    template: CadenceTemplate = load_cadence_template(
        templates_path=templates_path,
        name=template_name,
        metre=metre,
    )
    voices: list[int] = sorted(scoring.assignments)
    soprano_voice: int = voices[0]
    bass_voice: int = voices[-1]
    octaves: dict[int, list[int]] = {}

    # #0038: bound the RUNNING soprano-bass span across the close, not
    # only the first note. The pre-#0038 coupling pinned the soprano a
    # tenth above the bass's FIRST pitch, but the cadential soprano
    # climbs to its apex while the bass descends onto a low dominant
    # pedal, so the gap breached PIECE_MAX_SPACING_SEMITONES mid-cadence.
    # Assign the soprano first (the arc-driven outlier that must be free
    # to climb), then floor the bass so it stays within the spacing
    # ceiling of the soprano's APEX -- lifting the dominant pedal an
    # octave when it would otherwise breach -- and keep it below the
    # soprano's lowest note (no crossing, L004). Register is a soft hint
    # (L003); the octaves stay explicit and deterministic (L025).
    sop_inst = scoring.assignments[soprano_voice]
    sop_register: tuple[int, int] = entry_planner.fit_register(
        degrees=list(template.soprano.degrees),
        key=local_key,
        register=arc_planner.register_target(
            arc=arc, voice=soprano_voice, bar=start_bar, scoring=scoring,
            total_bars=total_bars,
        ),
        instrument_range=(sop_inst.sounding_low, sop_inst.sounding_high),
        voice=soprano_voice,
        bar=start_bar,
    )
    if is_final and template_name in _DESCENT_FINAL_TEMPLATES:
        # Floor the register at the instrument bottom and anchor the top note at
        # the fitted band's apex, so the long descent flows unbroken to a low-mid
        # tonic instead of folding up an octave (the apex cut-off, P3). Every
        # descending step then has its lower octave available.
        sop_register = (sop_inst.sounding_low, sop_register[1])
        octaves[soprano_voice] = entry_planner.assign_octaves(
            degrees=list(template.soprano.degrees), key=local_key,
            register=sop_register, first_target=sop_register[1],
        )
    else:
        octaves[soprano_voice] = entry_planner.assign_octaves(
            degrees=list(template.soprano.degrees), key=local_key,
            register=sop_register,
        )
    sop_pitches: list[int] = [
        entry_planner._degree_octave_midi(degree=d, octave=o, key=local_key)
        for d, o in zip(template.soprano.degrees, octaves[soprano_voice])
    ]
    sop_min: int = min(sop_pitches)
    sop_max: int = max(sop_pitches)

    bass_inst = scoring.assignments[bass_voice]
    bass_register: tuple[int, int] = entry_planner.fit_register(
        degrees=list(template.bass.degrees),
        key=local_key,
        register=arc_planner.register_target(
            arc=arc, voice=bass_voice, bar=start_bar, scoring=scoring,
            total_bars=total_bars,
        ),
        instrument_range=(bass_inst.sounding_low, bass_inst.sounding_high),
        voice=bass_voice,
        bar=start_bar,
    )
    # Couple the bass UP only when the arc register would let it descend
    # more than the spacing ceiling below the soprano apex (the #0038
    # breach). Then re-seat it in a window floored at that ceiling and
    # capped below the soprano's lowest note (no crossing, L004) -- a
    # window wide enough for the line, not the narrow intersection of the
    # low arc register. When the instrument range genuinely cannot close
    # the gap (the lifted window will not hold the line), keep the arc
    # register (best effort) and let the checker report the residue
    # rather than crossing voices or asserting. Register is a soft hint
    # (L003); octaves stay explicit and deterministic (L025).
    bass_target: int | None
    if is_final:
        # Ground the close on a low root (P1.3): widen the bass register down to
        # the instrument floor and aim the first bass note there, so the
        # sustained final tonic resolves low. No #0038 up-coupling here -- a
        # grounded final under a resolving soprano is the goal, and the spacing
        # ceiling is only a warning. Keep the no-crossing cap (below the
        # soprano's lowest note). Best effort: if the low window cannot hold the
        # line, fall back to the arc register floored at its own bottom.
        grounded_lo: int = bass_inst.sounding_low
        grounded_hi: int = min(bass_inst.sounding_high, sop_min - 1)
        if grounded_lo < grounded_hi and entry_planner.register_fits(
            degrees=list(template.bass.degrees), key=local_key,
            register=(grounded_lo, grounded_hi),
        ):
            bass_register = (grounded_lo, grounded_hi)
        # Aim two octaves below the soprano's close (not the bare compass
        # floor), clamped into the grounded register.
        bass_target = max(sop_min - _FINAL_BASS_DROP, bass_register[0])
    else:
        # Couple the bass UP only when the arc register would let it descend
        # more than the spacing ceiling below the soprano apex (the #0038
        # breach), then re-seat it floored at that ceiling and capped below the
        # soprano's lowest note (no crossing, L004).
        needed_floor: int = sop_max - PIECE_MAX_SPACING_SEMITONES
        if bass_register[0] < needed_floor:
            lifted_lo: int = max(bass_inst.sounding_low, needed_floor)
            lifted_hi: int = min(bass_inst.sounding_high, sop_min - 1)
            if lifted_lo < lifted_hi and entry_planner.register_fits(
                degrees=list(template.bass.degrees), key=local_key,
                register=(lifted_lo, lifted_hi),
            ):
                bass_register = (lifted_lo, lifted_hi)
        bass_target = sop_min - 16  # a tenth+ below the soprano floor
        if bass_target < bass_register[0]:
            bass_target = None
    octaves[bass_voice] = entry_planner.assign_octaves(
        degrees=list(template.bass.degrees), key=local_key,
        register=bass_register, first_target=bass_target,
    )
    return octaves


def cadence_budget(total_bars: int) -> int:
    """Interior cadence budget (v1.3 item 2, OD-2 ruling):
    max(1, total_bars // CADENCE_BUDGET_BARS_PER), divisor 14:
    e.g. 2 for a 30-bar piece, 3 for a 42-bar."""
    return max(1, total_bars // CADENCE_BUDGET_BARS_PER)


def plan_cadences(
    key_journey: list[tuple[int, str]],
    arc: DramaturgicArc,
    total_bars: int,
    metre: tuple[int, int],
    scoring: Scoring,
    templates_path: Path,
    inversion_interval: int,
    cadence_rng: RngSource,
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
    candidates: list[tuple[float, int, str, str]] = []
    for arrival_bar, arrival_key in key_journey[1:]:
        resolution: int = arrival_bar - 1
        if resolution >= total_bars - 1:
            continue  # merges into the final cadence
        tension: float = arc_planner.tension_at(arc=arc, bar=resolution)
        slot: str = assign_slot(is_final=False, is_medial=False, tension=tension)
        local_key: str = key_at_bar(key_journey=key_journey, bar=resolution)
        candidates.append((tension, resolution, slot, local_key))

    budget: int = cadence_budget(total_bars=total_bars)
    if len(candidates) > budget:
        by_tension: list[tuple[float, int, str, str]] = sorted(
            candidates, key=lambda c: (c[0], c[1]),
        )
        demoted: list[tuple[float, int, str, str]] = by_tension[
            : len(candidates) - budget
        ]
        for tension, bar, slot, local_key in demoted:
            tracer.trace_decision(
                f"L2 Cadence bar {bar} {local_key} {slot} demoted: "
                f"passing modulation (budget {budget}, tension "
                f"{tension:.2f})"
            )
            _logger.info(
                "cadence at bar %d demoted to passing modulation "
                "(budget %d, tension %.2f)", bar, budget, tension,
            )
        kept: set[int] = {c[1] for c in by_tension[len(candidates) - budget:]}
        candidates = [c for c in candidates if c[1] in kept]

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

    # Overlap demotion: earlier cadence drops when bar ranges collide.
    accepted: list[CadenceSpec] = []
    for spec in sorted(specs, key=lambda s: s.bar):
        rng: set[int] = set(range(spec.bar - spec.bars + 1, spec.bar + 1))
        collision: CadenceSpec | None = None
        for prev in accepted:
            if rng & set(range(prev.bar - prev.bars + 1, prev.bar + 1)):
                collision = prev
                break
        if collision is not None:
            _logger.warning(
                "cadence at bar %d (%s) demoted: overlaps cadence at bar %d; "
                "key arrival treated as passing modulation",
                collision.bar, collision.cadence_type, spec.bar,
            )
            accepted.remove(collision)
        accepted.append(spec)

    specs = sorted(accepted, key=lambda s: s.bar)
    for spec in specs:
        _logger.debug(
            "cadence: bar %d %s (%s) slot=%s str=%s tells=%s in %s",
            spec.bar, spec.cadence_type, spec.template, spec.slot,
            spec.strength, spec.tells, spec.local_key,
        )

    assert specs[-1].cadence_type == "PAC" and specs[-1].bar == total_bars, (
        "the last cadence must be the final PAC"
    )
    return specs
