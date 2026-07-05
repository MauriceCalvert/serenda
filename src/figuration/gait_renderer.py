"""The periodic gait surface -- the minuet's tune + accompaniment (M2 Probe 2b).

A singable MELODY (upper voice) over a light supporting bass (lower voice),
in triple time, replacing the prelude's figure-over-bass. This is what turns
a binary form into a minuet: Probe 1 proved the form alone does not read as a
genre (periodic_probe.md), so the genre's identity is built here, on the
surface.

The melody is a *motif-rhythm walk that arches across each phrase*: one
recurring rhythmic cell (the motif -- what makes it a tune, not a figure),
placed bar by bar, attacking every strong beat (the dance pulse); its pitch a
stepwise line that takes a chord tone on the strong beats, passes between
them, climbs to a peak near the phrase middle and settles toward the cadence.

The bass is a light dance accompaniment: a chord tone on each strong beat,
chosen CONSONANT below the melody sounding there (so strong beats never clash)
and parallel-clean against it (D013) -- the figuration renderer's "bass adapts
to the lead" idea, here with consonance added so the exposed two-part texture
stays clean. It supports; it does not chatter.

Determinism (A005): every pitch is a function of the grid + constants; the
motif rhythm is COMPUTED from the partition engine (rhythm_enumerate), not drawn
from a predefined table (the #0073 lesson). Reuse over reinvention (A002/A007):
octave placement, chromatic spelling and the parallel test are the figuration
renderer's, called here unchanged.

This module is now a FACADE (M008 size split): the implementation lives in the
sibling gait_renderer_* modules, and the public surface is re-imported here so
every external caller resolves ``figuration.gait_renderer.X`` unchanged.
"""

import logging

from figuration.gait_renderer_bass import (
    _BASS_CHORD_OFFSETS,
    _CONSONANT_ABOVE_BASS,
    _gait_bass_pos,
    _seam_bass_position,
)
from figuration.gait_renderer_dev_frame import (
    _DEV_MAX_DESCENT,
    _DEV_MIN_DESCENT,
    _dev_anchors,
    _dev_harmonic_frame,
)
from figuration.gait_renderer_dev_span import (
    _DEV_BASS_PL_HIGH,
    _DEV_BASS_PL_LOW,
    _dev_melody_walk,
    _dev_solve_bass,
    render_gait_development,
)
from figuration.gait_renderer_gait_span import (
    _MELODY_MAX_OFFSET,
    _bar_harmonic_frame,
    _emit_gait_bars,
    _lay_bass_bar,
    _melodic_anchors,
    render_gait,
)
from figuration.gait_renderer_melody_walk import (
    _CHORD_OFFSETS,
    _MELODY_MAX_LEAP,
    _arch_offset,
    _first_singable,
    _mel_pitch_at,
    _mel_pitch_just_before,
    _nearest_chord_tone,
    _walk_melody_pitches,
)
from figuration.gait_renderer_rhythm import (
    _attacks_all_strong_beats,
    _cadence_candidates,
    _gait_motif,
    _phrase_rhythm,
    _statement_candidates,
    _strong_beat_offsets,
)

# render_gait is the public entry. The leading-underscore cells and constants
# (_statement_candidates, _CHORD_OFFSETS, ...) are private but imported by name
# by ground_renderer and the gait tests; __all__ governs only `import *`, so
# those explicit imports are unaffected.
__all__: list[str] = ["render_gait", "render_gait_development"]

logger: logging.Logger = logging.getLogger(__name__)
