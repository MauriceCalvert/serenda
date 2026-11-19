"""Timing models: micro-shifts to note onsets (and the duration changes
that notes inegales implies).

Four additive models emit an offset in **seconds** per note --

  rubato        -- phrase-level ritardando into a cadence (cumulative)
  final_rit     -- the PIECE-FINAL ritardando: the closing bars slow markedly (#0207)
  agogic        -- a lean onto downbeats, peaks; anticipation of syncopes
  melodic_lead  -- the melody arrives fractionally before the bass
  motor         -- large reaches cost time; fast repeats rush

-- and notes inegales adjusts onset/duration directly in whole-note units.
`apply_timing` converts the second-offsets to whole notes at the working
tempo, adds the inegales deltas, and quantises onset and duration to the
MIDI-tick grid so the result is an exact Fraction-compatible value.

The andante Ornstein-Uhlenbeck stochastic-drift model is not yet built. It
is permitted, not forbidden -- the 2026-06-22 operator ruling holds A005
bounds the engraved music, not this performance pass, so a true render-time
RNG may be wired here (plan C3).

The second-offset models and the notes-inegales pass live in sibling modules
(`timing_offsets`, `timing_inegales`); they are re-exported here so callers
resolve them from `humanisation.timing` unchanged.
"""
from dataclasses import replace
from math import ceil

from common.constants import (
    HUMANISATION_MIN_DURATION_WHOLE,
    HUMANISATION_TICKS_PER_WHOLE,
)
from humanisation.analysis import NoteContext, PerfNote
from humanisation.profile import HumanisationProfile, TimingProfile
from humanisation.timing_inegales import _Inegales, _inegales
from humanisation.timing_final_rit import _final_ritardando_offsets
from humanisation.timing_offsets import (
    _agogic_offsets,
    _melodic_lead_offsets,
    _motor_offsets,
    _rubato_offsets,
    _seconds_to_whole,
)


# ---------------------------------------------------------------------------
# Combination
# ---------------------------------------------------------------------------


def _quantise(value_whole: float) -> float:
    return round(value_whole * HUMANISATION_TICKS_PER_WHOLE) / \
        HUMANISATION_TICKS_PER_WHOLE


def apply_timing(notes: list[PerfNote], contexts: list[NoteContext],
                 profile: HumanisationProfile, tempo_bpm: int,
                 intensity: float) -> list[PerfNote]:
    """Shift onsets (and, for notes inegales, durations). `intensity` in
    [0, 1] scales the whole shaping toward the mechanical original."""
    timing: TimingProfile = profile.timing
    rubato: list[float] = _rubato_offsets(contexts, tempo_bpm, timing)
    final_rit: list[float] = _final_ritardando_offsets(notes, tempo_bpm, timing)
    agogic: list[float] = _agogic_offsets(contexts, timing)
    lead: list[float] = _melodic_lead_offsets(contexts, timing)
    motor: list[float] = _motor_offsets(notes, contexts, timing)
    inegales: dict[int, _Inegales] = _inegales(notes, profile.articulation)

    result: list[PerfNote] = []
    for i, note in enumerate(notes):
        seconds: float = (
            rubato[i] + final_rit[i] + agogic[i] + lead[i] + motor[i]) * intensity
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


def space_attacks(notes: list[PerfNote], written: list[PerfNote]) -> list[PerfNote]:
    """Keep each voice's written attack order with room for one playable release.

    Chord members share one attack. Apply after chord snap and before gate calculation.
    """
    ticks_per_whole = HUMANISATION_TICKS_PER_WHOLE
    minimum = ceil(HUMANISATION_MIN_DURATION_WHOLE * ticks_per_whole)
    attacks: dict[tuple[int, float], list[int]] = {}
    for index, note in enumerate(notes):
        attacks.setdefault((note.voice, written[note.index].onset), []).append(index)
    previous: dict[int, int] = {}
    out = list(notes)
    for (voice, _), indices in sorted(attacks.items()):
        proposed = round(notes[indices[0]].onset * ticks_per_whole)
        placed = max(proposed, previous.get(voice, -minimum) + minimum)
        if placed != proposed:
            for i in indices:
                out[i] = replace(notes[i], onset=placed / ticks_per_whole)
        previous[voice] = placed
    return out
