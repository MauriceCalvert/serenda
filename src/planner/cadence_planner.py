"""Cadence planner — places cadences at key arrivals (spec:
docs/Tier4_Specs/cadence_planner.md).

All cadences, including the final PAC, are planned here and rendered
by cadence_renderer. The final PAC resolves at total_bars (the
earlier spec draft said total_bars - 1, which leaves the last bar
uncovered and contradicts formal_plan.als NoGaps; corrected in the
spec alongside this implementation).
"""

import logging
from fractions import Fraction
from pathlib import Path

from cadence.cadence_renderer import CadenceTemplate, load_cadence_template
from common.constants import (
    CADENCE_BUDGET_BARS_PER,
    CADENCE_DOPPIA_MIN_TENSION,
    CADENCE_TEMPLATE_FOR_TYPE,
    CADENCE_TRILLATA_MIN_TENSION,
)
from common.domain import CadenceSpec, DramaturgicArc, Scoring
from planner import arc_planner, entry_planner
from planner.key_planner import is_major, key_at_bar
from tracer import get_tracer

_logger: logging.Logger = logging.getLogger(__name__)

HC_BARS: int = 1
FULL_CADENCE_BARS: int = 2


def cadence_type_for(tension: float, structural_weight: str) -> str:
    """Type table (cadence_planner.md).

    The DC rows: a peak-tension arrival refuses to close — the
    deceptive resolution is the cheapest genuine surprise in the
    system. v1.1 item 4 added the major row; v1.3 item 9 (operator:
    resolve) adds the minor row — bass 5 -> 6 lands on the natural
    submediant, the classic deception in minor, which the renderer's
    DC substitution already supports. Final cadences are always PAC.
    """
    if structural_weight == "final":
        return "PAC"
    if structural_weight == "major":
        if tension >= 0.75:
            return "DC"
        if tension >= 0.6:
            return "PAC"
        if tension >= 0.3:
            return "IAC"
        return "HC"
    if structural_weight == "minor":
        if tension >= 0.75:
            return "DC"
        return "HC"
    assert False, f"Unknown structural_weight {structural_weight!r}"


def suspension_for(tension: float, inversion_interval: int) -> str | None:
    """Suspension table; PR-021: no 4-3 at Jv = -7."""
    if tension >= 0.7:
        return "7-6" if inversion_interval == 7 else "4-3"
    if tension >= 0.4:
        return "7-6"
    return None


def cadence_bar_range(spec: CadenceSpec) -> range:
    """Bars consumed by this cadence."""
    return range(spec.bar - spec.bars + 1, spec.bar + 1)


def template_for(cadence_type: str, tension: float, is_final: bool) -> str:
    """Template selection by tension (v1.1 item 3c).

    PACs vary with the moment: a peak-tension intermediate PAC stamps
    the suspension-laden cadenza_doppia, a hot final close the
    brilliant cadenza_trillata. All selected templates span 2 bars,
    so CadenceSpec.bars and the coverage invariants are unaffected.
    """
    if cadence_type != "PAC":
        return CADENCE_TEMPLATE_FOR_TYPE[cadence_type]
    if is_final:
        if tension >= CADENCE_TRILLATA_MIN_TENSION:
            return "cadenza_trillata"
        return "cadenza_composta"
    if tension >= CADENCE_DOPPIA_MIN_TENSION:
        return "cadenza_doppia"
    return "cadenza_composta"


def _octaves_for(
    template_name: str,
    local_key: str,
    start_bar: int,
    arc: DramaturgicArc,
    scoring: Scoring,
    total_bars: int,
    metre: tuple[int, int],
    templates_path: Path,
) -> dict[int, list[int]]:
    """Explicit per-note octaves for both template voices (L025)."""
    template: CadenceTemplate = load_cadence_template(
        templates_path=templates_path,
        name=template_name,
        metre=metre,
    )
    voices: list[int] = sorted(scoring.assignments)
    soprano_voice: int = voices[0]
    bass_voice: int = voices[-1]
    octaves: dict[int, list[int]] = {}
    bass_first: int | None = None
    # Bass first at its own register centre; the soprano then anchors a
    # tenth-plus above the bass's actual opening pitch. Uncoupled
    # per-voice centring left the cadence stamps 31-33 semitones wide
    # at every mid-piece cadence (the soprano register rides the rising
    # arc; the soprano, not the bass, is the outlier to pull in).
    for voice, line in (
        (bass_voice, template.bass),
        (soprano_voice, template.soprano),
    ):
        register: tuple[int, int] = arc_planner.register_target(
            arc=arc, voice=voice, bar=start_bar, scoring=scoring,
            total_bars=total_bars,
        )
        inst = scoring.assignments[voice]
        register = entry_planner.fit_register(
            degrees=list(line.degrees),
            key=local_key,
            register=register,
            instrument_range=(inst.sounding_low, inst.sounding_high),
            voice=voice,
            bar=start_bar,
        )
        target: int | None = (
            bass_first + 16 if bass_first is not None else None
        )
        if target is not None and target < register[0]:
            # A register narrower than an octave admits exactly one
            # octave per degree, making the target a no-op; open the
            # floor down to the target so the coupled placement is
            # actually reachable (register = soft hint, L003).
            register = (max(inst.sounding_low, target - 7), register[1])
        octaves[voice] = entry_planner.assign_octaves(
            degrees=list(line.degrees), key=local_key, register=register,
            first_target=target,
        )
        if voice == bass_voice:
            bass_first = entry_planner._degree_octave_midi(
                degree=line.degrees[0], octave=octaves[voice][0], key=local_key,
            )
    return octaves


