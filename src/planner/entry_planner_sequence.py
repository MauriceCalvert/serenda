"""Top-level entry sequencing: lead schedule + plan_entries orchestration.

Splits out of entry_planner.py under the M008 size law. plan_entries
validates the request, builds the lead schedule, then invokes the three
per-span placement helpers (entry_planner_spans) over a single
shared entries list before the overlap-dedup pass -- preserving the
original single-list construction and evaluation order exactly.
"""

import logging
from fractions import Fraction

from common.constants import LEAD_STRATEGY_DEFAULT, LEAD_STRATEGY_LINES_LEAD, ROTATION_LEAD_STRATEGIES, WEAVE_LINE_COUNT
from common.domain import (
    CadenceSpec,
    DevelopmentPlan,
    DeviceSchedule,
    DramaturgicArc,
    EntrySpec,
    ExhibitionLedger,
    GeneratedSubjectPair,
    LeadSchedule,
    Scoring,
)
from common.imitative_parts import lead_cycle
from planner.entry_planner_spans import (
    _append_development_entries,
    _append_exposition_entries,
    _append_peroration_entry,
    _entry_bars,
    _recap_bar,
    exposition_slots,
)
from planner.entry_event_treatments import event_treatments
from planner.lead_lines_plan import lines_lead_schedule
from planner.lead_rotation_plan import rotation_schedule
from rng import RngSource

_logger: logging.Logger = logging.getLogger(__name__)


def plan_lead_schedule(
    *,
    entry_voice_order: list[int],
    strategy: str,
    rng: "RngSource | None",
) -> LeadSchedule:
    """The Form-axis lead-rotation schedule (Phase 4) for the rotating
    (development/peroration) entries.

    `round_robin` reproduces the historical fixed alternation exactly -- the
    lead cycles through `entry_voice_order` (the formation's lead cycle,
    `common.imitative_parts.lead_cycle`) by entry index -- so a genre on
    the default is byte-identical. `woven` draws a seed-varied lead order
    (A005: from the planner's rng), a permutation of the voices so every
    voice still leads its fair share but not in a fixed ascending cycle, so
    turn-taking reads as conversation rather than a metronome."""
    if strategy == "round_robin":
        return LeadSchedule(strategy=strategy, order=tuple(entry_voice_order))
    assert strategy == "woven", (
        f"unknown lead_strategy {strategy!r}; brief_resolver validates this"
    )
    assert rng is not None, (
        "the woven lead strategy is seed-varied and needs an rng (A005)"
    )
    woven: list[int] = list(entry_voice_order)
    rng.shuffle(woven)
    return LeadSchedule(strategy=strategy, order=tuple(woven))


def _dedup_entries(entries: list[EntrySpec]) -> list[EntrySpec]:
    """Sort entries by bar and drop any that still overlap (D010 detect /
    D015 do-not-abort). Overlaps are prevented at source; for valid plans
    this is a no-op (deduped == entries)."""
    entries.sort(key=lambda e: e.bar)
    deduped: list[EntrySpec] = []
    for e in entries:
        if deduped and e.bar < deduped[-1].bar + deduped[-1].entry_bars:
            _logger.warning(
                "entry at bar %d overlaps the entry at bar %d (%d bars); "
                "dropped -- this is a planning fault to fix at source",
                e.bar, deduped[-1].bar, deduped[-1].entry_bars,
            )
            continue
        deduped.append(e)
    return deduped


