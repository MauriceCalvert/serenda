"""The rondo_perpetuo composition_model -- a solo-violin moto perpetuo (La Ronde des Lutins model).

A DCP subject is STATED whole, TRANSFORMED whole, then DEVELOPED as one continuous violin line over a
home->dominant->home journey, shaped as an audible ARC. It wires the derivation-ledger engine
(`planner.derivation_scheduler`) for the per-bar degree + a pool-derived cell, and layers the rondo's
own arc on top (the ledger engine itself is unchanged):

  * SUBJECT: `prize_C_3_415` (data/subjects/), a 13-note line filling one 4/4 bar (16/16). Its first
    6 notes are the head cell, its last 7 the tail cell (fed to the ledger).
  * PRESENTATION (`presentation_specs`): states the whole subject, then whole-subject transforms
    (invert / retrograde / retrograde-inversion / scale-run, dealt per degree by `_whole_shape`),
    each a FULL bar (16/16 -> no rest).
  * DEVELOPMENT ARC (`development_specs`): the ledger supplies each bar's degree + cell over its
    home->dominant->home journey; this layer shapes an AUDIBLE arc -- a register climb to the dominant
    climax and a descent (`_arc_octave`) across the violin's full ambitus, a bar-to-bar switch between
    the WHOLE subject and a CELL (`_is_whole_bar`), a changing rhythmic GAIT (`_cell_gait`) with broad
    BREATH bars that leave a short rest (`_is_breath`), the head-REFRAIN returning whole at the reprise
    (stated then transformed, re-lit an octave up), a DESCENDING scalar coda drive into the cadence,
    and no two bars alike (`_whole_shape` per degree / `_distinct` for cells).

The arc constants and pure per-bar decisions live in `rondo_perpetuo_support` (M008). Rendered as ONE
violin line (`realize_subject`), companion tacet -- so the plan sounds as a single continuous melody.
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import yaml

from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    FigurationSpec,
    GeneratedSubjectPair,
    GestureCell,
    HarmonicGrid,
    ResolvedBrief,
    Scoring,
)
from composition_model.base import PlanSpans
from composition_model.prelude_arch import PreludeArchModel, _PEDAL_FAMILY
from composition_model.rondo_perpetuo_support import (
    _DEFAULT_TOTAL_BARS,
    _HEAD_NOTES,
    _LEDGER_FLOOR_BARS,
    _PRES_BARS,
    _PRESENTATION_DEGREES,
    _SUBJECT_PATH,
    _arc_octave,
    _bar_material,
    _cell,
    _whole_shape,
)
from planner.cadence_planner import plan_cadences
from planner.derivation_scheduler import build_derivation_ledger, derivation_regions
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import dominant, key_at_bar
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from tracer import NULL_TRACER, Tracer


def _load_prize_material() -> tuple[GestureCell, GestureCell, GestureCell]:
    """`prize_C_3_415` as (full subject, head cell, tail cell). The FULL subject drives the
    presentation; the two cells (operator: '1st 6 and last 7') drive the derivation ledger."""
    assert _SUBJECT_PATH.is_file(), (
        f"rondo_perpetuo subject {_SUBJECT_PATH} not found -- the operator pinned prize_C_3_415; "
        f"commit it or fix the path"
    )
    data = yaml.safe_load(_SUBJECT_PATH.read_text(encoding="utf-8"))
    pls: list[int] = [int(x) for x in data["subject"]["pitch_levels"]]
    durs: list[Fraction] = [Fraction(str(x)) for x in data["subject"]["durations"]]
    assert len(pls) == len(durs) >= _HEAD_NOTES + 2, (
        f"prize_C_3_415 has {len(pls)} notes; need >= {_HEAD_NOTES + 2} to make two cells"
    )
    full: GestureCell = _cell(pls, durs)
    head: GestureCell = _cell(pls[:_HEAD_NOTES], durs[:_HEAD_NOTES])
    tail: GestureCell = _cell(pls[_HEAD_NOTES:], durs[_HEAD_NOTES:])
    return full, head, tail


def shifted_journey(*, home: str, ledger_body: int) -> list[tuple[int, str]]:
    """The modulating key journey, in ABSOLUTE bars: the presentation (bars 1.._PRES_BARS) stays in
    the tonic, and the derivation's own home->dominant->home journey sits AFTER it, so its region
    bars shift by _PRES_BARS. The RETURN region sits wholly in the dominant (the scheduler asserts
    it): a genuine departure. plan_spine and development_specs both key off these SAME regions (L017)."""
    regions = derivation_regions(body_end=ledger_body)
    return [
        (1, home),
        (_PRES_BARS + regions.dom_start, dominant(home)),
        (_PRES_BARS + regions.reprise_start, home),
    ]


def presentation_specs(*, full: GestureCell, home: str, dealt: dict[int, int]) -> list[FigurationSpec]:
    """PHASE 1+2 -- state the whole subject then a few whole-subject transforms, each a FULL 4/4 bar
    (16/16 -> no rest) in the tonic at octave 0. `dealt` deals the per-degree shapes and is SHARED
    with the development, so no later whole-bar photocopies one of these."""
    specs: list[FigurationSpec] = []
    for i, degree in enumerate(_PRESENTATION_DEGREES):
        _kind, cell = _whole_shape(full=full, degree=degree, dealt=dealt)
        specs.append(FigurationSpec(
            start_bar=i + 1, bars=1, from_key=home, lead_voice=0,
            progression=(degree,), figure_family=_PEDAL_FAMILY, lead_role="soprano",
            pedal_degree=degree, companion="tacet", spun_cell=cell, subject_line=True,
        ))
    return specs


def development_specs(
    *, full: GestureCell, head: GestureCell, tail: GestureCell, ledger_body: int, home: str,
    key_journey: list[tuple[int, str]], content_rng: RngSource, dealt: dict[int, int], tracer: Tracer,
) -> list[FigurationSpec]:
    """PHASE 3 -- the ledger (engine UNCHANGED) supplies each bar's degree + a pool-derived cell over
    its home->dominant->home journey, built in ledger-LOCAL bars then shifted by _PRES_BARS. Each bar's
    register octave (the arc) and its material (whole/cell/breath/coda) come from the support helpers."""
    regions = derivation_regions(body_end=ledger_body)
    local_journey: list[tuple[int, str]] = [
        (1, home), (regions.dom_start, dominant(home)), (regions.reprise_start, home),
    ]
    entries = build_derivation_ledger(
        head=head, cs_body=tail, body_end=ledger_body, key_journey=local_journey, content_rng=content_rng,
    )
    seen: set[tuple] = set()
    specs: list[FigurationSpec] = []
    for j0, e in enumerate(entries):
        j: int = j0 + 1
        octave: int = _arc_octave(j=j, regions=regions, ledger_body=ledger_body)
        cell, breathe, label = _bar_material(
            j=j, e=e, full=full, head=head, tail=tail, regions=regions, dealt=dealt, seen=seen)
        abs_bar: int = j + _PRES_BARS
        specs.append(FigurationSpec(
            start_bar=abs_bar, bars=1,
            from_key=key_at_bar(key_journey=key_journey, bar=abs_bar), lead_voice=0,
            progression=(e.degree,), figure_family=_PEDAL_FAMILY, lead_role="soprano",
            pedal_degree=e.degree, companion="tacet", spun_cell=cell, subject_line=True,
            register_octave=octave, breathe=breathe,
        ))
        tracer.trace_decision(
            f"L2c RondoPerpetuo bar {abs_bar}: {label} oct {octave} "
            f"({key_at_bar(key_journey=key_journey, bar=abs_bar)} deg {e.degree}, cell {cell.intervals})"
        )
    return specs


class RondoPerpetuoModel(PreludeArchModel):
    """Drives the derivation-ledger engine off the two prize cells, rendered as one violin line.
    Inherits PreludeArchModel's VM render + resolve seams; overrides length, journey and the plan."""

    name = "rondo_perpetuo"

    def generate_pair(self, *, brief: ResolvedBrief, tracer: Tracer) -> GeneratedSubjectPair | None:
        return None  # the subject is read from the prize file in build_spans, not a stated pair

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        return max(_DEFAULT_TOTAL_BARS, brief.schedule_bars or _DEFAULT_TOTAL_BARS)

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        return [tonic]  # the REAL modulating journey is built in plan_spine

    def plan_spine(
        self, *, brief: ResolvedBrief, total_bars: int, jitter_rng: "RngSource | None",
        arc: DramaturgicArc, scoring: Scoring, metre: tuple[int, int], templates_path: Path,
        inversion_interval: int, cadence_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        home: str = brief.home_key
        cadences: list[CadenceSpec] = plan_cadences(
            key_journey=[(1, home)], arc=arc, total_bars=total_bars, metre=metre, scoring=scoring,
            templates_path=templates_path, inversion_interval=inversion_interval,
            cadence_rng=cadence_rng, continuous=brief.continuous_flow,
            final_family=brief.final_family, tracer=tracer,
        )
        body_end: int = total_bars - cadences[-1].bars
        ledger_body: int = body_end - _PRES_BARS
        assert ledger_body >= _LEDGER_FLOOR_BARS, (
            f"rondo_perpetuo: {ledger_body} derivation bars (body {body_end} - presentation "
            f"{_PRES_BARS}) < the {_LEDGER_FLOOR_BARS}-bar floor; ask for >= "
            f"{_LEDGER_FLOOR_BARS + _PRES_BARS + cadences[-1].bars} total bars."
        )
        return shifted_journey(home=home, ledger_body=ledger_body), cadences

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring,
        arc: DramaturgicArc, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
        total_bars: int, content_rng: RngSource, tracer: Tracer = NULL_TRACER,
    ) -> PlanSpans:
        home: str = brief.home_key
        body_end: int = total_bars - cadences[-1].bars
        ledger_body: int = body_end - _PRES_BARS
        full, head, tail = _load_prize_material()
        dealt: dict[int, int] = {}               # per-degree shape counter, SHARED presentation->development
        figurations: list[FigurationSpec] = (
            presentation_specs(full=full, home=home, dealt=dealt)
            + development_specs(
                full=full, head=head, tail=tail, ledger_body=ledger_body, home=home,
                key_journey=key_journey, content_rng=content_rng, dealt=dealt, tracer=tracer)
        )
        validate_figuration_invariants(
            figurations=figurations, cadences=cadences, total_bars=total_bars,
        )
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
            total_bars=total_bars, metre=brief.metre, figurations=figurations, tracer=tracer,
        )
        return PlanSpans(
            entries=[], episodes=[], figurations=figurations, harmonic_grid=harmonic_grid,
        )
