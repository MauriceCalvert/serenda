"""The pre-emit construction contract (recipe_driven_realizer.md S4.8, D010/E007).

`assert_run_realizes` is the exact INVERSE of `figure_shapes.classify`'s precedence over ONE
voice-bar, so a realized run re-DETECTs as the figure it was told to emit (the round-trip closes by
construction, modulo harmony agreement). It reads the four inverse-contract thresholds from
`common` (S4.0) -- never importing analysis (A009). It PREVENTS the fault class at construction
(a strong-beat non-chord-tone, an osc-two-back leak, a leapt-into dissonance), rather than
detecting it downstream. Ships with reject fixtures (the realizer tests): an all-step 'arpeggio'
(re-DETECTs F.scale), an arch/Alberti arpeggio (re-DETECTs F.osc_axis), a leaping 'scale', a
drone 'hold' at denom 8, a strong-beat non-chord-tone run.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants import (
    FIGURATION_DENOM_MIN, FRAME_DENOM_MAX, PIECE_LEAP_MIN_SEMITONES,
    PIECE_STEP_MAX_SEMITONES, FIGURE_RUN_MIN_NOTES,
)
from common.domain import HarmonicSlot
from theory.metre import is_strong_beat_onset

from realizer.realize_context import RawNote


def _is_chord_tone(midi: int, slot: HarmonicSlot) -> bool:
    return midi % 12 in slot.chord_pcs


def _assert_figuration_band(bar_notes: list[RawNote], figure: str) -> None:
    bad = [d for _o, d, _m, _g in bar_notes if d.denominator < FIGURATION_DENOM_MIN]
    assert not bad, (
        f"{figure} run has note-values {bad!r} slower than the figuration band (1/{FIGURATION_DENOM_MIN}); "
        f"they re-DETECT as the sustained frame (F.hold), not {figure}. Resolve a faster grain."
    )


def _assert_broken_chord(bar_notes: list[RawNote], midis: list[int], slot: HarmonicSlot) -> None:
    _assert_figuration_band(bar_notes, "broken_chord")
    assert len(midis) >= FIGURE_RUN_MIN_NOTES, f"broken_chord run too short ({len(midis)} < {FIGURE_RUN_MIN_NOTES})"
    assert all(midis[i] != midis[i + 2] for i in range(len(midis) - 2)), (
        "broken_chord run repeats a pitch two positions back (osc_mask hot) -- it re-DETECTs as "
        "F.osc_axis, not F.arpeggio. Lay a MONOTONIC sweep with an octave reset, never a turnaround."
    )
    assert all(_is_chord_tone(m, slot) for m in midis), "broken_chord laid a non-chord tone"
    assert all(abs(midis[i + 1] - midis[i]) >= PIECE_LEAP_MIN_SEMITONES for i in range(len(midis) - 1)), (
        "broken_chord has an adjacent step -- a chord-tone LEAP run is required, else it re-DETECTs F.scale"
    )


def _assert_scale(bar_notes: list[RawNote], midis: list[int], slot: HarmonicSlot) -> None:
    _assert_figuration_band(bar_notes, "scale")
    assert len(midis) >= FIGURE_RUN_MIN_NOTES, f"scale run too short ({len(midis)} < {FIGURE_RUN_MIN_NOTES})"
    assert _is_chord_tone(midis[0], slot), "scale run's first note is not a chord tone (leapt-into dissonance, R015)"
    deltas = [midis[i + 1] - midis[i] for i in range(len(midis) - 1)]
    assert all(0 < abs(d) <= PIECE_STEP_MAX_SEMITONES for d in deltas), "scale has a leap -- steps only"
    assert all(d > 0 for d in deltas) or all(d < 0 for d in deltas), "scale reverses direction"


def _assert_hold(bar_notes: list[RawNote], midis: list[int], slot: HarmonicSlot) -> None:
    bad = [d for _o, d, _m, _g in bar_notes if d.denominator > FRAME_DENOM_MAX]
    assert not bad, f"hold has figuration-band note-values {bad!r} (> 1/{FRAME_DENOM_MAX}); the frame is slow"


def _assert_oscillate(bar_notes: list[RawNote], midis: list[int], slot: HarmonicSlot) -> None:
    _assert_figuration_band(bar_notes, "oscillate")
    assert len(midis) >= FIGURE_RUN_MIN_NOTES, f"oscillate run too short ({len(midis)} < {FIGURE_RUN_MIN_NOTES})"
    assert any(midis[i] == midis[i + 2] for i in range(len(midis) - 2)), (
        "oscillate run never repeats a pitch two positions back (osc_mask cold) -- it re-DETECTs as "
        "arpeggio/scale, not F.osc_axis. A fixed axis must recur on alternate onsets."
    )
    assert all(_is_chord_tone(m, slot) for m in midis), "osc_axis laid a non-chord tone (diatonic subfamily)"


_CONTRACTS = {
    "broken_chord": _assert_broken_chord, "scale": _assert_scale,
    "hold": _assert_hold, "oscillate": _assert_oscillate,
}


def assert_run_realizes(
    *, figure: str, bar_notes: list[RawNote], slot: HarmonicSlot, metre: tuple[int, int],
) -> None:
    """Assert one voice-bar re-DETECTs as *figure* (S4.8). Also enforces R.metricConsonance at
    construction (D010): every note ATTACKING on a strong beat is a chord tone."""
    if not bar_notes:
        return
    check = _CONTRACTS.get(figure)
    assert check is not None, f"no construction contract for figure {figure!r} (bound: {sorted(_CONTRACTS)})"
    midis = [m for _o, _d, m, _g in bar_notes]
    check(bar_notes, midis, slot)
    for onset, _d, midi, _g in bar_notes:
        if is_strong_beat_onset(onset=onset, metre=metre):
            assert _is_chord_tone(midi, slot), (
                f"strong-beat note midi {midi} at onset {onset} is not a chord tone of {slot.chord_pcs} "
                f"(R.metricConsonance) -- align the run so strong beats land on chord tones"
            )
