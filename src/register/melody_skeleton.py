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

from dataclasses import dataclass, replace
from fractions import Fraction

from common.domain import (
    FigurationSpec,
    GaitVariant,
    HarmonicGrid,
    HarmonicSlot,
    Scoring,
)
from common.constants import CHROMATIC_RAISE_SEMITONES
from register.skeleton import key_pos_midi, voice_base_pos
from theory.grid_harmony import slot_at
from theory.head_shape import head_reach

# Diatonic-step headroom beyond the head's bare reach for the chord-tone snap,
# which can round up to the next triad member (~a third) above the literal note.
_SNAP_CUSHION: int = 3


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
    mel_high:   int               # melody instrument sounding-high MIDI (in a bar view: that bar's ceiling)
    mel_highs:  tuple[int, ...]   # per-bar NATURAL-pitch ceiling: mel_high, less the raise where it applies

    def at_bar(self, i: int) -> "MelodyFrame":
        """The frame as bar *i* (0-based in the span) reads it: its band's ceiling is that bar's own
        (`mel_highs[i]`). The fill's helpers read `mel_high` inside one bar, so each is handed this view."""
        return replace(self, mel_high=self.mel_highs[i])


@dataclass(frozen=True)
class GoalNote:
    """One structural goal the line must reach: a chord tone as a diatonic
    position in its bar's local key, plus the resolved MIDI pitch so a later bar
    can aim at it across a key seam."""

    bar:  int   # 0-based bar index within the span
    pos:  int   # diatonic position in that bar's local key
    midi: int   # resolved MIDI pitch


def bar_ceiling(*, grid: HarmonicGrid, bar_start: Fraction, bar_length: Fraction, sounding_high: int) -> int:
    """The highest NATURAL pitch a line may take in the bar at *bar_start*. THE CEILING RESERVES THE
    CHROMATIC RAISE where the raise can happen (#0360's rule, which this seat missed): the line is built
    in natural pitches and `spell_and_emit` spells a slot's raised natural pc a semitone up AFTER the band
    check, so a note on the top key leaves the compass when a slot sounding in its bar raises the top
    key's pitch class (measured: essercizio Gm/476 bar 97, F5 = 89 on the harpsichord's top key, spelled
    F#5 = 90 under a D chord). Where no slot in the bar raises it the top key is a plain note and stays
    in reach (F/4 bars 95 and 97 climb to F6 in F major; with the top key withheld their restatement fell
    back onto bar 93's figure, a literal_repeat). Per BAR, not per note, because the fill's band checks
    are bar-scoped; a bar holding a raised and an unraised top pc reserves."""
    bar_end: Fraction = bar_start + bar_length
    raised: bool = any(
        s.start < bar_end and s.end > bar_start and sounding_high % 12 in s.raised_natural_pcs  # lawcheck: L028 MIDI -> pitch class, an identity not a clock
        for s in grid.slots)
    return sounding_high - CHROMATIC_RAISE_SEMITONES if raised else sounding_high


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
    the texture moves together. A span without a per-bar register AND bass target
    for every bar it covers is refused, as ``register.span_frame.fig_register_target``
    has refused since the parts core's K4: the ruled L021 cure (planner_authority_specs
    S17 item 5; nvoice_parts.md S10.6 item 133), no silent 67 / 52 default. The melody is the
    formation's first part (the gait's melody rule, nvoice_parts.md S10.6 item 135), the bass its
    foundation (item 62); a scoring with no formation is refused (item 154)."""
    assert scoring.formation is not None, (
        "the melody frame seats the formation's first part as the melody and its foundation as the bass "
        "(nvoice_parts.md S10.6 item 154), but this scoring carries none; score the piece from its formation "
        "binding (driver_scoring.scoring_from_formation), or form the fixture (tests.formed_scoring.formed)")
    mel_inst = scoring.assignments[scoring.formation.first_in_order()]
    bass_inst = scoring.assignments[scoring.formation.foundation()]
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
    assert spec.start_bar - 1 + spec.bars <= min(len(mel_targets), len(bass_targets)), (
        f"the span at bar {spec.start_bar} carries {len(mel_targets)} register / {len(bass_targets)} "
        f"bass targets for bars up to {spec.start_bar - 1 + spec.bars}: the planner must stamp "
        f"GaitVariant.register_targets and bass_targets over the whole piece (L021; "
        f"planner_authority_specs S17 item 5)")
    local_keys: list[str] = []
    mel_base: list[int] = []
    bass_base: list[int] = []
    mel_highs: list[int] = []
    for i in range(spec.bars):
        abs_bar: int = spec.start_bar - 1 + i   # 0-based absolute bar in the piece
        bar_start: Fraction = abs_bar * bar_length
        slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
        lk: str = slot.local_key
        local_keys.append(lk)
        mel_ceiling: int = bar_ceiling(grid=harmonic_grid, bar_start=bar_start, bar_length=bar_length,
                                       sounding_high=mel_inst.sounding_high)
        mel_highs.append(mel_ceiling)
        mel_t: int = mel_targets[abs_bar]
        bass_t: int = bass_targets[abs_bar]
        mel_base.append(voice_base_pos(
            slot=slot, frame_key=lk, target_midi=mel_t,
            max_offset=up_reserve,
            inst_low=mel_floor, inst_high=mel_ceiling,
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
        mel_low=mel_inst.sounding_low, mel_high=mel_inst.sounding_high, mel_highs=tuple(mel_highs),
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
