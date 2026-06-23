"""Timing models: micro-shifts to note onsets (and the duration changes
that notes inégales implies).

Four additive models emit an offset in **seconds** per note —

  rubato        — phrase-level ritardando into a cadence (cumulative)
  agogic        — a lean onto downbeats, peaks; anticipation of syncopes
  melodic_lead  — the melody arrives fractionally before the bass
  motor         — large reaches cost time; fast repeats rush

— and notes inégales adjusts onset/duration directly in whole-note units.
`apply_timing` converts the second-offsets to whole notes at the working
tempo, adds the inégales deltas, and quantises onset and duration to the
MIDI-tick grid so the result is an exact Fraction-compatible value.

The andante Ornstein-Uhlenbeck stochastic-drift model is not yet built. It
is permitted, not forbidden — the 2026-06-22 operator ruling holds A005
bounds the engraved music, not this performance pass, so a true render-time
RNG may be wired here (plan C3).
"""
import math
from dataclasses import dataclass, replace

from common.constants import (
    HUMANISATION_AGOGIC_MELODIC_EMPHASIS_MS,
    HUMANISATION_CONSECUTIVE_EPSILON_WHOLE,
    HUMANISATION_FAST_LEAD_FACTOR,
    HUMANISATION_FAST_SUBDIVISION,
    HUMANISATION_INEGALES_MAX_RATIO,
    HUMANISATION_INEGALES_MIN_RATIO,
    HUMANISATION_MIN_DURATION_WHOLE,
    HUMANISATION_MOTOR_OCTAVE_SEMITONES,
    HUMANISATION_MOTOR_REPEAT_RUSH_MS,
    HUMANISATION_MOTOR_TWO_OCTAVE_EXTRA_MS,
    HUMANISATION_MOTOR_TWO_OCTAVE_SEMITONES,
    HUMANISATION_PHRASE_PEAK_BAND,
    HUMANISATION_PHRASE_START_BAND,
    HUMANISATION_PHRASE_START_EXTRA_LEAD_MS,
    HUMANISATION_SECONDS_PER_WHOLE_NUMERATOR,
    HUMANISATION_STEP_SEMITONES,
    HUMANISATION_TICKS_PER_WHOLE,
)
from humanisation.analysis import (
    FlagContribution,
    NoteContext,
    PerfNote,
    sum_flag_contributions,
)
from humanisation.profile import (
    ArticulationProfile,
    HumanisationProfile,
    TimingProfile,
)

_MS_PER_SECOND: float = 1000.0


def _seconds_to_whole(seconds: float, tempo_bpm: int) -> float:
    return seconds * tempo_bpm / HUMANISATION_SECONDS_PER_WHOLE_NUMERATOR


# ---------------------------------------------------------------------------
# Rubato
# ---------------------------------------------------------------------------


def _tempo_multiplier(position: float, profile: TimingProfile) -> float:
    """A phrase tempo ARCH: ease forward to a peak of motion near
    rubato_peak_position, then relax to a ritardando (max_decel) by the
    phrase end. This is the breath that makes a phrase sound shaped rather
    than metronomic — the warmth a flat tempo lacks.

    The early-acceleration arm was previously dropped (its cumulative effect
    eats into the ritardando), but a flat tempo reads as plodding; the arch is
    re-introduced as a *gentle* push (rubato_max_accel just above 1) so the
    phrase leans in and the cadential relaxation still dominates the tail. The
    per-phrase cumulative resets each phrase (`_rubato_offsets`), so the slight
    net stretch never drifts across phrases."""
    peak: float = profile.rubato_peak_position
    if position <= peak:
        t: float = position / peak if peak > 0.0 else 1.0
        return 1.0 + (profile.rubato_max_accel - 1.0) * math.sin(t * math.pi / 2)
    t = (position - peak) / max(1.0 - peak, 1e-9)
    return (
        profile.rubato_max_accel
        + (profile.rubato_max_decel - profile.rubato_max_accel)
        * math.sin(t * math.pi / 2)
    )


