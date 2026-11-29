"""The cantus variation Form -- a GIVEN tune stated whole once per variation, the setting changed each time
(docs/Tier3_Design/partite_genre.md; the chorale partita's practice, Bach's Partite diverse and Orgelbuchlein).

Like the canon Form it subclasses the imitative one only for its material (the operator's imported tune, pinned by
`subject_library: imported` + `subject_stem`), lays the same material N times in ONE key, and self-sizes: the body is
the ladder's variations times the tune's length, then the close engine's final. Each variation is a figuration span
whose grid is its own skeleton's roots (the canon's ground grid), so every variation is a different harmonisation;
the voices are the tune, a certified level line or a walking line, and on the last variation the tune ornamented
(cantus_variation_rows, cantus_variation_render, cantus_ornament).
"""
from fractions import Fraction
from pathlib import Path

from common.domain import (CadenceSpec, DramaturgicArc, FigurationSpec, FormalPlan, GeneratedSubjectPair, HarmonicGrid,
                           Note, ResolvedBrief, Scoring)
from common.domain_register import RegisterFrame
from composition_model.base import PlanSpans
from composition_model.cantus_answer_rhythm import answering_attacks
from composition_model.cantus_beat_grid import beat_grid
from composition_model.cantus_ornament import QUAVER, ornament
from composition_model.cantus_tune import given_tune, tune_pickup
from composition_model.cantus_register import tune_bases
from composition_model.cantus_variation_render import (BASS_MEAN, TOP_MEAN, second_phrase, tune,
                                                       without_pickup, walk)
from composition_model.cantus_variation_rows import ANSWERING_LEVELS, LADDER, Variation, variations
from composition_model.imitative import ImitativeModel
from planner.cadence_planner import plan_cadences
from planner.key_planner_arrival_jitter import JourneyBounds
from rng import RngSource
from subject_generator.subject_dcp_bridge import numeral_root_degree
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from subject_source_dcp import pair_from_subject
from tracer import NULL_TRACER, Tracer
from weave.weave_note import Placed, to_notes

_UPPER, _LOWER = 0, 1


