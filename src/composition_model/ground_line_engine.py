"""The GROUND LINE engine: a solo line over an implied harmonic ground, behind the `solo_line` Form
(`docs/Tier3_Design/chaconne/_readme.md` S8.1).

Plan, check, execute (`docs/Tier3_Design/plan_execute.md`): `build_spans` draws every statement's ground and derives its
harmony (`ground_line_plan`), holds the plan against the instrument (`_plausible`), writes the line left to right
(`ground_line_write`), lays the grid (`ground_line_grid`) and reads each written pitch as a natural and its degree for the
Form's render, a double stop's lower note as a grip. The metre, the length and the key itinerary are the slice's own.
Every musical decision is a record in the slice the genre names with `plan_models:`; the code names no genre,
instrument or pitch (M010, M011, L029).
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from common.domain import (CadenceSpec, DramaturgicArc, FigurationSpec, GeneratedSubjectPair, HarmonicGrid,
                           ResolvedBrief, Scoring)
from common.domain_line_note import LineNote
from composition_model.base import PlanSpans
from composition_model.ground_line_grid import ground_grid
from composition_model.ground_line_plan import Statement, plan_statements
from composition_model.ground_line_rules import GroundLineRules, load_ground_line_rules
from composition_model.ground_line_write import Sounding, write_line
from composition_model.solo_line_pitch import degree, natural
from composition_model.solo_line_slice import slice_dir
from composition_model.solo_line_walk_grid import SOLO_VOICE
from planner.key_journey_resolver import resolve_journey
from rng import RngSource
from theory.grid_harmony import degree_of_pc, slot_at
from theory.harmony_scale import parse_key
from tracer import Tracer

# The resolver's labels for the home mode and its parallel, by the home's mode.
_LABELS: dict[str, dict[str, str]] = {"minor": {"home": "i", "parallel": "I"}, "major": {"home": "I", "parallel": "i"}}
_FLOOR = "lowest_open_string"


class GroundLineEngine:
    name: str = "ground_line"

    def pinned_metre(self, *, merged: dict, seed: int, mode: str) -> tuple[int, int] | None:
        return tuple(_rules(merged.get("plan_models")).value("form", "metre"))

    def journey_labels(self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
                       answer_interval: int, seed: int, scope: str) -> list[str]:
        sections = _rules(merged.get("plan_models")).value("form", "sections")
        return [_LABELS[mode_key][section["mode"]] for section in sections]

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        rules = _rules(brief.plan_models)
        beats_per_bar, beat_unit = rules.value("form", "metre")
        bar = Fraction(beats_per_bar, beat_unit)
        entry, count, bars = (rules.value("form", "statement", name) for name in ("entry_beat", "count", "bars"))
        end = (entry - 1) * Fraction(1, beat_unit) + count * bars * bar  # lawcheck: L028 a count of bars and beats as whole notes, a coordinate conversion
        return -(-end // bar)

    def plan_spine(self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, body_bars: int,
                   jitter_rng: RngSource | None, arc: DramaturgicArc, scoring: Scoring, metre: tuple[int, int],
                   templates_path: Path, inversion_interval: int, cadence_rng: RngSource,
                   tracer: Tracer) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        """Each section's key at its first bar; the cadences are the statements' own, so none is appended."""
        rules = _rules(brief.plan_models)
        sections = rules.value("form", "sections")
        keys = resolve_journey(home_key=brief.home_key, journey=[_LABELS[brief.mode][s["mode"]] for s in sections])
        bars = rules.value("form", "statement", "bars")
        firsts = [1 + bars * sum(s["statements"] for s in sections[:i]) for i in range(len(sections))]
        return list(zip(firsts, keys)), []

    def build_spans(self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring,
                    arc: DramaturgicArc, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
                    total_bars: int, content_rng: RngSource, tracer: Tracer) -> PlanSpans:
        rules = _rules(brief.plan_models)
        statements = plan_statements(rules=rules, section_keys=tuple(k for _, k in key_journey), rng=content_rng)
        strings, top = scoring.voice_open_strings()[SOLO_VOICE], scoring.voice_compass()[SOLO_VOICE][1]
        ceilings = {None: max(strings) + rules.value("form", "ceiling")} | {
            name: top - record["value"] for name, record in rules.docs["form"]["high_points"].items()}
        _plausible(statements=statements, rules=rules, floor=min(strings), top=top, ceilings=ceilings)
        for s in statements:
            tracer.trace_decision(f"Ground statement {s.number}: {s.key} {s.family} {list(s.path)} {s.rate} {s.texture}")
        soundings = write_line(statements=statements, rules=rules, floor=min(strings), ceilings=ceilings,
                               rng=content_rng)
        grid = ground_grid(statements=statements, piece_end=total_bars * Fraction(*brief.metre))
        line, grips = _natural(soundings=soundings, grid=grid)
        return PlanSpans(entries=[], episodes=[], figurations=_sections(key_journey=key_journey, total_bars=total_bars,
                                                                        grid=grid, bar=Fraction(*brief.metre)),
                         harmonic_grid=grid, line=line, line_grips=grips)


def _rules(found: object) -> GroundLineRules:
    assert isinstance(found, str) and found, (
        "a solo line on the ground_line engine needs `plan_models:` in its genre file, naming the grammar slice "
        "whose form, ground, harmony, texture, figure and similarity files it plans from (M010)")
    return load_ground_line_rules(slice_dir=Path(slice_dir(slice_name=found)))


def _plausible(*, statements: tuple[Statement, ...], rules: GroundLineRules, floor: int, top: int,
               ceilings: dict[str | None, int]) -> None:
    """The plan against the instrument, before a note is written: under every ceiling, room for the highest bass and
    the narrowest stop above it; every high point above the ordinary ceiling; every window's chord holding its bass."""
    assert rules.value("form", "floor") == _FLOOR, f"form.yaml: the floor rule reads {_FLOOR}"
    highest_bass = floor + rules.value("form", "bass_octave") - 1
    room = highest_bass + min(rules.value("texture", "stop_intervals"))
    assert all(room <= c <= top for c in ceilings.values()), (
        f"the compass tops at MIDI {top} over a floor at {floor}: the ceilings {ceilings} leave no room for a stop over "
        f"the highest bass (MIDI {room}); the instrument cannot hold this slice's register plan")
    assert all(c >= ceilings[None] for c in ceilings.values()), (
        f"the high points {ceilings} sit under the ordinary ceiling: a high point must rise above the line")
    for s in statements:
        assert all(w.bass_pc in w.chord_pcs for w in s.windows), f"statement {s.number}: a window's chord omits its bass"


