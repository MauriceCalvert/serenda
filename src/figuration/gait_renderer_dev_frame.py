"""The development span's per-bar harmonic frame and its descending-sequence
melodic anchors.

Extracted from ``gait_renderer`` (M008 size split). The frame pass asserts every
body bar sounds in the span key (the solver voices ONE key) and returns the
melody register base per bar; the anchor pass falls a diatonic step per bar to
the register base then holds -- the spun-out descent that reads as development.
Both take their inputs and return explicit results (no cross-boundary mutation).
"""

from fractions import Fraction

from common.constants import (
    GAIT_MELODY_TARGET_MIDI,
)
from common.domain import GaitVariant, HarmonicGrid, HarmonicSlot
from figuration._skeleton import PosMidi, voice_base_pos
from figuration.gait_renderer_gait_span import _MELODY_MAX_OFFSET
from figuration.gait_renderer_melody_walk import _nearest_chord_tone
from theory.grid_harmony import slot_at

# The development spins the melody DOWN a few diatonic steps across the span (a
# step per bar, then settling) -- the spun-out fall that reads as development
# rather than a restated arch. Floored so a shallow-arch seed still descends;
# CAPPED so the tune stays within the spacing ceiling above the bass (a tall
# descent + a low bass would exceed PIECE_MAX_SPACING_SEMITONES).
_DEV_MIN_DESCENT: int = 2
_DEV_MAX_DESCENT: int = 3


def _dev_harmonic_frame(
    bars: list[int], bar_length: Fraction, harmonic_grid: HarmonicGrid,
    from_key: str, mel_inst,
) -> list[int]:
    """Per-bar harmonic frame for the development. Every body bar sounds in the
    span's from_key; the progression moves the CHORD ROOT bar to bar (the
    descending-fifths spin), so the melodic anchor follows the harmony while the
    whole span stays one key -- which is what lets the solver voice it in a single
    mode. Returns the melody register base per bar."""
    mel_base: list[int] = []
    root_deg: list[int] = []
    for bar in bars:
        bar_start: Fraction = (bar - 1) * bar_length
        slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
        assert slot.local_key == from_key, (
            f"development span bar {bar} sounds in {slot.local_key!r}, not the "
            f"span key {from_key!r}; the solver voices ONE key, so a re-keyed body "
            f"bar means the span was mis-carved -- fix the carve, do not paper over"
        )
        base: int = voice_base_pos(
            slot=slot, frame_key=from_key,
            target_midi=GAIT_MELODY_TARGET_MIDI, max_offset=_MELODY_MAX_OFFSET,
            inst_low=mel_inst.sounding_low, inst_high=mel_inst.sounding_high,
        )
        mel_base.append(base)
        root_deg.append((base % 7) + 1)
    return mel_base


def _dev_anchors(
    n: int, mel_base: list[int], span_pm: PosMidi, variant: GaitVariant,
) -> tuple[int, list[int], list[int]]:
    """Descending-sequence anchors: start a few steps up, fall a step per bar to
    the register base, then hold -- the spun-out descent (bounded so the tune
    stays on the instrument). The height reuses the seed-drawn arch peak. Returns
    (descent, anchor positions, anchor midi)."""
    descent: int = min(_DEV_MAX_DESCENT, max(_DEV_MIN_DESCENT, variant.peak_steps))
    anchor_pos: list[int] = []
    anchor_midi: list[int] = []
    for i in range(n):
        off: int = max(0, descent - i)
        ap: int = _nearest_chord_tone(
            base_pos=mel_base[i], target_pos=mel_base[i] + off, pos_midi=span_pm,
        )
        anchor_pos.append(ap)
        anchor_midi.append(span_pm(ap))
    return descent, anchor_pos, anchor_midi
