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
from planner.harmonic_planner import slot_at

# Diatonic-step headroom beyond the head's bare reach for the chord-tone snap,
# which can round up to the next triad member (~a third) above the literal note.
_SNAP_CUSHION: int = 3
# Fraction of the realizable band the contour SWINGS (peak deviation from centre).
# The remainder is left for register_offset to shift the centre, so the contour
# knob and the register knob each make a real difference instead of one eating the
# whole band.
_CONTOUR_AMPLITUDE_FRAC: Fraction = Fraction(1, 3)


def _contour_signal(*, contour: str, t: Fraction) -> Fraction:
    """The contour's normalised deviation in [-1, +1] at phrase fraction *t*:
    rising climbs -1->+1, falling descends +1->-1, arch peaks (+1) mid from -1 ends,
    valley troughs (-1) mid from +1 ends."""
    if contour == "rising":
        return 2 * t - 1
    if contour == "falling":
        return 1 - 2 * t
    if contour == "arch":
        return 1 - 2 * abs(2 * t - 1)
    if contour == "valley":
        return 2 * abs(2 * t - 1) - 1
    return Fraction(0)


def plan_register_trajectory(
    *, contour: str, register_offset: int, n: int, lo: int, hi: int,
) -> tuple[int, ...]:
    """The PLANNER's per-bar register targets (MIDI), one per bar of the WHOLE
    piece, tracing its GLOBAL contour within the realizable band [lo, hi]. Set up
    front (in the planner, A005) so each bar's register base follows the piece's
    overall shape instead of being re-pinned to a fixed centre every bar (THAT
    per-bar argmin-to-a-constant was the operator's "return to the norm").

    The contour SWINGS +-amp about a CENTRE; ``register_offset`` shifts the centre
    (clamped so the swing still fits the band). Two seeds therefore differ both in
    shape (contour) AND in height (register) -- the two knobs are independent."""
    band: int = hi - lo
    amp: int = max(1, round(band * _CONTOUR_AMPLITUDE_FRAC))
    mid: int = (lo + hi) // 2
    centre: int = max(lo + amp, min(hi - amp, mid + register_offset))
    out: list[int] = []
    for i in range(n):
        t: Fraction = Fraction(i, n - 1) if n > 1 else Fraction(1, 2)
        out.append(centre + round(amp * _contour_signal(contour=contour, t=t)))
    return tuple(out)


def head_reach(*, intervals: tuple[int, ...]) -> tuple[int, int]:
    """The head's (up, down) diatonic reach from its anchor -- the headroom the
    realised line needs around each bar's planned register base. The contour now
    lives in the planned base (plan_register_trajectory); only the head sequences
    off it, so the per-bar reserve is the head's reach alone."""
    prefix: int = 0
    up: int = 0
    down: int = 0
    for iv in intervals:
        prefix += iv
        up = max(up, prefix)
        down = min(down, prefix)
    return up, -down


def melody_register_band(
    *, sounding_low: int, sounding_high: int, head_up: int, head_down: int,
) -> tuple[int, int]:
    """The realizable register band for the melody trajectory: the sounding range
    minus the head-reach + snap reserve (a diatonic step is at most two semitones,
    so 2x is the safe MIDI cushion), so a target in this band plus the head stays
    born-in-compass. build_frame seats with the SAME reserve, so the band and the
    seat agree."""
    return (
        sounding_low + 2 * (head_down + _SNAP_CUSHION),
        sounding_high - 2 * (head_up + _SNAP_CUSHION),
    )


def _head_reach(*, variant: GaitVariant | None) -> tuple[int, int]:
    """``head_reach`` for a variant (or (0, 0) when none)."""
    return head_reach(intervals=variant.head_intervals if variant is not None else ())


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
    """The per-bar register frame for one span. Each bar's base is the bar's chord
    root seated at the octave nearest the PLANNER's pre-computed register target for
    that absolute bar (``variant.register_targets`` / ``bass_targets``, the global
    contour) -- NOT a per-bar argmin to a fixed centre. The seat reserves the head's
    reach so the realised line is born in the hard compass (the single-exit assert
    is the net); the bass twin follows the same global contour in its own band so
    the texture moves together."""
    mel_voice: int = spec.lead_voice
    mel_inst = scoring.assignments[mel_voice]
    bass_inst = scoring.assignments[1 - mel_voice]
    variant: GaitVariant | None = spec.gait_variant
    head_up, head_down = _head_reach(variant=variant)
    # The head's strong/skip notes snap to the nearest chord tone, which can round
    # up to the next triad member (~a third) ABOVE the literal head note, so reserve
    # a snap cushion beyond the head's bare reach or the snapped note overshoots the
    # compass (the single-exit assert would fire).
    up_reserve: int = head_up + _SNAP_CUSHION
    down_reserve: int = head_down + _SNAP_CUSHION
    mel_floor: int = mel_inst.sounding_low + 2 * down_reserve
    mel_targets: tuple[int, ...] = variant.register_targets if variant is not None else ()
    bass_targets: tuple[int, ...] = variant.bass_targets if variant is not None else ()
    local_keys: list[str] = []
    mel_base: list[int] = []
    bass_base: list[int] = []
    for i in range(spec.bars):
        abs_bar: int = spec.start_bar - 1 + i   # 0-based absolute bar in the piece
        bar_start: Fraction = abs_bar * bar_length
        slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
        lk: str = slot.local_key
        local_keys.append(lk)
        mel_t: int = mel_targets[abs_bar] if abs_bar < len(mel_targets) else GAIT_MELODY_TARGET_MIDI
        bass_t: int = bass_targets[abs_bar] if abs_bar < len(bass_targets) else FIGURATION_LOWER_TARGET_MIDI
        mel_base.append(voice_base_pos(
            slot=slot, frame_key=lk, target_midi=mel_t,
            max_offset=up_reserve,
            inst_low=mel_floor, inst_high=mel_inst.sounding_high,
        ))
        bass_base.append(voice_base_pos(
            slot=slot, frame_key=lk, target_midi=bass_t,
            max_offset=0,
            inst_low=bass_inst.planning_low(), inst_high=bass_inst.planning_high(),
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
    """The tonal-plane goals: each bar's anchor IS its planned register base (the
    bar's chord root seated on the global contour the planner laid down). The head
    sequences off the anchor and the final bar settles to the cadence. The contour
    is no longer a per-bar deviation snapped back to a fixed base -- it is carried
    in the base itself, so a rising/falling piece net-displaces. ``grid``/``bl``/
    ``variant`` are reserved for the stage-2 grid-read cadential goal."""
    goals: list[GoalNote] = []
    for i in range(span.bars):
        pos_midi = key_pos_midi(frame.local_keys[i])
        ap: int = frame.mel_base[i]
        goals.append(GoalNote(bar=i, pos=ap, midi=pos_midi(ap)))
    return goals


def arch_peak_bar(*, goals: list[GoalNote]) -> int:
    """The bar index of the highest goal -- the realised arch peak. The
    falsifiable arch check (E004 negative-musical) rejects a directionless line:
    a flat/drone skeleton peaks at bar 0, a real arch peaks in the interior."""
    assert goals, "goal skeleton is empty -- no line to check for an arch"
    top: int = max(range(len(goals)), key=lambda i: goals[i].midi)
    return goals[top].bar
