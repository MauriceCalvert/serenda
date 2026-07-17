"""The accompaniment family -- the LOWER voices (surface_algebra.md S4.4).

`ACCOMPANY` is the (4) family: a table from an accompaniment name to the lower voices, from the
realised lead + the grid + the injected voicer. `pulsing_triad` wraps the arioso's
`pulse_accompaniment` verbatim (S7.1): a triad re-struck on each metrical pulse beneath the melody,
each bar's voicing the first the `find_pair_parallels` veto clears. The pulse is the metre's strong
beat, so passing `metre=(6,8)` makes the siciliano strike TWICE a bar (the dotted-crotchet cradle-rock
Bob required) -- the strangler-fig win: the primitive already generalises, no rewrite. A `companion`
(the realizer drone/support) and a `walking_bass` are the next entries (S7.4).
"""
from __future__ import annotations

from common.domain import HarmonicGrid
from figuration.arioso_accompaniment import pulse_accompaniment
from figuration.arioso_voicing import candidate_voicings
from figuration.melody_core.melody_fill import RawNote as MelodyRawNote

from surface.surface_types import Accompany, RawNote, RawVoices, SurfaceFrame


def pulsing_triad(
    *, lead: list[RawNote], span, frame: SurfaceFrame, grid: HarmonicGrid,
    ranges: dict[int, tuple[int, int]], voicer,
) -> RawVoices:
    """The three lower voices as a parallel-clean triad struck on each metrical pulse. The seed's voicer
    is baked into `pulse_accompaniment` (the arioso stays verbatim), so this asserts the injected voicer
    IS that one -- the injection point becomes live when a second accompaniment uses a different voicer."""
    assert voicer is candidate_voicings, (
        f"pulsing_triad uses the arioso's candidate_voicings internally; the recipe injected {voicer!r} "
        f"-- register a new accompaniment primitive to consume a different voicer (surface_algebra.md S4.4)"
    )
    mel_raw = [MelodyRawNote(onset=o, duration=d, midi=m, degree=g) for o, d, m, g in lead]
    acc = pulse_accompaniment(
        mel_raw=mel_raw, span=span, frame=frame.melody_frame, harmonic_grid=grid, ranges=ranges,
    )
    return {
        voice: [(r.onset, r.duration, r.midi, r.degree) for r in notes]
        for voice, notes in acc.items()
    }


ACCOMPANY: dict[str, Accompany] = {
    "pulsing_triad": pulsing_triad,
}
