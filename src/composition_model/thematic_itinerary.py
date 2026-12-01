"""A plan-first form for thematic exchanges along a harmonic itinerary."""
from pathlib import Path
from fractions import Fraction

from common.domain import CadenceSpec, DramaturgicArc, FigurationSpec, FormalPlan, GeneratedSubjectPair
from common.domain import HarmonicGrid, Note, ResolvedBrief, Scoring
from common.domain_register import RegisterFrame
from common.ticks import Ticks
from composition_model.base import PlanSpans
from composition_model.sectional import SectionalModel
from composition_model.thematic_itinerary_harmony import slots
from composition_model.thematic_itinerary_plan import plan_lines
from composition_model.thematic_itinerary_rules import itinerary, labels, rules
from composition_model.thematic_itinerary_seating import attacks
from composition_model.thematic_itinerary_subject_scan import scan
from rng import RngSource
from theory.grid_harmony import degree_of_pc, slot_at
from theory.metre import bar_length, beat_length
from common.domain_model_parts import PITCH_CLASSES
from tracer import NULL_TRACER, Tracer


class ThematicItineraryModel(SectionalModel):
    name = "thematic_itinerary"
    required_home_mode = "major"
    variable_bar_metre = True

    def journey_labels(self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
                       answer_interval: int, seed: int, scope: str) -> list[str]:
        return labels(rules(str(merged["plan_models"])))

    def generate_pair(self, *, brief: ResolvedBrief, tracer: Tracer) -> GeneratedSubjectPair | None:
        if brief.subject_stem is None:
            return None
        policy = rules(brief.plan_models).exhibition
        assert policy, "This itinerary does not take a subject pin."
        exchanges = tuple(policy["exchanges"])
        for item in scan(tuple(policy["reference_metre"]), exchanges):
            if item.pair.source_stem == brief.subject_stem and item.score[0] == len(exchanges) + 2:
                return item.pair
        raise AssertionError(f"Subject {brief.subject_stem} is not a certified reference complex for this itinerary.")

    def check_brief_compatibility(self, *, brief: ResolvedBrief) -> None:
        self.body_bars(brief=brief)

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        assert brief.schedule_bars is None and brief.duration_seconds is None, (
            "The itinerary derives its length from the station policies")
        return sum(s.bars for s in itinerary(brief))

    def final_running_subdivision(self, *, rhythmic_archetype: str, continuous_flow: bool,
                                  base_subdivision: int) -> None:
        return None

    def final_cadence_request(self, *, brief: ResolvedBrief, scoring: Scoring) -> None:
        return None

    def plan_spine(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, body_bars: int,
        jitter_rng: RngSource | None, arc: DramaturgicArc, scoring: Scoring, metre: tuple[int, int],
        templates_path: Path, inversion_interval: int, cadence_rng: RngSource, tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        return [(s.start, s.key) for s in itinerary(brief) if s.station.kind != "applied"], []

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring, arc: DramaturgicArc,
        cadences: list[CadenceSpec], key_journey: list[tuple[int, str]], total_bars: int, content_rng: RngSource,
        tracer: Tracer = NULL_TRACER, register_frame: RegisterFrame | None,
    ) -> PlanSpans:
        bar, beat = bar_length(brief.metre), beat_length(brief.metre)
        policy = rules(brief.plan_models)
        lines = plan_lines(brief, scoring, content_rng, tracer)
        spans, harmony = [], []
        local_key = brief.home_key
        for stop in itinerary(brief):
            start = (stop.start - 1) * bar
            end = start + stop.bars * bar
            run = tuple(line for line in lines if start <= line.start * beat < end)
            if stop.station.kind != "applied":
                local_key = stop.key
            spans.append(FigurationSpec(start_bar=stop.start, bars=stop.bars, from_key=local_key,
                                        progression=(1,) * stop.bars, thematic_lines=run))
            station_slots = tuple(slots(stop=stop, local_key=local_key, start=start, end=end, beat=beat,
                                        motif=policy.motif, display_policy=policy.display, seed=brief.seed))
            harmony.extend(station_slots)
            tracer.trace_decision(f"Itinerary {stop.station.kind} bars {stop.start}-{stop.start + stop.bars - 1} "
                                  f"area {stop.station.area}, {station_slots[0].numeral} "
                                  f"in {station_slots[0].local_key}, root pc {station_slots[0].root_pc}")
        return PlanSpans(entries=[], episodes=[], figurations=spans, harmonic_grid=HarmonicGrid(tuple(harmony)))

    def render_model_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan, pair: GeneratedSubjectPair | None,
        scoring: Scoring, bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        return emit_itinerary(brief, plan, scoring, tracer)


def emit_itinerary(brief: ResolvedBrief, plan: FormalPlan, scoring: Scoring, tracer: Tracer) -> list[Note]:
    beat = beat_length(brief.metre)
    assert scoring.formation is not None
    notes: list[Note] = []
    for span in plan.figurations:
        for line in span.thematic_lines:
            pitches = []
            for attack in attacks(line):
                at = Ticks(attack.start * beat)
                key = slot_at(grid=plan.harmonic_grid, onset=at).local_key
                pc = attack.pitch % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
                duration = Ticks((attack.end - attack.start) * beat)
                notes.append(Note(attack.pitch, at, duration, attack.voice, degree_of_pc(pc=pc, key=key), key))
                pitches.append(attack.pitch)
            part = scoring.formation.parts[line.voice].name
            measure = int(line.start * beat / plan.bar_length) + 1
            in_bar = 1 + (line.start * beat % plan.bar_length) / beat
            tracer.trace_decision(f"Itinerary sounded {line.role} part {part} (track {line.voice}) "
                                  f"bar {measure} felt beat {in_bar}, offset {line.start}, "
                                  f"scale {line.scale}, pitches {pitches}")
    return sorted(notes, key=lambda note: (note.onset, note.voice))
