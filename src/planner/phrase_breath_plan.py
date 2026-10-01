"""The phrase-breath PLAN (the BR design's S3.2 and S8): which phrase ends breathe, placed in TIME before fill 1.

His rules (2026-10-01): "after 30 seconds of continuous motion, start looking for a place to place a breath" (R-5),
"phrase ends sound like good points" (R-4), "Prefer the comma" (R-6), and, on the critique's look-ahead with a 40 s
cap, "No, keep 30 s rule" (R-8). So the WALK, over the suitable phrase ends in time order at the brief's one clock:

- `last` is the piece's start. ELIGIBLE is the first suitable phrase end whose landing lies at least
  `BREATH_AFTER_SECONDS` of motion after `last` (exact Fractions: a landing at exactly 30 s breathes).
- A comma-capable ELIGIBLE breathes. Otherwise the earliest comma-capable phrase end landing after it and within
  `COMMA_PREFERENCE_SECONDS` of it breathes instead; if none, ELIGIBLE does.
- `last` becomes the taken breath's barline, and the walk goes on. A phrase end the preference passes is never
  reconsidered. No draw, no bar modulus, no harmony moved, no look-ahead (refused).

`plan_breaths` is called once per spun piece just before fill 1 -- `device_schedule_stamps.stamp_spans` and
`prelude_arch.build_spans` -- and returns the `BreathPlan` the plan carries; it traces the `L2br` lines
(`planner.phrase_breath_trace`). Fill 1 builds its breaths at source (`planner.spun_runner_plan`, the runner's part;
`planner.phrase_breath_runner`) and fill 2 lands with them.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import fields
from functools import partial
from fractions import Fraction

from common.constants_breath import BREATH_AFTER_SECONDS, BREATH_TIER_PLAIN, COMMA_PREFERENCE_SECONDS
from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_breath import BreathSite, PhraseBreath
from common.domain_breath_plan import BreathPlan, PhraseEndVerdict
from planner.phrase_breath_one_seat import comma_seat_refusal_at
from planner.phrase_breath_suit import assess
from planner.phrase_breath_trace import breath_line, plan_line
from theory.metre import bar_length
from theory.tempo_notation import felt_beat_length
from theory.tempo_seconds import seconds_of
from tracer import Tracer

_BREATHES: str = "breathes"
_UNSUITABLE: str = "unsuitable"


def plan_breaths(*, ends: Mapping[int, frozenset[str]], figurations: Sequence[FigurationSpec],
                 harmonic_grid: HarmonicGrid, metre: tuple[int, int], tempo_bpm: int, scoring: Scoring,
                 voice_led: bool, tracer: Tracer) -> BreathPlan:
    """The piece's breath plan over its phrase *ends* (`planner.phrase_breath_ends`), traced and asserted; *scoring*
    and *voice_led* (the texture plans its runner's octaves in fill 1) seat an upper runner's comma
    (`planner.phrase_breath_one_seat`)."""
    bar_len, felt = bar_length(metre=metre), felt_beat_length(metre)
    spans = {bar: f for f in figurations for bar in range(f.start_bar, f.start_bar + f.bars)}
    refusal = partial(comma_seat_refusal_at, scoring=scoring, metre=metre, voice_led=voice_led)
    assessed = {bar: (kinds, *assess(bar=bar, kinds=kinds, spans=spans, harmonic_grid=harmonic_grid,
                                     bar_length=bar_len, felt=felt, tempo_bpm=tempo_bpm, comma_refusal=refusal))
                for bar, kinds in sorted(ends.items())}
    breaths = walk(sites=[site for _k, _c, site, _w, _n in assessed.values() if site is not None],
                   tempo_bpm=tempo_bpm)
    plan = BreathPlan(
        tempo_bpm=tempo_bpm, metre=metre, felt=felt, motion_end=max(spans) * bar_len, breaths=breaths,
        ends=tuple(PhraseEndVerdict(bar=bar, kinds=kinds, chord=chord, site=site, why=why, comma_why=comma_why,
                                    verdict=verdict_of(site=site, breaths=breaths, tempo_bpm=tempo_bpm))
                   for bar, (kinds, chord, site, why, comma_why) in assessed.items()))
    assert_placed(plan)
    tracer.trace_decision(plan_line(plan))
    for breath in plan.breaths:
        tracer.trace_decision(breath_line(breath, plan))
    return plan


def walk(*, sites: Sequence[BreathSite], tempo_bpm: int) -> tuple[PhraseBreath, ...]:
    """S3.2's walk over the suitable phrase ends: 30 s of motion, then the first eligible, a comma within 10 s after
    it preferred; the clock restarts at the taken breath's barline."""
    order = sorted(sites, key=lambda site: site.landing)
    out: list[PhraseBreath] = []
    last = Fraction(0)
    while True:
        first = next((site for site in order if _motion(site=site, last=last, tempo_bpm=tempo_bpm)
                      >= BREATH_AFTER_SECONDS), None)
        if first is None:
            return tuple(out)
        took = first if first.tier != BREATH_TIER_PLAIN else next(
            (site for site in order if site.tier != BREATH_TIER_PLAIN and first.landing < site.landing
             and seconds_of(duration=site.landing - first.landing, tempo_bpm=tempo_bpm) <= COMMA_PREFERENCE_SECONDS),
            first)
        out.append(PhraseBreath(**{f.name: getattr(took, f.name) for f in fields(BreathSite)},
                                motion=_motion(site=took, last=last, tempo_bpm=tempo_bpm),
                                preferred_over=None if took is first else (first.bar, first.seconds)))
        last = took.barline


def _motion(*, site: BreathSite, last: Fraction, tempo_bpm: int) -> Fraction:
    """The seconds of motion from *last* (the piece's start or the last breath's barline) to *site*'s landing; -1
    before *last*."""
    return seconds_of(duration=site.landing - last, tempo_bpm=tempo_bpm) if site.landing >= last else Fraction(-1)


def verdict_of(*, site: BreathSite | None, breaths: Sequence[PhraseBreath], tempo_bpm: int) -> str:
    """The walk's verdict on one phrase end: unsuitable; it breathes; it was eligible but a comma was preferred; the
    preference passed it; or it lands before 30 s of motion (the seconds it has)."""
    if site is None:
        return _UNSUITABLE
    if any(b.bar == site.bar for b in breaths):
        return _BREATHES
    comma = next((b for b in breaths if b.preferred_over is not None and b.preferred_over[0] <= site.bar < b.bar), None)
    if comma is not None:
        return (f"eligible, the comma at b{comma.bar} preferred" if comma.preferred_over[0] == site.bar
                else f"passed for the comma at b{comma.bar}")
    last = max((b.barline for b in breaths if b.barline <= site.landing), default=Fraction(0))
    motion = seconds_of(duration=site.landing - last, tempo_bpm=tempo_bpm)
    assert motion < BREATH_AFTER_SECONDS, f"b{site.bar} had {float(motion):.1f} s of motion and the walk passed it"
    return f"before {BREATH_AFTER_SECONDS} s ({float(motion):.1f} s of motion)"


def assert_placed(plan: BreathPlan) -> None:
    """The walk's result re-checked from the plan (S7.2): every breath lands at least 30 s of motion after the piece's
    start or the last breath's barline, exactly, and records that motion; a comma preferred over a phrase end names a
    plain suitable one."""
    plain = {(end.bar, end.site.seconds) for end in plan.ends
             if end.site is not None and end.site.tier == BREATH_TIER_PLAIN}
    last = Fraction(0)
    for breath in plan.breaths:
        motion = seconds_of(duration=breath.landing - last, tempo_bpm=plan.tempo_bpm)
        assert motion >= BREATH_AFTER_SECONDS and breath.motion == motion, (
            f"the breath at b{breath.bar} lands {float(motion):.3f} s of motion after the last breath's barline "
            f"(recorded {float(breath.motion):.3f} s): his rule breathes only after {BREATH_AFTER_SECONDS} s")
        assert breath.preferred_over is None or breath.preferred_over in plain, (
            f"the comma at b{breath.bar} is preferred over {breath.preferred_over}, which is no plain suitable phrase "
            f"end of the plan")
        last = breath.barline