def cadence_budget(total_bars: int) -> int:
    """Interior cadence budget (v1.3 item 2, OD-2 ruling):
    max(1, total_bars // 10) — 3 for a 34-bar invention, 3-4 across
    the seed-varied 30-40 range."""
    return max(1, total_bars // CADENCE_BUDGET_BARS_PER)


def plan_cadences(
    key_journey: list[tuple[int, str]],
    arc: DramaturgicArc,
    total_bars: int,
    metre: tuple[int, int],
    scoring: Scoring,
    templates_path: Path,
    inversion_interval: int,
) -> list[CadenceSpec]:
    """One cadence per key arrival WITHIN THE BUDGET plus the final
    PAC at total_bars. Arrivals beyond the budget become passing
    modulations (v1.3 item 2): the key changes inside the episode, no
    stamp, no entry after it — lowest-tension arrivals demote first
    (Bach's inventions modulate more than they close)."""
    assert len(key_journey) >= 1, "empty key journey"

    home_key: str = key_journey[0][1]

    candidates: list[tuple[float, int, str, str]] = []  # (tension, bar, type, key)

    # Intermediate: resolve one bar before each later arrival.
    for arrival_bar, arrival_key in key_journey[1:]:
        resolution: int = arrival_bar - 1
        if resolution >= total_bars - 1:
            continue  # merges into the final cadence
        tension: float = arc_planner.tension_at(arc=arc, bar=resolution)
        weight: str = "major" if is_major(key=arrival_key) else "minor"
        ctype: str = cadence_type_for(tension=tension, structural_weight=weight)
        local_key: str = key_at_bar(key_journey=key_journey, bar=resolution)
        candidates.append((tension, resolution, ctype, local_key))

    budget: int = cadence_budget(total_bars=total_bars)
    if len(candidates) > budget:
        by_tension: list[tuple[float, int, str, str]] = sorted(
            candidates, key=lambda c: (c[0], c[1]),
        )
        demoted: list[tuple[float, int, str, str]] = by_tension[
            : len(candidates) - budget
        ]
        for tension, bar, ctype, local_key in demoted:
            get_tracer().trace_decision(
                f"L2 Cadence bar {bar} {local_key} {ctype} demoted: "
                f"passing modulation (budget {budget}, tension "
                f"{tension:.2f})"
            )
            _logger.info(
                "cadence at bar %d demoted to passing modulation "
                "(budget %d, tension %.2f)", bar, budget, tension,
            )
        kept: set[int] = {c[1] for c in by_tension[len(candidates) - budget:]}
        candidates = [c for c in candidates if c[1] in kept]

    planned: list[tuple[int, str, str]] = [
        (bar, ctype, local_key) for _t, bar, ctype, local_key in candidates
    ]

    # Final PAC resolves on the last bar, in the home key.
    planned.append((total_bars, "PAC", home_key))

    # Overlap demotion: earlier arrival drops when bar ranges collide.
    accepted: list[tuple[int, str, str]] = []
    for item in sorted(planned, key=lambda t: t[0]):
        bar, ctype, local_key = item
        bars: int = HC_BARS if ctype == "HC" else FULL_CADENCE_BARS
        rng: set[int] = set(range(bar - bars + 1, bar + 1))
        collision: tuple[int, str, str] | None = None
        for prev in accepted:
            pbars: int = HC_BARS if prev[1] == "HC" else FULL_CADENCE_BARS
            if rng & set(range(prev[0] - pbars + 1, prev[0] + 1)):
                collision = prev
                break
        if collision is not None:
            _logger.warning(
                "cadence at bar %d (%s) demoted: overlaps cadence at bar %d; "
                "key arrival treated as passing modulation",
                collision[0], collision[1], bar,
            )
            accepted.remove(collision)
        accepted.append(item)

    specs: list[CadenceSpec] = []
    for bar, ctype, local_key in sorted(accepted, key=lambda t: t[0]):
        bars = HC_BARS if ctype == "HC" else FULL_CADENCE_BARS
        is_final: bool = bar == total_bars
        tension = arc_planner.tension_at(arc=arc, bar=bar)
        template_name: str = template_for(
            cadence_type=ctype, tension=tension, is_final=is_final,
        )
        specs.append(CadenceSpec(
            bar=bar,
            cadence_type=ctype,
            local_key=local_key,
            suspension=suspension_for(
                tension=tension, inversion_interval=inversion_interval,
            ),
            bars=bars,
            octaves=_octaves_for(
                template_name=template_name,
                local_key=local_key,
                start_bar=bar - bars + 1,
                arc=arc,
                scoring=scoring,
                total_bars=total_bars,
                metre=metre,
                templates_path=templates_path,
            ),
            template=template_name,
        ))
        _logger.debug(
            "cadence: bar %d %s (%s) in %s (final=%s)",
            bar, ctype, template_name, local_key, is_final,
        )

    assert specs[-1].cadence_type == "PAC" and specs[-1].bar == total_bars, (
        "the last cadence must be the final PAC"
    )
    return specs
