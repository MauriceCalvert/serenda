"""The PHRASE-EXCHANGE Form (`docs/Tier3_Design/intrada/_readme.md`): a short piece of strains, each a chain of
phrases in which an opening call is answered and short figures are traded between the parts, every strain closed
by a held cadence, the last the piece's own final close: the Form appends none. Plan, check, execute
(plan_execute.md): `phrase_exchange_draw` plans every phrase and departure from the genre's slice (`plan_models:`),
`phrase_exchange_spans` writes the parts left to right, and the sectional Form's chordal emitter sounds them."""
from __future__ import annotations

from pathlib import Path

from common.domain import CadenceSpec, DramaturgicArc, GeneratedSubjectPair, HarmonicGrid, ResolvedBrief, Scoring
from common.domain_register import RegisterFrame
from common.section_parts import section_parts
from composition_model.base import PlanSpans
from composition_model.phrase_exchange_draw import cached_plan
from composition_model.phrase_exchange_grid import windows_of
from composition_model.phrase_exchange_plan import ExchangePlan
from composition_model.phrase_exchange_rules import load_exchange_rules
from composition_model.phrase_exchange_spans import chordal_spans, phrase_specs, write_lines
from composition_model.phrase_exchange_trace import trace_plan
from composition_model.sectional import SectionalModel
from planner.duration_target import duration_body_bars
from rng import RngSource
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer


def _window_bars(brief: ResolvedBrief) -> int:
    rules = load_exchange_rules(brief.plan_models)
    bar = bar_length(metre=brief.metre)
    assert (bar / rules.window).denominator == 1, f"{rules.slice}: a {brief.metre} bar holds no whole number of windows"
    return int(bar / rules.window)


def _plan(brief: ResolvedBrief) -> ExchangePlan:
    target = (duration_body_bars(brief=brief, duration=brief.duration_seconds, close_span=0)
              if brief.duration_seconds is not None else None)
    return cached_plan(slice_name=brief.plan_models, seed=brief.seed, home=brief.home_key,
                       window_bars=_window_bars(brief), target_bars=target)


class PhraseExchangeModel(SectionalModel):
    name = "phrase_exchange"

    def check_brief_compatibility(self, *, brief: ResolvedBrief) -> None:
        self.body_bars(brief=brief)

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        assert brief.schedule_bars is None, f"{brief.genre}: the strains set the length; drop --bars"
        return sum(p.windows for p in _plan(brief).phrases) // _window_bars(brief)

    def body_floor(self, *, brief: ResolvedBrief) -> int:
        return self.body_bars(brief=brief)

    def final_cadence_request(self, *, brief: ResolvedBrief, scoring: Scoring) -> None:
        """No appended close: the last strain's own cadence -- the tonic held a semibreve in every part over the
        bass's 5-1 -- is the final (docs/Tier3_Design/intrada/_readme.md S3 rule 9)."""
        return None

    def plan_spine(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, body_bars: int, jitter_rng: RngSource | None,
        arc: DramaturgicArc, scoring: Scoring, metre: tuple[int, int], templates_path: Path, inversion_interval: int,
        cadence_rng: RngSource, tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        """Each phrase's key where it changes; no cadence is appended (the strains close themselves)."""
        specs = phrase_specs(plan=_plan(brief), window_bars=_window_bars(brief), lead=0)
        keys = [(s.start_bar, s.from_key) for i, s in enumerate(specs) if not i or s.from_key != specs[i - 1].from_key]
        return keys, []

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring, arc: DramaturgicArc,
        cadences: list[CadenceSpec], key_journey: list[tuple[int, str]], total_bars: int, content_rng: RngSource,
        tracer: Tracer = NULL_TRACER, register_frame: RegisterFrame | None,
    ) -> PlanSpans:
        parts, plan, rules = section_parts(scoring=scoring), _plan(brief), load_exchange_rules(brief.plan_models)
        assert not cadences, "the phrase-exchange Form appends no cadence: its last strain closes the piece"
        per_bar = _window_bars(brief)
        trace_plan(plan=plan, slice_name=rules.slice, window_bars=per_bar, tracer=tracer)
        specs = phrase_specs(plan=plan, window_bars=per_bar, lead=parts.lead)
        assert sum(s.bars for s in specs) == total_bars, f"the phrases tile {sum(s.bars for s in specs)} of {total_bars} bars"
        windows = windows_of(phrases=plan.phrases, window=rules.window, final_major=rules.final_major)
        grid = HarmonicGrid(slots=tuple(w.slot for w in windows))
        lines = write_lines(plan=plan, rules=rules, windows=windows, scoring=scoring, parts=parts)
        spans = chordal_spans(specs=specs, lines=lines, windows=windows, foundation=parts.foundation,
                              bar=bar_length(metre=brief.metre), names=[p.kind.name for p in plan.phrases])
        return PlanSpans(entries=[], episodes=[], figurations=spans, harmonic_grid=grid)
