"""Per-span entry placement: exposition, development, peroration.

Splits out of entry_planner.py under the M008 size law. Each helper
appends to the shared entries list, preserving the original single-list
construction and evaluation order exactly. plan_entries (in
entry_planner_sequence) orchestrates the three in order.

The development no longer walks a grid. `planner.development_placer` has already decided WHERE
every entry goes and WHY (its `DevelopmentPlan.causes`), and the exhibition ledger has already
decided WHICH certified combination each station exhibits; this module realises them, marking the
ledger as it places each one (fingerprints W1/W2).
"""

import logging
import math
from dataclasses import replace
from fractions import Fraction

from common.constants import (
    DOMINANT_PREP_BARS_FINAL,
    DOMINANT_PREP_BARS_INTERMEDIATE,
)
from common.domain import (
    CadenceSpec,
    Combination,
    DevelopmentPlan,
    DeviceSchedule,
    DramaturgicArc,
    EntryCause,
    EntrySpec,
    ExhibitionLedger,
    GeneratedSubjectPair,
    LeadSchedule,
    Scoring,
)
from planner.entry_planner_build import _build_entry
from planner.entry_seat_ledger import seats_taken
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
    at the fourth in the home key (entry_planner_answer.exposition_key).

    This chain IS a pile -- entries one subject-length apart -- and it is the corpus's dominant
    one: 27 of the 29 measured imitative movements open with it (S0's entry spacing, the
    `exposition` station). The development's own pile is a separate, OPTIONAL event, which is why
    nothing here reads the exhibition ledger."""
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
            cause="exposition",
        ))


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
    reserves one prep bar before the cadence (#0035). Both the development span's
    upper bound and the peroration placement read this ONE bar, so the journey's
    tonic return and the climax can never disagree."""
    final_cadence: CadenceSpec = max(cadences, key=lambda c: c.bar)
    final_start: int = final_cadence.bar - final_cadence.bars + 1
    home_key: str = key_journey[0][1]
    tonic_return: int = max((b for b, k in key_journey if k == home_key), default=1)
    standard_slot: int = final_start - entry_bars - DOMINANT_PREP_BARS_FINAL
    latest_slot: int = final_start - entry_bars - DOMINANT_PREP_BARS_INTERMEDIATE
    return min(max(tonic_return, standard_slot), latest_slot)


def _subject_span(pair: GeneratedSubjectPair) -> Fraction:
    """One subject statement's sounding length in whole-note units. The numerator of both
    `_entry_bars` and `_entry_overhang`, so the two can never disagree about it (A007)."""
    return sum(pair.subject_durations, Fraction(0))


def _entry_bars(pair: GeneratedSubjectPair) -> int:
    """Bars one subject statement occupies (ceil of its span), with no delay term. Shared by the
    development placer, the journey reservation and plan_entries -- one definition (A007).

    This is the entry's OWNERSHIP and it stays in bars: the plan's integer partition tiles the
    piece exactly and `plan_invariants_checks.assert_coverage` requires it to. A DELAYED entry
    needs more TIME than this -- its follower starts a delay in and still owes the whole subject --
    and that surplus is `_entry_overhang`, carried on `EntrySpec.overhang` (#0500). Widening THIS
    number is not the repair and was reverted on 2026-09-20: an entry that claims a bar it does not
    fill leaves the remainder silent, which the operator refused by name."""
    return math.ceil(_subject_span(pair) / Fraction(pair.metre[0], pair.metre[1]))


def _owed_delays(combination: Combination | None) -> list[Fraction | None] | None:
    """The single certified offset the ledger owes this entry, or None when it owes none.

    The anchor grid then tries only that offset: the sweep certified THIS combination, and the
    ledger holds each exactly once, so a cleaner-sounding neighbour would be a different one."""
    if combination is None or combination.offset is None:
        return None
    return [combination.offset]


