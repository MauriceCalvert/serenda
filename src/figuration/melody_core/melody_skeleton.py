"""Tonal plane + register frame for the melody core (stage 1).

This module owns the melody core's per-span register CONTEXT (``MelodyFrame``)
and its TONAL-plane GOAL SKELETON (``goal_skeleton`` -> ``GoalNote``): the
structural chord-tone pitches the line must reach across the phrase arch, rising
to the seed-drawn peak near ``peak_fraction`` and settling to the cadence.

The arch is computed from the budget, never tabled (D005); the register
primitives (the per-bar key frame, the voice base position, the arch offset, the
nearest chord tone) are the figuration family's, reused unchanged (A007). The
frame is built ONCE here and shared with the fill stage so neither recomputes it.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.constants import (
    FIGURATION_LOWER_TARGET_MIDI,
    GAIT_MELODY_TARGET_MIDI,
)
from common.domain import (
    FigurationSpec,
    GaitVariant,
    HarmonicGrid,
    HarmonicSlot,
    Scoring,
)
from figuration._skeleton import key_pos_midi, voice_base_pos
from figuration.gait_renderer import (
    _MELODY_MAX_OFFSET,
    _arch_offset,
    _nearest_chord_tone,
)
from planner.harmonic_planner import slot_at

# A development span (the binary's second half) transposes its WHOLE arch up to
# the dominant (a fifth = four diatonic steps), so the entire phrase -- head and
# continuation -- is restated transposed, not just its opening bar (the operator
# heard the bar-0-only version as "doesn't transpose": the head moved but the
# rest reconverged on the first half). A uniform shift is a literal, predictable
# transposition that reads cleanly for every head (stage 2, decision C1).
_DEV_TRANSPOSE: int = 4


@dataclass(frozen=True)
class MelodyFrame:
    """The per-span register + metre context the core computes once and the
    skeleton/fill stages read (A007). Each bar is diatonic to ITS grid slot's
    local key (the grid is the harmonic authority), so a cadence's dominant prep
    re-keys the span's final bar(s) and the melody follows."""

    start_bar:  int
    bar_length: Fraction
    metre:      tuple[int, int]
    local_keys: tuple[str, ...]   # per-bar local key
    mel_base:   tuple[int, ...]   # per-bar melody diatonic base position
    bass_base:  tuple[int, ...]   # per-bar bass diatonic base position
    mel_low:    int               # melody instrument sounding-low MIDI
    mel_high:   int               # melody instrument sounding-high MIDI


@dataclass(frozen=True)
class GoalNote:
    """One structural goal the line must reach: a chord tone as a diatonic
    position in its bar's local key, plus the resolved MIDI pitch so a later bar
    can aim at it across a key seam."""

    bar:  int   # 0-based bar index within the span
    pos:  int   # diatonic position in that bar's local key
    midi: int   # resolved MIDI pitch


def build_frame(
    *,
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
) -> MelodyFrame:
    """The per-bar register frame for one span (the gait renderer's per-bar
    setup, reused): each bar keyed off its grid slot, the melody and bass base
    positions placed against their register targets."""
    mel_voice: int = spec.lead_voice
    mel_inst = scoring.assignments[mel_voice]
    bass_inst = scoring.assignments[1 - mel_voice]
    local_keys: list[str] = []
    mel_base: list[int] = []
    bass_base: list[int] = []
    for i in range(spec.bars):
        bar_start: Fraction = (spec.start_bar - 1 + i) * bar_length
        slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
        lk: str = slot.local_key
        local_keys.append(lk)
        mel_base.append(voice_base_pos(
            slot=slot, frame_key=lk, target_midi=GAIT_MELODY_TARGET_MIDI,
            max_offset=_MELODY_MAX_OFFSET,
            inst_low=mel_inst.sounding_low, inst_high=mel_inst.sounding_high,
        ))
        bass_base.append(voice_base_pos(
            slot=slot, frame_key=lk, target_midi=FIGURATION_LOWER_TARGET_MIDI,
            max_offset=0,
            inst_low=bass_inst.sounding_low, inst_high=bass_inst.sounding_high,
        ))
    return MelodyFrame(
        start_bar=spec.start_bar, bar_length=bar_length, metre=metre,
        local_keys=tuple(local_keys), mel_base=tuple(mel_base),
        bass_base=tuple(bass_base),
        mel_low=mel_inst.sounding_low, mel_high=mel_inst.sounding_high,
    )


def goal_skeleton(
    *,
    grid: HarmonicGrid,
    span: FigurationSpec,
    variant: GaitVariant,
    bl: Fraction,
    frame: MelodyFrame,
) -> list[GoalNote]:
    """The tonal-plane goals: one chord-tone anchor per bar on the seed-drawn
    arch (rising to the peak near ``peak_fraction``, settling to the cadence bar).
    The peak bar and the final (cadential) bar are the structural destinations the
    fill travels between; the interiors are turning points. ``grid``/``bl`` are
    reserved for the stage-2 per-phrase cadential goal read from the grid.

    A development span (``span.melody_develops``, the binary's second half) shifts
    its WHOLE arch up to the dominant, so the entire phrase is restated transposed
    rather than verbatim (stage 2)."""
    n: int = span.bars
    transpose: int = _DEV_TRANSPOSE if span.melody_develops else 0
    goals: list[GoalNote] = []
    for i in range(n):
        pos_midi = key_pos_midi(frame.local_keys[i])
        off: int = transpose + _arch_offset(
            i=i, n=n, peak_fraction=variant.peak_fraction,
            peak_steps=variant.peak_steps,
        )
        ap: int = _nearest_chord_tone(
            base_pos=frame.mel_base[i],
            target_pos=frame.mel_base[i] + off, pos_midi=pos_midi,
        )
        goals.append(GoalNote(bar=i, pos=ap, midi=pos_midi(ap)))
    return goals


def arch_peak_bar(*, goals: list[GoalNote]) -> int:
    """The bar index of the highest goal -- the realised arch peak. The
    falsifiable arch check (E004 negative-musical) rejects a directionless line:
    a flat/drone skeleton peaks at bar 0, a real arch peaks in the interior."""
    assert goals, "goal skeleton is empty -- no line to check for an arch"
    top: int = max(range(len(goals)), key=lambda i: goals[i].midi)
    return goals[top].bar