class CantusVariationModel(ImitativeModel):
    name = "cantus_variation"

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None

    def journey_labels(self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str, answer_interval: int,
                       seed: int, scope: str) -> list[str]:
        return [tonic]

    def journey_bounds(self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None) -> JourneyBounds:
        return JourneyBounds()   # one key: no arrival to reserve bars for

    def minimum_body_bars(self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None) -> int:
        return self.body_bars(brief=brief)

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        return len(LADDER) * brief.subject_length_bars

    def generate_pair(self, *, brief: ResolvedBrief, tracer: Tracer,
                      subject_source: SubjectSource = DEFAULT_SUBJECT_SOURCE) -> GeneratedSubjectPair | None:
        if brief.tune is not None:
            # A tune read from its source: the line alone, no countersubject solved (partite_genre.md S13).
            tracer.trace_decision(f"L1 Subject: tune {brief.tune}, pick-up of {tune_pickup(brief)} note(s)")
            return pair_from_subject(given_tune(brief).subject)
        assert brief.subject_library == "imported" and brief.subject_stem, (
            f"genre {brief.genre!r} sets a GIVEN tune: name it with `tune: <name>` (its .mid, with its key "
            f"signature, in data/counterpoint/imported/_sources/), or pin an imported row with "
            f"`subject_library: imported` and "
            f"`subject_stem: import_<name>_...` (tools/dcp/dcp_subject_import.py imports one)")
        return super().generate_pair(brief=brief, tracer=tracer, subject_source=subject_source)

    def plan_spine(self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, body_bars: int,
                   jitter_rng: "RngSource | None", arc: DramaturgicArc, scoring: Scoring, metre: tuple[int, int],
                   templates_path: Path, inversion_interval: int, cadence_rng: "RngSource",
                   tracer: Tracer = NULL_TRACER) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        journey: list[tuple[int, str]] = [(1, brief.home_key)]
        return journey, plan_cadences(
            key_journey=journey, arc=arc, body_bars=body_bars, metre=metre, scoring=scoring,
            templates_path=templates_path, inversion_interval=inversion_interval, cadence_rng=cadence_rng,
            final=self.final_cadence_request(brief=brief, scoring=scoring), continuous=True, tracer=tracer)

    def build_spans(self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring,
                    arc: DramaturgicArc, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
                    total_bars: int, content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
                    register_frame: "RegisterFrame | None") -> PlanSpans:
        assert pair is not None, "the cantus variation Form sets a tune"
        n: int = brief.subject_length_bars
        spans: list[FigurationSpec] = []
        vs: tuple[Variation, ...] = variations(brief=brief, pair=pair)
        for k, v in enumerate(vs):
            tracer.trace_decision(f"L1 Variation {k + 1}: tune {v.tune}, {v.level}{', ornamented' if v.ornament else ''}"
                                  f", {' '.join(v.skeleton)})")
            spans.append(FigurationSpec(start_bar=1 + k * n, bars=n, from_key=brief.home_key,
                                        progression=tuple(numeral_root_degree(s) for s in v.skeleton)))
        body: int = len(spans) * n
        assert sum(c.bars for c in cadences) == total_bars - body, (
            f"the body tiles {body} bars and the close {sum(c.bars for c in cadences)}, not the {total_bars} planned")
        # The grid is the tune harmonised BEAT by beat over each variation's skeleton (cantus_beat_grid), not the
        # skeleton's chord per bar: every beat's chord holds the tune's own note.
        return PlanSpans(entries=[], episodes=[], figurations=spans, harmonic_grid=beat_grid(
            pair=pair, skeletons=tuple(v.skeleton for v in vs), bass_led=tuple(v.tune == "bass" for v in vs),
            key=brief.home_key, metre=brief.metre, pickup=tune_pickup(brief),
            cadences=cadences, total=Fraction(*brief.metre) * total_bars))

    def render_model_body(self, *, brief: ResolvedBrief, plan: FormalPlan, pair: GeneratedSubjectPair | None,
                          scoring: Scoring, bar_length: Fraction, tracer: Tracer) -> list[Note]:
        assert pair is not None, "the cantus variation Form sets a tune"
        key, grid, span = brief.home_key, plan.harmonic_grid, bar_length * brief.subject_length_bars
        vs: tuple[Variation, ...] = variations(brief=brief, pair=pair)
        beat: Fraction = Fraction(1, brief.metre[1])
        half: Fraction = second_phrase(pair)
        fixed: list[Placed] = []
        compasses = scoring.voice_compass()
        for k, v in enumerate(vs):
            part = _UPPER if v.tune == "top" else _LOWER
            fixed += _tune_statement(
                pair=pair, brief=brief, grid=grid, span=span, bar=bar_length, beat=beat,
                index=k, part=part, compass=compasses[part], florid=v.ornament, last=k == len(vs) - 1)
        # The walks are solved LAST FIRST: each one's closing move then sees the next variation's opening in BOTH
        # parts, the next walk included -- it took the octave out of bar 16-17 (A4/A3 -> D4/D3, once the bass-led
        # variation half-closed) -- and a walk followed by a walk in its own part closes onto that walk's first note.
        for k, v in reversed(list(enumerate(vs))):
            part: int = _LOWER if v.tune == "top" else _UPPER
            close: list[int] = [p.pitch for p in fixed if p.voice == part and p.onset == span * (k + 1)]
            # The first statement's first half is the tune ALONE: the bass enters with its second ("Parsley...",
            # operator 2026-10-05). Under a plain tune the walk falls through each phrase (Bob: "they tick over");
            # under the ornamented tune it keeps the steady walk the operator approved ("much better", 2026-10-05).
            fixed += walk(fixed=fixed, grid=grid, metre=brief.metre, start=span * k + (half if k == 0 else 0),
                          end=span * (k + 1), part=part, over=None if v.tune == "top" else _LOWER,
                          close=close[0] if close else None, unit=QUAVER, compass=compasses[part],
                          phrases=None if v.ornament else frozenset({span * k, span * k + half}),
                          attacks=answering_attacks(pair=pair, metre=brief.metre, start=span * k, seed=brief.seed,
                                                    syncopated=v.level == "syncopated")
                          if v.level in ANSWERING_LEVELS else None)
        return to_notes(sorted(fixed, key=lambda p: (p.onset, p.voice)), key)


def _tune_statement(*, pair: GeneratedSubjectPair, brief: ResolvedBrief, grid: HarmonicGrid,
                    span: Fraction, bar: Fraction, beat: Fraction, index: int, part: int,
                    compass: tuple[int, int], florid: bool, last: bool) -> list[Placed]:
    """Seat the complete statement, including its written-out ornaments, as a unit."""
    key = brief.home_key
    mean = TOP_MEAN if part == _UPPER else BASS_MEAN
    for base in tune_bases(pair=pair, key=key, mean=mean, compass=compass):
        line = tune(pair=pair, key=key, base=base, start=span * index, voice=part)
        if last:
            line = without_pickup(line=line, pickup=tune_pickup(brief), end=span * (index + 1))
        if not florid:
            return line
        held = line[-1].onset if last else span * (index + 1)
        decorated = [p for p in ornament(tune=line, key=key, grid=grid, beat=beat, bar=bar, compass=compass) if p.onset < held]
        decorated.extend(p for p in line if p.onset >= held)
        if all(compass[0] <= p.pitch <= compass[1] for p in decorated):
            return decorated
    assert False, f"Partite variation {index + 1} has no octave that fits the ornamented tune in {compass}."
