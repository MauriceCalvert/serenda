"""Per-span entry placement: exposition, development, peroration.

Splits out of entry_planner.py under the M008 size law. Each helper
appends to the shared entries list, preserving the original single-list
construction and evaluation order exactly. plan_entries (in
entry_planner_sequence) orchestrates the three in order.
"""

import logging
import math
from fractions import Fraction

from common.constants import (
    DOMINANT_PREP_BARS_FINAL,
    DOMINANT_PREP_BARS_INTERMEDIATE,
    MIN_EPISODE_BARS,
)
from common.domain import (
    CadenceSpec,
    DeviceSchedule,
    DramaturgicArc,
    EntrySpec,
    GeneratedSubjectPair,
    LeadSchedule,
    Scoring,
)
from planner import arc_planner
from planner.entry_planner_build import _build_entry
from planner.entry_planner_lines import _fit_and_assign
from planner.entry_planner_treatment import treatment_for
from planner.entry_planner_registers import _registers_for_entry
from planner.entry_planner_seam import _adjacent_context_notes
from planner.entry_planner_answer import exposition_key
from planner.key_planner import key_at_bar

_logger: logging.Logger = logging.getLogger(__name__)


def _on_structural_arrival(
    *, bar: int, entry_bars: int,
    key_journey: list[tuple[int, str]], cadence_bars: set[int],
) -> bool:
    """Whether an entry spanning [bar, bar+entry_bars) covers a STRUCTURAL ARRIVAL
    -- a key-area start or a cadence bar. This is BROADER than the checker's
    rooting-arrival set (checker.piece_checker_harmony._arrival_onsets = piece
    start + cadences only; a bare key change is not a rooted-arrival, corpus
    revision 2026-08-22): a modulation onset need not plant the root in the bass,
    but a stretto (subject in both voices, no independent bass) is still
    contrapuntally unwelcome exactly at a key seam, so it must not be proposed
    there (entry_planner_treatment.treatment_for). The harmonic grid is planned AFTER
    entries, so the arrival's chord root is unknown here -- the bar is the signal."""
    key_starts: set[int] = {b for b, _ in key_journey}
    return any(
        b in key_starts or b in cadence_bars
        for b in range(bar, bar + entry_bars)
    )


def _append_exposition_entries(
    entries: list[EntrySpec],
    entry_voice_order: list[int],
    entry_bars: int,
    key_journey: list[tuple[int, str]],
    arc: DramaturgicArc,
    scoring: Scoring,
    total_bars: int,
    pair: GeneratedSubjectPair,
    answer_voices: frozenset[int],
    answer_runs: tuple[tuple[Fraction, int], ...],
) -> None:
    """Exposition: one entry per voice, back to back from bar 1. An entry whose voice the exordium
    recipe gives the ANSWER, when the answer transposes (real or tonal), is keyed to the dominant:
    the answer sounds there, its accidentals included (#0436; Bach's answers are exact
    transpositions), so its bar's harmony is planned in the dominant, a tonal answer's runs answered
    at the fourth in the home key (entry_planner_answer.exposition_key)."""
    for i, voice in enumerate(entry_voice_order):
        bar: int = 1 + i * entry_bars
        local_key, key_windows = exposition_key(
            home=key_at_bar(key_journey=key_journey, bar=bar), index=i, voice=voice,
            answer_type=pair.answer_type, answer_voices=answer_voices, answer_runs=answer_runs)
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
            key_windows=key_windows,
        ))


# The connective episode between two development re-entries (bars). A real
# invention re-enters the subject roughly every (subject + a short episode) --
# BWV 775/780 run ~1 entry per 3 bars -- so the gap is short: episodes are
# connective tissue, not the 6-9 bar voids the old per-cadence rule left (and which
# no fill can develop). It equals MIN_EPISODE_BARS -- the tightest renderable gap
# (a shorter one is < 2 knots and cannot be built) -- so the grid is as dense as
# the renderer allows.
DEVELOPMENT_EPISODE_GAP_BARS: int = MIN_EPISODE_BARS


def _recap_bar(
    cadences: list[CadenceSpec],
    key_journey: list[tuple[int, str]],
    entry_bars: int,
) -> int:
    """The bar the climactic peroration lands on -- the RECAP.

    It is the tonic RETURN (the last home-key arrival), so the final statement
    sounds fully in the home key and never straddles the last tour key into the
    close (the #0167 straddle: a Dm stretto over a C grid clangs). But it is never
    earlier than the standard pre-cadential slot (a home key that returns early
    still earns its full dominant preparation) nor later than the slot that still
    reserves one prep bar before the cadence (#0035). Both the development density
    grid (its upper bound) and the peroration placement read this ONE bar, so the
    journey's tonic return and the climax can never disagree -- the arrival jitter
    can no longer strand the peroration a bar inside a tour key."""
    final_cadence: CadenceSpec = max(cadences, key=lambda c: c.bar)
    final_start: int = final_cadence.bar - final_cadence.bars + 1
    home_key: str = key_journey[0][1]
    tonic_return: int = max((b for b, k in key_journey if k == home_key), default=1)
    standard_slot: int = final_start - entry_bars - DOMINANT_PREP_BARS_FINAL
    latest_slot: int = final_start - entry_bars - DOMINANT_PREP_BARS_INTERMEDIATE
    return min(max(tonic_return, standard_slot), latest_slot)