def _rubato_offsets(contexts: list[NoteContext], tempo_bpm: int,
                    profile: TimingProfile) -> list[float]:
    seconds_per_beat: float = 60.0 / tempo_bpm
    by_phrase: dict[int, list[int]] = {}
    for i, ctx in enumerate(contexts):
        by_phrase.setdefault(ctx.phrase.phrase_id, []).append(i)

    offsets: list[float] = [0.0] * len(contexts)
    for indices in by_phrase.values():
        indices.sort()
        cumulative: float = 0.0
        prev_position: float = 0.0
        for order, idx in enumerate(indices):
            position: float = contexts[idx].phrase.position_in_phrase
            if order > 0:
                base_time: float = (position - prev_position) * seconds_per_beat
                multiplier: float = _tempo_multiplier(position, profile)
                cumulative += base_time / multiplier - base_time
            offsets[idx] = cumulative
            prev_position = position
    return offsets


# ---------------------------------------------------------------------------
# Agogic, melodic lead, motor
# ---------------------------------------------------------------------------


def _agogic_rules(profile: TimingProfile) -> tuple[FlagContribution, ...]:
    """The agogic lean as declarative additive contributions (ms): a delay
    onto downbeats and phrase peaks, an anticipation of syncopes (negative),
    and a lean onto melodic peaks/leaps. Same order as the former if-chain;
    addition is order-independent."""
    return (
        FlagContribution(
            applies=lambda ctx: ctx.metric.is_downbeat,
            amount=profile.agogic_downbeat_ms),
        FlagContribution(
            applies=lambda ctx: abs(ctx.phrase.distance_to_peak)
            < HUMANISATION_PHRASE_PEAK_BAND,
            amount=profile.agogic_peak_ms),
        FlagContribution(
            applies=lambda ctx: ctx.metric.is_syncopation,
            amount=profile.agogic_syncopation_ms),
        FlagContribution(
            applies=lambda ctx: ctx.melodic.is_peak or ctx.melodic.is_leap,
            amount=HUMANISATION_AGOGIC_MELODIC_EMPHASIS_MS),
    )


def _agogic_offsets(contexts: list[NoteContext],
                    profile: TimingProfile) -> list[float]:
    rules: tuple[FlagContribution, ...] = _agogic_rules(profile)
    return [
        sum_flag_contributions(ctx=ctx, rules=rules) / _MS_PER_SECOND
        for ctx in contexts
    ]


def _melodic_lead_offsets(contexts: list[NoteContext],
                          profile: TimingProfile) -> list[float]:
    offsets: list[float] = []
    for ctx in contexts:
        ms: float = profile.melodic_lead_ms
        if ctx.phrase.position_in_phrase < HUMANISATION_PHRASE_START_BAND:
            ms += HUMANISATION_PHRASE_START_EXTRA_LEAD_MS
        if ctx.metric.beat_subdivision >= HUMANISATION_FAST_SUBDIVISION:
            ms *= HUMANISATION_FAST_LEAD_FACTOR
        # The melody arrives a touch early; the accompaniment stays put.
        # (Andante also pushed the accompaniment late, which doubled the
        # separation into an audible flam on every simultaneity.)
        signed: float = -ms if ctx.voice.is_melody else 0.0
        offsets.append(signed / _MS_PER_SECOND)
    return offsets


def _motor_offsets(notes: list[PerfNote], contexts: list[NoteContext],
                   profile: TimingProfile) -> list[float]:
    prev_pitch: dict[int, int] = {}
    offsets: list[float] = [0.0] * len(notes)
    # Walk per voice in time order so "previous pitch" is the real predecessor.
    order: list[int] = sorted(
        range(len(notes)), key=lambda i: (notes[i].voice, notes[i].onset))
    for i in order:
        note: PerfNote = notes[i]
        ms: float = 0.0
        previous: int | None = prev_pitch.get(note.voice)
        if previous is not None:
            interval: int = abs(note.pitch - previous)
            if interval > HUMANISATION_MOTOR_OCTAVE_SEMITONES:
                ms += profile.motor_interval_coef * (
                    interval - HUMANISATION_MOTOR_OCTAVE_SEMITONES)
            if interval > HUMANISATION_MOTOR_TWO_OCTAVE_SEMITONES:
                ms += HUMANISATION_MOTOR_TWO_OCTAVE_EXTRA_MS
            if interval == 0 and contexts[i].metric.beat_subdivision >= \
                    HUMANISATION_FAST_SUBDIVISION:
                ms -= HUMANISATION_MOTOR_REPEAT_RUSH_MS
        prev_pitch[note.voice] = note.pitch
        offsets[i] = ms / _MS_PER_SECOND
    return offsets


