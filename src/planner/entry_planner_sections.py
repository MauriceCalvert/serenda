"""Per-section entry placement: exposition, development, peroration.

Splits out of entry_planner.py under the M008 size law. Each helper
appends to the shared entries list, preserving the original single-list
construction and evaluation order exactly. plan_entries (in
entry_planner_sequence) orchestrates the three in order.
"""

import logging
from fractions import Fraction

from common.constants import (
    DOMINANT_PREP_BARS_FINAL,
    DOMINANT_PREP_BARS_INTERMEDIATE,
)
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    EntrySpec,
    GeneratedSubjectPair,
    LeadSchedule,
    Scoring,
)
from planner import arc_planner
from planner.entry_planner_build import _build_entry
from planner.entry_planner_lines import _fit_and_assign, treatment_for
from planner.entry_planner_registers import _registers_for_entry
from planner.entry_planner_seam import _adjacent_context_notes
from planner.key_planner import key_at_bar

_logger: logging.Logger = logging.getLogger(__name__)


def _append_exposition_entries(
    entries: list[EntrySpec],
    entry_voice_order: list[int],
    entry_bars: int,
    key_journey: list[tuple[int, str]],
    arc: DramaturgicArc,
    scoring: Scoring,
    total_bars: int,
    pair: GeneratedSubjectPair,
) -> None:
    """Exposition: one entry per voice, back to back from bar 1."""
    for i, voice in enumerate(entry_voice_order):
        bar: int = 1 + i * entry_bars
        local_key: str = key_at_bar(key_journey=key_journey, bar=bar)
        active: list[int] = [voice] if i == 0 else sorted(entry_voice_order[:i + 1])
        register: dict[int, tuple[int, int]] = _registers_for_entry(
            voices=active, bar=bar, arc=arc, scoring=scoring, total_bars=total_bars,
        )
        cs_voice: int | None = None
        if i > 0:
            others: list[int] = [v for v in active if v != voice]
            cs_voice = others[0]
        register, octaves = _fit_and_assign(
            treatment="statement",
            pair=pair,
            key=local_key,
            register=register,
            lead_voice=voice,
            cs_voice=cs_voice,
            scoring=scoring,
            bar=bar,
        )
        entries.append(EntrySpec(
            bar=bar,
            local_key=local_key,
            lead_voice=voice,
            treatment="statement",
            register=register,
            delay=None,
            entry_bars=entry_bars,
            octaves=octaves,
        ))


def _append_development_entries(
    entries: list[EntrySpec],
    cadences: list[CadenceSpec],
    cadence_bars: set[int],
    lead_schedule: LeadSchedule,
    entry_bars: int,
    total_bars: int,
    key_journey: list[tuple[int, str]],
    arc: DramaturgicArc,
    scoring: Scoring,
    pair: GeneratedSubjectPair,
    voice_count: int,
    anacrusis: Fraction,
) -> int:
    """Development: one entry 1 bar after each intermediate cadence.

    Returns the number of development entries placed (dev_index), which
    the peroration uses to pick its lead from the schedule."""
    final_cadence: CadenceSpec = max(cadences, key=lambda c: c.bar)
    intermediate: list[CadenceSpec] = sorted(
        (c for c in cadences if c is not final_cadence), key=lambda c: c.bar,
    )
    dev_index: int = 0
    # Bars already occupied by placed entries (exposition first, then each
    # development entry as it is scheduled). The shift below must avoid these
    # as well as cadence bars, or two development entries from densely-spaced
    # intermediate cadences double-book a bar (#0091, D008).
    taken: set[int] = set()
    for e in entries:
        taken.update(range(e.bar, e.bar + e.entry_bars))
    for c in intermediate:
        bar = c.bar + 1
        # Shift earlier if the entry would land inside a cadence OR overlap an
        # already-placed entry, but never below bar 1.
        while bar >= 1 and any(
            b in cadence_bars or b in taken
            for b in range(bar, bar + entry_bars)
        ):
            bar -= 1
        if (
            bar < 1
            or bar + entry_bars - 1 > total_bars
            or any(
                b in cadence_bars or b in taken
                for b in range(bar, bar + entry_bars)
            )
        ):
            _logger.warning(
                "development entry after cadence at bar %d does not fit "
                "(no clear non-overlapping slot); skipped",
                c.bar,
            )
            continue
        lead: int = lead_schedule.lead_for(dev_index)
        local_key = key_at_bar(key_journey=key_journey, bar=bar)
        tension: float = arc_planner.tension_at(arc=arc, bar=bar)
        treatment: str = treatment_for(
            section="development",
            tension=tension,
            voice_count=voice_count,
            pair=pair,
        )
        entries.append(_build_entry(
            bar=bar,
            local_key=local_key,
            lead_voice=lead,
            treatment=treatment,
            entry_bars=entry_bars,
            pair=pair,
            arc=arc,
            scoring=scoring,
            total_bars=total_bars,
            voice_count=voice_count,
            anacrusis=anacrusis,
            context_notes=_adjacent_context_notes(
                bar=bar, entry_bars=entry_bars, cadences=cadences,
                planned_entries=entries, exposition_count=voice_count,
                pair=pair, anacrusis=anacrusis,
            ),
        ))
        taken.update(range(bar, bar + entry_bars))
        dev_index += 1
    return dev_index


