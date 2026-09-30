"""The render-mix resolver: turn an consort + the composition into the per-voice
realisation the writer applies (render_mix spec spans 4-5).

A ``MixPlan`` is what the writer reads: per voice, its instrument articulation
mix and the spans where it LEADS (everywhere else it is DUCKed), plus the shared
duck treatment. The writer asks ``is_lead(voice, onset)`` per note and reads the
fill / velocity from the instrument (LEAD) or the duck override (DUCK), exactly
disentangled by the ownership rule (section 4.4).

Two builders:

- ``static_mix_plan`` (M1/M2) pins one lead voice for the whole piece -- today's
  ``voice 0``. It proves the instrument-mix + duck machinery while reproducing the
  hand-tuned BFO render byte-for-byte.
- ``resolve_mix_plan`` (M3) builds the lead spans from the most-recent subject
  entry per phrase (the lead timeline), with the subject-statement exemption.
  That is the structural, time-varying duck the operator asked for.

Pure: a ``MixPlan`` is a deterministic function of the consort + the plan (no
RNG -- the mix sits past the A005 engraving boundary, spec section 6).

This module is the facade for the render-mix resolver. The data types, interval
algebra, lead timeline, and dB ride live in cohesive siblings and are re-exported
here so the whole resolver surface stays importable from ``mix.resolve``.
"""
from fractions import Fraction

from common.domain import EntrySpec
from common.domain_owner_schedule import OwnerSchedule
from common.domain_plan_figuration import FigurationSpec
from mix.consort import Balance, ConsortMix
from mix.mix_resolve_intervals import _merge_intervals, _subtract_intervals
from mix.mix_resolve_carrier import carrier_timeline, owner_timeline
from mix.mix_resolve_reference import ride_runs
from mix.mix_resolve_ride import (
    _MIN_RAMP_WHOLE,
    _build_ride,
    _dedupe_increasing,
    _ramp_whole,
)
from mix.mix_resolve_timeline import (
    _voice_lead_spans,
    entry_lead_intervals,
    lead_timeline,
)
from mix.mix_resolve_types import LevelRide, MixPlan, VoicePhrasing

__all__ = [
    "LevelRide",
    "MixPlan",
    "VoicePhrasing",
    "_MIN_RAMP_WHOLE",
    "_build_ride",
    "_dedupe_increasing",
    "_merge_intervals",
    "_ramp_whole",
    "_subtract_intervals",
    "carrier_timeline",
    "owner_timeline",
    "ride_runs",
    "_voice_lead_spans",
    "entry_lead_intervals",
    "lead_timeline",
    "resolve_mix_plan",
    "static_mix_plan",
]


def static_mix_plan(
    consort_mix: ConsortMix,
    *,
    lead_voice: int,
    total: Fraction,
) -> MixPlan:
    """A MixPlan with one fixed lead voice over ``[0, total)`` -- the M1/M2
    transitional role (today's static ``voice 0`` lead). Every other voice ducks
    for the whole piece. ``consort_mix.mixes`` is voice-index-ordered, so voice
    ``i`` rides ``mixes[i]``."""
    assert total > 0, f"static_mix_plan: total must be > 0, got {total}"
    assert 0 <= lead_voice < len(consort_mix.mixes), (
        f"static_mix_plan: lead_voice {lead_voice} is not a voice in "
        f"[0, {len(consort_mix.mixes)})"
    )
    whole: tuple[tuple[Fraction, Fraction], ...] = ((Fraction(0), total),)
    voices: dict[int, VoicePhrasing] = {
        i: VoicePhrasing(
            instrument=instrument,
            lead_spans=whole if (i == lead_voice or not consort_mix.ducks[i]) else (),
        )
        for i, instrument in enumerate(consort_mix.mixes)
    }
    return MixPlan(voices=voices, duck=consort_mix.balance.duck)