def _stamped(
    *, spec: EntrySpec, cause: str, combination: Combination | None,
) -> EntrySpec:
    """The built entry with its cause and the ledger ordinal it exhibits."""
    return replace(
        spec, cause=cause,
        combination=None if combination is None else combination.ordinal)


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
    development: DevelopmentPlan,
    ledger: ExhibitionLedger,
    schedule: DeviceSchedule | None = None,
) -> tuple[int, ExhibitionLedger]:
    """Development: one entry per CAUSE, in bar order.

    Every entry is there because the music put it there -- a key arrival to establish, a panel to
    depart from or land on, the exhibition's pile, or the imitative fabric's own trade
    (`development_placer`). The retired grid placed one every (subject + MIN_EPISODE_BARS) bars
    regardless, which is the clock Bob heard as "entries every three bars".

    Each entry is seated against the seats the piece has already sounded (`entry_seat_ledger`),
    so two entries alike in (key, treatment, lead) do not render the same bars twice.

    Returns (dev_index, ledger): how many development entries were placed -- which the peroration
    uses to pick its lead from the schedule -- and the ledger with each placement marked."""
    for dev_index, cause in enumerate(development.causes):
        cause_entry: EntryCause = cause
        treatment, combination = treatment_for(
            span="development",
            cause=cause_entry.cause,
            ledger=ledger,
            station=development.station_for(cause_entry),
            on_structural_arrival=_on_structural_arrival(
                bar=cause_entry.bar, entry_bars=entry_bars,
                key_journey=key_journey, cadence_bars=cadence_bars,
            ),
        )
        # Every bar another stamp will own. All of them are known before the first entry is
        # built: the development's own causes, the exposition's entries, the recap slot and the
        # cadences. A delayed entry may overhang into the next bar only if none claims it (#0500).
        claimed: frozenset[int] = frozenset(
            {c.bar for c in development.causes}
            | {e.bar for e in entries}
            | set(cadence_bars)
            | {_recap_bar(cadences=cadences, key_journey=key_journey, entry_bars=entry_bars)}
        )
        spec: EntrySpec = _build_entry(
            bar=cause_entry.bar,
            claimed_bars=claimed,
            local_key=key_at_bar(key_journey=key_journey, bar=cause_entry.bar),
            lead_voice=lead_schedule.lead_for(dev_index),
            treatment=treatment,
            entry_bars=entry_bars,
            pair=pair,
            arc=arc,
            scoring=scoring,
            total_bars=total_bars,
            voice_count=voice_count,
            context_notes=_adjacent_context_notes(
                bar=cause_entry.bar, entry_bars=entry_bars, cadences=cadences,
                planned_entries=entries, exposition_count=voice_count,
                pair=pair,
            ),
            schedule=schedule,
            delay_candidates=_owed_delays(combination),
            seats=seats_taken(entries=entries),
        )
        entries.append(_stamped(spec=spec, cause=cause_entry.cause, combination=combination))
        if combination is not None:
            ledger = ledger.mark(ordinal=combination.ordinal)
    return len(development.causes), ledger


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
    ledger: ExhibitionLedger,
    schedule: DeviceSchedule | None = None,
) -> ExhibitionLedger:
    """Peroration: the RECAP entry, ending DOMINANT_PREP_BARS_FINAL bars before the final cadence
    begins, leaving the episode the harmonic grid turns into the dominant preparation of the close
    (v1.2 Phase H item 4; #0035: a terminal PAC's preparation is a reserved obligation, not
    discretionary fill).

    It lands on the tonic-return bar, in the home key, never straddling a tour key into the close
    (#0167). W1's journey reservation (fingerprints_w1_form.md S4.7) keeps that slot free on every
    plan -- the last key area reserves the return statement, its link, this entry and the
    preparation -- so the two old placement fallbacks (an alternative one-bar-prep slot, and
    placing no peroration at all) are an ASSERTION now: a plan reaching either would leave the
    exhibition owing an unplaced stretto, which `device_attest` then refuses (L021)."""
    pero_bar: int = _recap_bar(
        cadences=cadences, key_journey=key_journey, entry_bars=entry_bars)
    taken: set[int] = set()
    for e in entries:
        taken.update(range(e.bar, e.bar + e.entry_bars))
    assert pero_bar >= 1 and not any(
        b in cadence_bars or b in taken
        for b in range(pero_bar, pero_bar + entry_bars)
    ), (
        f"the peroration's recap slot (bars {pero_bar}-{pero_bar + entry_bars - 1}) is taken by an "
        f"entry or by the final cadence. W1's journey reservation makes the last key area hold the "
        f"return statement, its link, the peroration and the dominant preparation -- a plan that "
        f"reaches here has a journey those bounds did not cover (key_planner_arrival_jitter)")
    treatment, combination = treatment_for(
        span="peroration",
        cause="peroration",
        ledger=ledger,
        station="peroration",
        on_structural_arrival=_on_structural_arrival(
            bar=pero_bar, entry_bars=entry_bars,
            key_journey=key_journey, cadence_bars=cadence_bars,
        ),
    )
    spec: EntrySpec = _build_entry(
        bar=pero_bar,
        # The peroration is the LAST entry, so every other stamp is already placed: `taken`
        # holds them and `cadence_bars` the close (#0500).
        claimed_bars=frozenset(taken | set(cadence_bars)),
        local_key=key_at_bar(key_journey=key_journey, bar=pero_bar),
        lead_voice=lead_schedule.lead_for(dev_index),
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
        delay_candidates=_owed_delays(combination),
        seats=seats_taken(entries=entries),
    )
    entries.append(_stamped(spec=spec, cause="peroration", combination=combination))
    return ledger if combination is None else ledger.mark(ordinal=combination.ordinal)