# ---------------------------------------------------------------------------
# Notes inégales (whole-note units, not seconds)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _Inegales:
    onset_delta: float
    duration_delta: float


def _is_stepwise(a: int, b: int) -> bool:
    return abs(a - b) <= HUMANISATION_STEP_SEMITONES


def _inegales(notes: list[PerfNote],
              profile: ArticulationProfile) -> dict[int, _Inegales]:
    ratio: float = profile.notes_inegales_ratio
    if ratio <= HUMANISATION_INEGALES_MIN_RATIO or \
            ratio > HUMANISATION_INEGALES_MAX_RATIO:
        return {}
    threshold: float = profile.notes_inegales_threshold
    long_fraction: float = ratio / (ratio + 1.0)
    short_fraction: float = 1.0 / (ratio + 1.0)

    by_voice: dict[int, list[PerfNote]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)

    out: dict[int, _Inegales] = {}
    for voice_notes in by_voice.values():
        voice_notes.sort(key=lambda n: n.onset)
        for j in range(len(voice_notes) - 1):
            first: PerfNote = voice_notes[j]
            second: PerfNote = voice_notes[j + 1]
            if first.duration > threshold or second.duration > threshold:
                continue
            gap: float = abs(first.onset + first.duration - second.onset)
            if gap > HUMANISATION_CONSECUTIVE_EPSILON_WHOLE:
                continue
            if not _is_stepwise(first.pitch, second.pitch):
                continue
            if abs(first.duration - second.duration) > \
                    HUMANISATION_CONSECUTIVE_EPSILON_WHOLE:
                continue
            total: float = first.duration + second.duration
            new_first: float = total * long_fraction
            new_second: float = total * short_fraction
            out[first.index] = _Inegales(
                onset_delta=0.0, duration_delta=new_first - first.duration)
            out[second.index] = _Inegales(
                onset_delta=new_first - first.duration,
                duration_delta=new_second - second.duration)
    return out


# ---------------------------------------------------------------------------
# Combination
# ---------------------------------------------------------------------------


def _quantise(value_whole: float) -> float:
    return round(value_whole * HUMANISATION_TICKS_PER_WHOLE) / \
        HUMANISATION_TICKS_PER_WHOLE


def apply_timing(notes: list[PerfNote], contexts: list[NoteContext],
                 profile: HumanisationProfile, tempo_bpm: int,
                 intensity: float) -> list[PerfNote]:
    """Shift onsets (and, for notes inégales, durations). `intensity` in
    [0, 1] scales the whole shaping toward the mechanical original."""
    timing: TimingProfile = profile.timing
    rubato: list[float] = _rubato_offsets(contexts, tempo_bpm, timing)
    agogic: list[float] = _agogic_offsets(contexts, timing)
    lead: list[float] = _melodic_lead_offsets(contexts, timing)
    motor: list[float] = _motor_offsets(notes, contexts, timing)
    inegales: dict[int, _Inegales] = _inegales(notes, profile.articulation)

    result: list[PerfNote] = []
    for i, note in enumerate(notes):
        seconds: float = (rubato[i] + agogic[i] + lead[i] + motor[i]) * intensity
        whole: float = _seconds_to_whole(seconds, tempo_bpm)
        adj: _Inegales = inegales.get(i, _Inegales(0.0, 0.0))
        onset_delta: float = whole + adj.onset_delta * intensity
        duration_delta: float = adj.duration_delta * intensity
        new_onset: float = max(0.0, _quantise(note.onset + onset_delta))
        new_duration: float = max(
            HUMANISATION_MIN_DURATION_WHOLE,
            _quantise(note.duration + duration_delta))
        result.append(replace(note, onset=new_onset, duration=new_duration))
    return result