def _sections(*, key_journey: list[tuple[int, str]], total_bars: int, grid: HarmonicGrid,
              bar: Fraction) -> list[FigurationSpec]:
    """One span per section, in its key, its progression the root degree under each downbeat."""
    lasts = [first - 1 for first, _ in key_journey[1:]] + [total_bars]
    return [FigurationSpec(start_bar=first, bars=last - first + 1, from_key=key, progression=tuple(
        degree_of_pc(pc=slot_at(grid=grid, onset=(b - 1) * bar).root_pc, key=key) for b in range(first, last + 1)))
        for (first, key), last in zip(key_journey, lasts)]


def _natural(*, soundings: tuple[Sounding, ...], grid: object) -> tuple[tuple[LineNote, ...], tuple[LineNote, ...]]:
    """Each written pitch as the natural of its slot's key the grid raises, with its degree; grips the same."""
    line: list[LineNote] = []
    grips: list[LineNote] = []
    for s in soundings:
        slot = slot_at(grid=grid, onset=s.onset)
        key = parse_key(slot.local_key)
        for pitch, into in ((s.midi, line), (s.grip, grips)):
            if pitch is None:
                continue
            nat = natural(pitch, key, slot.raised_natural_pcs)
            into.append(LineNote(onset=s.onset, duration=s.duration, midi=nat, degree=degree(nat, key)))
    return tuple(line), tuple(grips)
