"""Top-level entry sequencing: lead schedule + plan_entries orchestration.

Splits out of entry_planner.py under the M008 size law. plan_entries
validates the request, builds the lead schedule, then invokes the three
per-span placement helpers (entry_planner_spans) over a single
shared entries list before the overlap-dedup pass -- preserving the
original single-list construction and evaluation order exactly.
"""

import logging
from fractions import Fraction

from common.constants import LEAD_STRATEGY_DEFAULT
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
from planner.entry_planner_spans import (
    _append_development_entries,
    _append_exposition_entries,
    _append_peroration_entry,
    _entry_bars,
)
from rng import RngSource

_logger: logging.Logger = logging.getLogger(__name__)


def plan_lead_schedule(
    *,
    voice_count: int,
    entry_voice_order: list[int],
    strategy: str,
    rng: "RngSource | None",
) -> LeadSchedule:
    """The Form-axis lead-rotation schedule (Phase 4) for the rotating
    (development/peroration) entries.

    `round_robin` reproduces the historical fixed alternation exactly -- the
    lead cycles through `entry_voice_order` by entry index -- so a genre on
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
    entry_voice_order: list[int] | None = None,
    lead_strategy: str = LEAD_STRATEGY_DEFAULT,
    lead_rng: "RngSource | None" = None,
    schedule: DeviceSchedule | None = None,
    answer_voices: frozenset[int] = frozenset(),
    answer_runs: tuple[tuple[Fraction, int], ...] = (),
    entry_floor: int | None = None,
) -> tuple[list[EntrySpec], ExhibitionLedger]:
    """Entries for exposition, development and peroration, and the ledger with every combination
    this plan placed MARKED.

    `development` is where each development entry goes and why (`planner.development_placer`);
    `ledger` is which certified device x offset each station exhibits
    (`planner.exhibition_ledger`). Both are built once, in `imitative.build_spans`, because the
    pile's size reads the ledger and the episodes' exchanges read it after this call. `schedule`
    carries the duetto's device knobs for the realisation gate's wording (bicinium_genre.md S3);
    None for every other genre. `answer_voices` are the voices the exordium recipe states the
    answer in (keyed to the dominant), and `answer_runs` where the answer's step changes
    (counterpoint.answer_transposition.answer_step_runs). `entry_floor` is the genre's mined entry
    floor (`entry_register_load`): how low a LOWER lead may go when a development entry's seat
    fuses and is decided again for the pair (`entry_pair_yield`, #0414); None keeps its planning
    floor."""
    # Two-voice keyboard or three-voice consort (three_voice_texture.md,
    # TV-1/TV-3). The exposition, development and peroration layout below is
    # written over entry_voice_order / range(voice_count), so it carries N
    # voices; brief_resolver already pins voice_count to {2, 3}.
    assert voice_count in (2, 3), (
        f"voice_count must be 2 or 3, got {voice_count}"
    )
    if entry_voice_order is None:
        entry_voice_order = list(range(voice_count))
    if sorted(entry_voice_order) != list(range(voice_count)):
        raise ValueError(
            f"entry_voice_order {entry_voice_order} is not a permutation of "
            f"range({voice_count})"
        )

    # The lead-rotation schedule (Phase 4): which voice leads each rotating
    # (development/peroration) entry. round_robin reproduces the old fixed
    # alternation exactly; woven is seed-varied.
    lead_schedule: LeadSchedule = plan_lead_schedule(
        voice_count=voice_count,
        entry_voice_order=entry_voice_order,
        strategy=lead_strategy,
        rng=lead_rng,
    )

    entry_bars: int = _entry_bars(pair)
    assert entry_bars >= 1, f"entry_bars {entry_bars} < 1"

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
        entry_floor=entry_floor,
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
        entry_floor=entry_floor,
    )
    return _dedup_entries(entries=entries), ledger
