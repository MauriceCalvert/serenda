"""The variation/ground surface -- the chaconne's ground + variations (M3).

genre_pluralism.md S4/S9: the variation/ground model is the most engine-native
of the five -- a ground IS exactly what Serenda's harmonic grid already is, a
fixed harmonic substrate the surface is written over. This renderer realises
one cycle of that substrate:

  - The BASS states the GROUND: the chord root of each ground bar, one note,
    held the full bar, in a low fixed register. It is a pure function of the
    ground degree + key, so it is bit-identical every cycle -- the recurring
    substrate the ear latches onto (a passacaglia's ground bass).
  - The MELODY is the VARIATION: a freshly composed singable line whose note
    budget per bar rises with the cycle index (the chaconne's terraced
    animation -- sparse statement to running surface). Its pitches are chord
    tones on the strong beats (consonant over the held root) with stepwise
    passing tones between, arching across the cycle.

Recurrence is of the substrate, not of notes (GP-4): every cycle is freshly
composed, so this is composition, not an A004 repeat. Determinism (A005): the
density is COMPUTED from the cycle index (D005), not tabled; every pitch is a
function of the grid + constants. Reuse over reinvention (A002/A007): the
melodic walk, the phrase arch, octave placement, the parallel test and
chromatic spelling are the gait/figuration renderers', called here unchanged --
only the bass discipline (fixed ground, not adaptive) and the per-cycle density
are new.

The bass-discipline helpers (rhythm, seam-safe anchor, the checked bass 'walk')
live in ground_bass_walk, and the per-bar register bases + the melody/bass note
passes in ground_variation_passes (M008). This module is the render facade: it
keeps the public entry points and orchestrates those passes.
"""

import logging
from dataclasses import replace
from fractions import Fraction

from common.constants import (
    GROUND_MELODY_ARCH_PEAK_STEPS,
    GROUND_MELODY_PEAK_FRACTION,
    GROUND_VARIATION_DENSITY_RANGE,
)
from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    Note,
    Scoring,
)
from common import voice_layout
from figuration.gait_renderer import _strong_beat_offsets
from figuration._emit import spell_and_emit
from figuration._skeleton import PosMidi, key_pos_midi
from figuration.ground_bass_walk import _variation_rhythm
from figuration.ground_variation_passes import (
    _aim_anchors,
    _bass_pass,
    _ground_bass_positions,
    _melody_pass,
)
from tracer import NULL_TRACER, Tracer

# render_variation is the public render entry; density_for_cycle is the public
# density schedule the variation tests import. The leading-underscore helpers
# are private to this module.
__all__: list[str] = ["render_variation", "density_for_cycle"]

logger: logging.Logger = logging.getLogger(__name__)


def density_for_cycle(cycle_index: int, n_cycles: int) -> int:
    """The upper voice's note budget per bar for cycle *cycle_index* of
    *n_cycles* -- a linear climb across GROUND_VARIATION_DENSITY_RANGE (the
    chaconne's cumulative animation, COMPUTED from position, not tabled; D005).
    The first cycle states the ground sparsely; the last drives a running
    surface into the final cadence."""
    assert n_cycles >= 1, f"n_cycles must be >= 1, got {n_cycles}"
    assert 0 <= cycle_index < n_cycles, (
        f"cycle_index {cycle_index} outside [0, {n_cycles})"
    )
    lo, hi = GROUND_VARIATION_DENSITY_RANGE
    if n_cycles == 1:
        return lo
    return lo + round((hi - lo) * cycle_index / (n_cycles - 1))


