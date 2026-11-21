"""Adapt the shared sequence planner and runner to organ body phrases."""

from dataclasses import replace
from fractions import Fraction
from itertools import takewhile
from random import Random

from common.artefact_gates import exact_keys
from common.domain import HarmonicGrid, Scoring
from common.domain_chordal import Line
from common.domain_support import InnerLine, SupportDraw
from common.section_parts import SectionParts
from composition_model.manual_development_rules import body_runner_rules, body_sequence_rules
from composition_model.manual_handoff_rules import BodyEntry, EntryOperation, PartRole
from composition_model.manual_pedal_opening import chord_stack
from planner.key_planner import key_at_bar
from planner.sequence_progression import SEQUENCE_DEVICES, draw_step, load_sequence_steps, sequence_progression, units_of
from planner.support_plan import plan_support
from realizer.line_steps import hand_range
from realizer.runner import RunnerSpan, realize_runner
from theory.grid_harmony import slot_at
from tracer import Tracer

_BAR = Fraction(1)
_METRE = (4, 4)
_SEQUENCE_SALT = 459704
_SOURCE = "organ_opening_handoffs.yaml"


def development_sequence(
    *, phrases: tuple[tuple[str, tuple[BodyEntry, ...]], ...], journey: list[tuple[int, str]],
    start_bar: int, seed: int, tracer: Tracer,
) -> tuple[tuple[str, tuple[BodyEntry, ...]], ...]:
    rules = exact_keys(raw=body_sequence_rules(), keys=frozenset({"slice", "bars", "unit", "routes"}),
                       source=f"{_SOURCE} sequence")
    bars, unit, routes, slice_name = (rules[key] for key in ("bars", "unit", "routes", "slice"))
    assert type(bars) is int and type(unit) is int and bars >= unit > 0, "organ sequence requires positive bar lengths"
    assert isinstance(slice_name, str) and slice_name in ("organ_trios",), "organ sequence needs a mined organ slice"
    assert isinstance(routes, dict) and all(op in SEQUENCE_DEVICES for op in routes.values()), "invalid organ sequence route"
    rng = Random(seed + _SEQUENCE_SALT)
    result: list[tuple[str, tuple[BodyEntry, ...]]] = []
    for name, events in phrases:
        device = routes.get(name)
        if device is not None:
            assert bars <= len(events) and len({(e.operation, e.lead, e.companions, e.material) for e in events[:bars]}) == 1, (
                f"{name}: a sequence repeats one figure and support model")
            key = key_at_bar(key_journey=journey, bar=start_bar)
            step = draw_step(device=device, units=units_of(bars=bars, unit=unit),
                             table=load_sequence_steps(slice_name=slice_name), rng=rng)
            roots = sequence_progression(bars=bars, unit=unit, step=step, key=key, rng=rng, slots_per_bar=1)
            events = tuple(replace(e, degree=root) for e, root in zip(events[:bars], roots, strict=True)) + events[bars:]
            tracer.trace_decision(f"L2s Organ sequence {name}: unit {unit} bar(s), step {step}, roots {roots}")
        result.append((name, events))
        start_bar += len(events)
    return tuple(result)


def supported_extent(*, entries: tuple[BodyEntry, ...], index: int) -> int:
    if index >= len(entries) or entries[index].operation not in (EntryOperation.SUPPORTED_RUN, EntryOperation.DOMINANT_RUN):
        return 0
    return sum(1 for _ in takewhile(lambda e: e == replace(entries[index], degree=e.degree), entries[index:]))


def supported_body_run(
    *, grid: HarmonicGrid, onset: Fraction, bars: int, companions: tuple[PartRole, ...],
    parts: SectionParts, scoring: Scoring, lead_from: int | None, dominant_values: tuple[Fraction, ...] = (),
) -> dict[int, Line]:
    assert companions == (PartRole.PEDAL, PartRole.LOWER), "organ runner needs pedal and lower manual support"
    profiles = exact_keys(raw=body_runner_rules(), keys=frozenset({"supported_run"}), source=f"{_SOURCE} runner")
    raw = exact_keys(raw=profiles["supported_run"], keys=frozenset({"onsets", "gap", "apex_at", "start_height"}),
                     source=f"{_SOURCE} runner supported_run")
    gap_min, gap_median, gap_max = raw["gap"]
    slots = tuple(slot_at(grid=grid, onset=onset + j * _BAR) for j in range(bars))
    draw = SupportDraw(
        witness="organ body runner", bars=bars, struck_per_bar=(1,) * bars,
        struck_sizes=(len(companions) + 1,) * bars, runner_onsets_per_bar=(raw["onsets"],) * bars,
        runner_gap_min=gap_min, runner_gap_max=gap_max, runner_gap_median=gap_median,
        inner_value=_BAR, runner_apex_at=raw["apex_at"], runner_start_height=raw["start_height"])
    low, high = hand_range(scoring=scoring, voice=parts.foundation)
    plan = plan_support(draw=draw, grid=grid, start_bar=int(onset / _BAR) + 1, bar=_BAR,
                        bass_floor=low, bass_ceiling=high, tonic_pc=slots[0].root_pc, landing=False)
    lower = parts.inner[-1]
    inner = InnerLine(part=lower, notes=tuple(
        (slot.start, slot.end - slot.start, chord_stack(slot, 3)[1]) for slot in slots))
    pedal = [(s.onset, s.duration, s.bass) for s in plan.strikes]
    if dominant_values:
        assert len(dominant_values) == bars, "the dominant runner needs one value per bar"
        plan = replace(plan, values=dominant_values)
        assert len({pitch for _, _, pitch in pedal}) == 1, "a prolonged pedal needs one bass pitch"
        pedal = [(onset, slots[-1].end - onset, pedal[0][2])]
    support = {parts.foundation: pedal, lower: list(inner.notes)}
    plan = replace(plan, inner=(inner,), lead_from=lead_from)
    hand = hand_range(scoring=scoring, voice=parts.lead)
    runner = realize_runner(span=RunnerSpan(
        plan=plan, grid=grid, start=onset, metre=_METRE, lead=parts.lead, compass=hand,
        ceiling=scoring.assignments[parts.lead].tessitura_high or hand[1], support=support))
    return {parts.lead: tuple((o, d, p) for o, d, p, _ in runner),
            **{part: tuple(notes) for part, notes in support.items()}}