def _timeline(
    *, entries: list[EntrySpec], figurations: list[FigurationSpec], owners: "OwnerSchedule | None",
    phrase_grid: list[tuple[Fraction, Fraction, bool]], bar_length: Fraction, total: Fraction, voice_count: int,
    first_part: int,
) -> list[tuple[Fraction, Fraction, int]]:
    """Who leads, from whichever record the model publishes: subject ENTRIES (the imitative model), else the
    spun Forms' OWNER SCHEDULE (S80), else the figuration spans' CARRIER roles (#0483 -- a figuration model
    publishes no entries, and reading only entries left the whole prelude line leading with voice 0), a span
    naming no lead part carried by *first_part*, the piece formation's first part. A plan
    publishing entries AND an owner schedule is refused: which record leads is not yet decided."""
    assert owners is None or not entries, (
        "the plan publishes subject entries AND an owner schedule, but the mix's lead timeline reads one record; "
        "decide which leads (nvoice_parts.md S80) before a Form plans both")
    if owners is not None:
        return owner_timeline(owners, bar_length=bar_length, total=total)
    if figurations and not entries:
        return carrier_timeline(figurations, bar_length=bar_length, total=total, voice_count=voice_count,
                                first_part=first_part)
    return lead_timeline(entries, phrase_grid, bar_length)


def resolve_mix_plan(
    consort_mix: ConsortMix,
    *,
    phrase_grid: list[tuple[Fraction, Fraction, bool]],
    entries: list[EntrySpec],
    figurations: list[FigurationSpec],
    owners: "OwnerSchedule | None",
    bar_length: Fraction,
    tempo_bpm: int,
    total: Fraction,
    first_part: int,
) -> MixPlan:
    """The M3 resolver (spec section 4): build each voice's LEAD spans from the
    lead timeline (the most-recent subject entry per phrase) plus the
    subject-statement exemption -- or, for a model that publishes figurations instead of entries,
    from the part its owner schedule names, else its spans' carrier (``mix.mix_resolve_carrier``, #0483,
    nvoice_parts.md S80; *first_part*, the piece formation's ``Formation.first_in_order()``, carries a span
    that names no lead part) -- and its dB
    level ride. The duck follows whoever
    holds the material -- the structural, time-varying balance the operator asked
    for. A voice the consort marks ``duck: false`` leads over the whole piece instead
    (section 4.2), so its ride stays flat at the lead level; the other voices' spans are
    untouched. The ride itself is a CONTRAST against the leading voice's seat, not a step
    to an authored absolute level (``mix.mix_resolve_reference``, operator ruling
    2026-09-18). Pure (deterministic past the A005 boundary, section 6)."""
    assert total > 0, f"resolve_mix_plan: total must be > 0, got {total}"
    timeline: list[tuple[Fraction, Fraction, int]] = _timeline(
        entries=entries, figurations=figurations, owners=owners, phrase_grid=phrase_grid,
        bar_length=bar_length, total=total, voice_count=len(consort_mix.mixes), first_part=first_part)
    exempt_by_voice: dict[int, tuple[tuple[Fraction, Fraction], ...]] = (
        entry_lead_intervals(entries, bar_length))
    # The union of every voice's subject statements: where ANY voice speaks the
    # subject, only the subject voice(s) lead -- a non-subject function-lead is
    # suppressed there so the subject wins the foreground (#0105, Bob's audition).
    all_exempt: tuple[tuple[Fraction, Fraction], ...] = _merge_intervals(
        [span for spans in exempt_by_voice.values() for span in spans])
    balance: Balance = consort_mix.balance
    ramp_whole: Fraction = _ramp_whole(balance.ramp_ms, tempo_bpm)
    spans_by_voice: dict[int, tuple[tuple[Fraction, Fraction], ...]] = {
        i: (_voice_lead_spans(
                voice=i, timeline=timeline, exempt=exempt_by_voice.get(i, ()),
                all_exempt=all_exempt, total=total)
            if consort_mix.ducks[i] else ((Fraction(0), total),))
        for i in range(len(consort_mix.mixes))}
    voices: dict[int, VoicePhrasing] = {
        i: VoicePhrasing(instrument=instrument, lead_spans=spans_by_voice[i])
        for i, instrument in enumerate(consort_mix.mixes)}
    runs: dict[int, list[tuple[Fraction, Fraction, float]]] = ride_runs(
        spans_by_voice, seats=consort_mix.levels, depths=consort_mix.duck_depths,
        lead_db=balance.lead.level_db, total=total)
    rides: dict[int, LevelRide] = {
        i: _build_ride(runs[i], ramp_whole=ramp_whole) for i in runs}
    return MixPlan(voices=voices, duck=balance.duck, level_rides=rides)
