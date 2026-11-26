"""EXECUTE a phrase-exchange plan and hand it to the chordal emitter (`docs/Tier3_Design/intrada/_readme.md` S6): the
windows written left to right into one score (`phrase_exchange_window`), the `pause` departure's general rest cut in
at its phrase's end, then one `FigurationSpec` per phrase whose `ChordalPlan` holds the notes attacked inside it --
the same plan type `realize_chordal` emits for every sectional Form."""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.constants import FIGURE_FAMILY_CHORDAL
from common.domain import FigurationSpec, Scoring
from common.domain_chordal import ChordalPlan, ChordalStrike
from common.section_parts import SectionParts
from composition_model.phrase_exchange_grid import Window
from composition_model.phrase_exchange_plan import ExchangePlan
from composition_model.phrase_exchange_records import ExchangeRules
from composition_model.phrase_exchange_score import Note, new_score
from composition_model.phrase_exchange_window import write_window


def phrase_specs(*, plan: ExchangePlan, window_bars: int, lead: int) -> list[FigurationSpec]:
    """One span per phrase: its bars, key and one root a bar (the bar's first window), no notes yet."""
    specs, bar = [], 1
    for p in plan.phrases:
        bars = p.windows // window_bars
        specs.append(FigurationSpec(start_bar=bar, bars=bars, from_key=p.key, progression=p.degrees[::window_bars],
                                    lead_part=lead, figure_family=FIGURE_FAMILY_CHORDAL))
        bar += bars
    return specs


def write_lines(*, plan: ExchangePlan, rules: ExchangeRules, windows: tuple[Window, ...], scoring: Scoring,
                parts: SectionParts) -> dict[int, tuple[Note, ...]]:
    score = new_score(scoring=scoring, parts=parts)
    requested = {role for w in windows for role in (w.row.carrier, w.row.third) if role}
    assert requested <= score.roles.keys(), f"{rules.slice}: scoring lacks phrase roles {sorted(requested - score.roles.keys())}"
    for index, w in enumerate(windows):
        nxt = windows[index + 1] if index + 1 < len(windows) else None
        if index and windows[index - 1].phrase != w.phrase:
            for part in scoring.assignments:  # a phrase is a span: nothing ties into it (R016)
                score.silence(part)
        write_window(score, w, nxt, rules)
        rest = plan.phrases[w.phrase].rest_after
        if rest and (nxt is None or nxt.phrase != w.phrase):
            score.cut(at=w.end - rest * rules.unit)
    return score.frozen()


def chordal_spans(*, specs: list[FigurationSpec], lines: dict[int, tuple[Note, ...]], windows: tuple[Window, ...],
                  foundation: int, bar: Fraction, names: list[str]) -> list[FigurationSpec]:
    starts = {w.start for w in windows}
    out: list[FigurationSpec] = []
    for spec, name in zip(specs, names, strict=True):
        lo, hi = (spec.start_bar - 1) * bar, (spec.start_bar - 1 + spec.bars) * bar
        own = {p: tuple(n for n in line if lo <= n[0] < hi) for p, line in lines.items()}
        own = {p: line for p, line in own.items() if line}
        assert own.get(foundation), f"the {name} at bar {spec.start_bar} gives the foundation no note to strike"
        strikes = tuple(ChordalStrike(onset=o, duration=d, bass=m, opens_slot=o in starts) for o, d, m in own[foundation])
        plan = ChordalPlan(witness=name, strikes=strikes, lines=own, suspensions=(), cost=0, tried=0, fallbacks=())
        out.append(replace(spec, chordal=plan))
    return out