def plan_entries(
    key_journey: list[tuple[int, str]],
    cadences: list[CadenceSpec],
    arc: DramaturgicArc,
    pair: GeneratedSubjectPair,
    voice_count: int,
    total_bars: int,
    scoring: Scoring,
    development: DevelopmentPlan,
    ledger: ExhibitionLedger,
    lead_strategy: str = LEAD_STRATEGY_DEFAULT,
    lead_rng: "RngSource | None" = None,
    schedule: DeviceSchedule | None = None,
    answer_voices: frozenset[int] = frozenset(),
    answer_runs: tuple[tuple[Fraction, int], ...] = (),
    woven: bool = False,
    recap_bar: int | None = None,
) -> tuple[list[EntrySpec], ExhibitionLedger]:
    """Entries for exposition, development and peroration, and the ledger with every combination
    this plan placed MARKED.

    `development` is where each development entry goes and why (`planner.development_placer`);
    `ledger` is which certified device x offset each station exhibits
    (`planner.exhibition_ledger`). Both are built once, in `imitative.build_spans`, because the
    pile's size reads the ledger and the episodes' exchanges read it after this call. `schedule`
    carries the duetto's device knobs for the realisation gate's wording (duetto_genre.md S3);
    None for every other genre. `answer_voices` are the voices the exordium recipe states the
    answer in (keyed to the dominant), and `answer_runs` where the answer's step changes
    (counterpoint.answer_transposition.answer_step_runs).

    The exposition states the formation's LEAD CYCLE once, in order (`common.imitative_parts.lead_cycle`:
    its `eligible` parts in part order), and the rotating entries cycle it (nvoice_parts.md S10.6 item 124).
    `woven`: the plan is realised by the weave, whose stretto has ONE geometry (the foundation leads), so under the
    `rotation` law a stretto event's lead is fixed to the foundation at source (T1d.2a, `entry_event_treatments`); and
    no entry is granted an overhang, so a woven plan carries no `start_offset`, `overhang` or `carry` (his R5,
    docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S26: the weave lays a stretto's whole follower and its late entries
    itself)."""
    assert scoring.formation is not None, (
        "the imitative entries rotate through the formation's lead cycle (common.imitative_parts.lead_cycle), "
        "but this scoring carries no formation; score the piece from its formation binding "
        "(driver_scoring.scoring_from_formation)")
    cycle: tuple[int, ...] = lead_cycle(scoring.formation)
    # The exposition seats a complex LINE in each rotating part: two or more parts, and a line for each -- save the
    # woven four-part fugue (fugue4), whose three-line complex sounds over four parts: there the one part a statement
    # leaves without a line is the FREE part, which the weave fills as the harmony's support (weave_entry).
    free_parts: int = 1 if woven and pair.line_count == WEAVE_LINE_COUNT else 0
    assert len(cycle) >= 2 and pair.line_count + free_parts >= len(cycle), (
        f"formation {scoring.formation.name!r}: the imitative lead cycles through {len(cycle)} part(s) and the "
        f"pair carries {pair.line_count} line(s); the exposition needs two or more parts and a complex line for "
        f"each (the subject and CS1, plus CS2 for a third part), or one free part beside a woven three-line complex")
    entry_voice_order: list[int] = list(cycle)

    entry_bars: int = _entry_bars(pair)
    assert entry_bars >= 1, f"entry_bars {entry_bars} < 1"

    # The lead-rotation schedule (Phase 4): which voice leads each rotating
    # (development/peroration) entry. round_robin reproduces the old fixed
    # alternation exactly; woven is seed-varied; rotation (T1b.2) is the longest-waiting
    # law over the development's caused bars and the recap, fixed before any lead.
    stated: tuple[str, ...] = event_treatments(
        development=development, ledger=ledger, cadences=cadences, key_journey=key_journey,
        entry_bars=entry_bars, recap_bar=recap_bar) if woven and lead_strategy in ROTATION_LEAD_STRATEGIES else ()
    woven_strettos: dict[int, int] = {
        i: scoring.formation.foundation() for i, treatment in enumerate(stated) if treatment == "stretto"}
    rotating_exposition = exposition_slots(entry_voice_order=entry_voice_order, entry_bars=entry_bars)
    rotating_events: list[int] = [c.bar for c in development.causes] + [
        recap_bar if recap_bar is not None else _recap_bar(
            cadences=cadences, key_journey=key_journey, entry_bars=entry_bars)]
    lead_schedule: LeadSchedule = lines_lead_schedule(
        exposition=rotating_exposition, events=rotating_events, formation=scoring.formation, rng=lead_rng,
        fixed=woven_strettos, body_end=total_bars + 1,
    ) if lead_strategy == LEAD_STRATEGY_LINES_LEAD else rotation_schedule(
        exposition=rotating_exposition, events=rotating_events,
        formation=scoring.formation, rng=lead_rng, fixed=woven_strettos,
    ) if lead_strategy in ROTATION_LEAD_STRATEGIES else plan_lead_schedule(
        entry_voice_order=entry_voice_order,
        strategy=lead_strategy,
        rng=lead_rng,
    )

    cadence_bars: set[int] = set()
    for c in cadences:
        cadence_bars.update(range(c.bar - c.bars + 1, c.bar + 1))

    entries: list[EntrySpec] = []
    _append_exposition_entries(
        entries=entries,
        entry_voice_order=entry_voice_order,
        entry_bars=entry_bars,
        key_journey=key_journey,
        arc=arc,
        scoring=scoring,
        total_bars=total_bars,
        pair=pair,
        answer_voices=answer_voices,
        answer_runs=answer_runs,
    )
    dev_index, ledger = _append_development_entries(
        entries=entries,
        cadences=cadences,
        cadence_bars=cadence_bars,
        lead_schedule=lead_schedule,
        entry_bars=entry_bars,
        total_bars=total_bars,
        key_journey=key_journey,
        arc=arc,
        scoring=scoring,
        pair=pair,
        voice_count=voice_count,
        development=development,
        ledger=ledger,
        schedule=schedule,
        woven=woven,
        recap_bar=recap_bar,
    )
    ledger = _append_peroration_entry(
        entries=entries,
        dev_index=dev_index,
        cadences=cadences,
        cadence_bars=cadence_bars,
        lead_schedule=lead_schedule,
        entry_bars=entry_bars,
        total_bars=total_bars,
        key_journey=key_journey,
        arc=arc,
        scoring=scoring,
        pair=pair,
        voice_count=voice_count,
        ledger=ledger,
        schedule=schedule,
        woven=woven,
        recap_bar=recap_bar,
    )
    assert not stated or tuple(e.treatment for e in entries[len(entry_voice_order):]) == stated, (
        f"the treatments stated before the leads {stated} disagree with those planned "
        f"{[e.treatment for e in entries[len(entry_voice_order):]]}: entry_event_treatments must replay "
        f"entry_planner_spans' walk exactly (T1d.2a)")
    return _dedup_entries(entries=entries), ledger