def _entry_bars(pair: GeneratedSubjectPair) -> int:
    """Bars one subject statement occupies (ceil of its span). Shared by the entry
    grid, the journey alignment and plan_entries -- one definition (A007)."""
    subject_bars: Fraction = sum(pair.subject_durations, Fraction(0)) / (
        Fraction(pair.metre[0], pair.metre[1])
    )
    return math.ceil(subject_bars)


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
    schedule: DeviceSchedule | None = None,
) -> int:
    """Development: the subject RE-ENTERS on a density grid across the whole
    development span -- one statement every (entry_bars +
    DEVELOPMENT_EPISODE_GAP_BARS) bars, keyed by the journey, so it travels the
    tour keys under a device arc (prime, inversion ~1/3, stretto near the climax).
    Grounded in the Bach two-part inventions (BWV 775/780: ~1 entry per 3 bars,
    ~30% inverted).

    Entries are NO LONGER hung off intermediate cadences: continuous_flow removes
    those, and a real invention re-enters far more densely than its cadences allow
    (the old per-cadence rule left 3 entries in 32 bars over 7-bar static-tonic
    episodes -- the noodling root). The peroration + its dominant preparation are
    reserved before the final cadence, so the grid stops short of them.

    Returns the number of development entries placed (dev_index), which the
    peroration uses to pick its lead from the schedule."""
    # The peroration lands on the recap bar (the tonic return); the grid stops
    # before it so the climactic entry + its dominant-prep episode are not
    # overwritten, and the last tour-key entries stay clear of the home key.
    peroration_bar: int = _recap_bar(
        cadences=cadences, key_journey=key_journey, entry_bars=entry_bars,
    )
    dev_start: int = 1 + voice_count * entry_bars
    period: int = entry_bars + DEVELOPMENT_EPISODE_GAP_BARS

    taken: set[int] = set()
    for e in entries:
        taken.update(range(e.bar, e.bar + e.entry_bars))

    dev_index: int = 0
    bar: int = dev_start
    while bar + entry_bars <= peroration_bar:
        # Never strand a sub-2-bar gap before the peroration: a 1-bar leftover is
        # an unrenderable episode (< MIN_EPISODE_BARS knots), so abut the peroration
        # (gap 0) instead -- the gap BEFORE this entry absorbs the extra bar.
        if 0 < peroration_bar - (bar + entry_bars) < MIN_EPISODE_BARS:
            bar = peroration_bar - entry_bars
        bars_used: range = range(bar, bar + entry_bars)
        # A slot colliding with the reserved final cadence or a placed entry:
        # nudge forward a bar and retry rather than drop the re-entry.
        if any(b in cadence_bars or b in taken for b in bars_used):
            bar += 1
            continue
        lead: int = lead_schedule.lead_for(dev_index)
        local_key: str = key_at_bar(key_journey=key_journey, bar=bar)
        tension: float = arc_planner.tension_at(arc=arc, bar=bar)
        treatment: str = treatment_for(
            span="development",
            tension=tension,
            voice_count=voice_count,
            pair=pair,
            dev_index=dev_index,
            on_structural_arrival=_on_structural_arrival(
                bar=bar, entry_bars=entry_bars,
                key_journey=key_journey, cadence_bars=cadence_bars,
            ),
            schedule=schedule,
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
            context_notes=_adjacent_context_notes(
                bar=bar, entry_bars=entry_bars, cadences=cadences,
                planned_entries=entries, exposition_count=voice_count,
                pair=pair,
            ),
            schedule=schedule,
        ))
        taken.update(bars_used)
        dev_index += 1
        if bar + entry_bars >= peroration_bar:
            break  # abutted the peroration; no room for another re-entry
        bar += period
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
    schedule: DeviceSchedule | None = None,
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
    # The peroration is the RECAP: it lands on the tonic-return bar (home key), the
    # same bar the density grid reserved, so it sounds fully in the home key and
    # never straddles a tour key into the close (#0167). Both _recap_bar and the
    # one-bar-prep fallback reserve >= 1 prep bar (#0035); when the recap slot is
    # taken (a cadence there) the fallback still keeps the peroration off the close.
    # When neither is free, no peroration is placed and the freed bars become the
    # dominant-prep episode.
    pero_bar: int = -1
    for candidate in (
        _recap_bar(cadences=cadences, key_journey=key_journey, entry_bars=entry_bars),
        final_start - entry_bars - DOMINANT_PREP_BARS_INTERMEDIATE,
    ):
        if candidate < 1:
            continue
        bars_used: range = range(candidate, candidate + entry_bars)
        if any(b in cadence_bars or b in taken for b in bars_used):
            continue
        pero_bar = candidate
        break
    if pero_bar < 1:
        return
    lead: int = lead_schedule.lead_for(dev_index)
    local_key: str = key_at_bar(key_journey=key_journey, bar=pero_bar)
    tension: float = arc_planner.tension_at(arc=arc, bar=pero_bar)
    treatment: str = treatment_for(
        span="peroration",
        tension=tension,
        voice_count=voice_count,
        pair=pair,
        on_structural_arrival=_on_structural_arrival(
            bar=pero_bar, entry_bars=entry_bars,
            key_journey=key_journey, cadence_bars=cadence_bars,
        ),
        schedule=schedule,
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
        context_notes=_adjacent_context_notes(
            bar=pero_bar, entry_bars=entry_bars, cadences=cadences,
            planned_entries=entries, exposition_count=voice_count,
            pair=pair,
        ),
        schedule=schedule,
    ))