def render_variation(
    spec: FigurationSpec,
    cycle_index: int,
    n_cycles: int,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    prev_seam: tuple[int, int] | None = None,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """Render one cycle of the ground (a FigurationSpec spanning the ground's
    bars) to Notes: the fixed ground bass under a variation melody whose density
    follows the cycle index. See the module docstring.

    *prev_seam* is the previous cycle's closing (bass_midi, melody_midi); it
    lets the first bar's anchor stay parallel-clean across the cycle boundary,
    which matters where the dominant-prep override moves the ground under that
    seam (the final cycle's lead-in to the cadence)."""
    mel_voice: int = spec.lead_voice
    bass_voice: int = voice_layout.from_scoring(scoring=scoring).bass
    frame_key: str = spec.from_key
    mel_inst = scoring.assignments[mel_voice]
    bass_inst = scoring.assignments[bass_voice]
    pos_midi: PosMidi = key_pos_midi(key=frame_key)

    strong_offsets: list[Fraction] = _strong_beat_offsets(
        bar_length=bar_length, metre=metre,
    )
    durs: list[Fraction] = _variation_rhythm(
        bar_length=bar_length, metre=metre,
        count=density_for_cycle(cycle_index=cycle_index, n_cycles=n_cycles),
        strong_offsets=strong_offsets,
    )
    bars: list[int] = list(range(spec.start_bar, spec.start_bar + spec.bars))
    n: int = len(bars)

    # The melodic arch shape: the fixed ground arch by default, or the seed-drawn
    # pair the planner stamped on the spec's gait_variant (seed_must_vary_everything),
    # so two variation sets over the SAME fixed ground trace different melodic arcs.
    peak_fraction: Fraction = (
        spec.gait_variant.peak_fraction if spec.gait_variant is not None
        else GROUND_MELODY_PEAK_FRACTION
    )
    peak_steps: int = (
        spec.gait_variant.peak_steps if spec.gait_variant is not None
        else GROUND_MELODY_ARCH_PEAK_STEPS
    )

    bass_positions, bass_midis = _ground_bass_positions(
        bars=bars, bar_length=bar_length, harmonic_grid=harmonic_grid,
        frame_key=frame_key, mel_inst=mel_inst, bass_inst=bass_inst,
        pos_midi=pos_midi,
    )
    aim: list[int] = _aim_anchors(
        bars=bars, n=n, bar_length=bar_length, harmonic_grid=harmonic_grid,
        frame_key=frame_key, mel_inst=mel_inst, bass_inst=bass_inst,
        pos_midi=pos_midi, peak_fraction=peak_fraction, peak_steps=peak_steps,
    )

    # (onset, duration, natural-midi, degree) per voice, before spelling. The
    # melody is computed FIRST so the occasional bass surprise can be checked
    # against the actual sounding line.
    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {
        mel_voice: _melody_pass(
            bars=bars, n=n, bar_length=bar_length, metre=metre, durs=durs,
            aim=aim, bass_midis=bass_midis, prev_seam=prev_seam,
            is_final_cycle=cycle_index == n_cycles - 1,
            harmonic_grid=harmonic_grid, frame_key=frame_key,
            mel_inst=mel_inst, bass_inst=bass_inst, pos_midi=pos_midi,
            peak_fraction=peak_fraction, peak_steps=peak_steps,
        ),
    }
    raw[bass_voice] = _bass_pass(
        bars=bars, n=n, bar_length=bar_length, strong_offsets=strong_offsets,
        cycle_index=cycle_index, n_cycles=n_cycles, mel_raw=raw[mel_voice],
        bass_positions=bass_positions, bass_midis=bass_midis,
        bass_inst=bass_inst, pos_midi=pos_midi,
    )

    tracer.trace_decision(
        f"L2v Variation cycle {cycle_index + 1}/{n_cycles} bars "
        f"{spec.start_bar}-{spec.start_bar + spec.bars - 1} in {frame_key}: "
        f"ground bass (v{bass_voice}) under {len(durs)}-note variation "
        f"(v{mel_voice})"
    )

    # Coordinated chromatic spelling over both lines, then canonically-sorted
    # Notes (the shared figuration-family tail). Stamp the ground's own key so the
    # speller reads the frame off the note, never re-deriving it from the grid (0179).
    return [
        replace(n, local_key=frame_key)
        for n in spell_and_emit(raw=raw, harmonic_grid=harmonic_grid)
    ]
