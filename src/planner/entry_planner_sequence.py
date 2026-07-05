"""Top-level entry sequencing: lead schedule + plan_entries orchestration.

Splits out of entry_planner.py under the M008 size law. plan_entries
validates the request, builds the lead schedule, then invokes the three
per-section placement helpers (entry_planner_sections) over a single
shared entries list before the overlap-dedup pass -- preserving the
original single-list construction and evaluation order exactly.
"""

import logging
import math
from fractions import Fraction

from common.constants import LEAD_STRATEGY_DEFAULT
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    EntrySpec,
    GeneratedSubjectPair,
    LeadSchedule,
    Scoring,
)
from planner.entry_planner_sections import (
    _append_development_entries,
    _append_exposition_entries,
    _append_peroration_entry,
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
    entry_voice_order: list[int] | None = None,
    anacrusis: Fraction = Fraction(0),
    lead_strategy: str = LEAD_STRATEGY_DEFAULT,
    lead_rng: "RngSource | None" = None,
) -> list[EntrySpec]:
    """Entries for exposition, development, and peroration.

    anacrusis: the entrance breath (v1.2 item 6); the realisation gate
    renders candidates with it so the gate judges what will sound."""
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

    subject_bars: Fraction = sum(pair.subject_durations, Fraction(0)) / (
        Fraction(pair.metre[0], pair.metre[1])
    )
    entry_bars: int = math.ceil(subject_bars)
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
    )
    dev_index: int = _append_development_entries(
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
        anacrusis=anacrusis,
    )
    _append_peroration_entry(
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
        anacrusis=anacrusis,
    )
    return _dedup_entries(entries=entries)