def _append_peroration_entry(
    entries: list[EntrySpec],
    dev_index: int,
    cadences: list[CadenceSpec],
    cadence_bars: set[int],
    lead_schedule: LeadSchedule,
    entry_bars: int,
    total_bars: int,
    key_journey: list[tuple[int, str]],
    arc: DramaturgicArc,
    scoring: Scoring,
    pair: GeneratedSubjectPair,
    voice_count: int,
    anacrusis: Fraction,
) -> None:
    """Peroration: one entry ending DOMINANT_PREP_BARS_FINAL bars
    before the final cadence begins, leaving an episode gap the
    harmonic grid turns into the dominant preparation of the close
    (v1.2 Phase H item 4).

    #0035: a terminal PAC's dominant preparation is a reserved
    obligation, not discretionary fill (D002). The pre-#0035 fallback
    placed the peroration FLUSH against the cadence
    (final_start - entry_bars), leaving zero episode bars before the
    close, so the grid's _apply_dominant_prep found no bar and skipped
    the preparation entirely. The flush fallback is gone: a peroration
    is admitted only at a position that reserves at least
    DOMINANT_PREP_BARS_INTERMEDIATE (one bar of V pedal) before the
    cadence. When neither the full nor the minimal reservation fits,
    no peroration is placed -- the freed bars become the episode the
    grid overrides into the close's preparation, which is the point."""
    final_cadence: CadenceSpec = max(cadences, key=lambda c: c.bar)
    final_start: int = final_cadence.bar - final_cadence.bars + 1
    taken: set[int] = set()
    for e in entries:
        taken.update(range(e.bar, e.bar + e.entry_bars))
    pero_bar: int = -1
    for candidate in (
        final_start - entry_bars - DOMINANT_PREP_BARS_FINAL,
        final_start - entry_bars - DOMINANT_PREP_BARS_INTERMEDIATE,
    ):
        if candidate < 1:
            continue
        bars_used: range = range(candidate, candidate + entry_bars)
        if any(b in cadence_bars for b in bars_used):
            continue
        if any(b in taken for b in bars_used):
            continue
        pero_bar = candidate
        break
    if pero_bar < 1:
        return
    lead: int = lead_schedule.lead_for(dev_index)
    local_key: str = key_at_bar(key_journey=key_journey, bar=pero_bar)
    tension: float = arc_planner.tension_at(arc=arc, bar=pero_bar)
    treatment: str = treatment_for(
        section="peroration",
        tension=tension,
        voice_count=voice_count,
        pair=pair,
    )
    entries.append(_build_entry(
        bar=pero_bar,
        local_key=local_key,
        lead_voice=lead,
        treatment=treatment,
        entry_bars=entry_bars,
        pair=pair,
        arc=arc,
        scoring=scoring,
        total_bars=total_bars,
        voice_count=voice_count,
        anacrusis=anacrusis,
        context_notes=_adjacent_context_notes(
            bar=pero_bar, entry_bars=entry_bars, cadences=cadences,
            planned_entries=entries, exposition_count=voice_count,
            pair=pair, anacrusis=anacrusis,
        ),
    ))
