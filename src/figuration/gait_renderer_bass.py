"""The gait bass placement: a light, consonant, parallel-clean chord tone below
the melody, and the seam-imperfect bass position for the development span.

Extracted verbatim from ``gait_renderer`` (M008 size split). The bass supports;
it does not chatter: a chord tone on each strong beat, consonant under the melody
sounding there, stepwise from the previous bass and forming no parallel perfect
(D013). ``gait_renderer`` re-exports the public names.
"""

from common.constants import (
    FIGURATION_LOWER_TARGET_MIDI,
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_PERFECT_SEMITONE_CLASSES,
)
from figuration.figuration_renderer import _walk_parallel

# The bass takes only the triad members (no octave-doubling search needed).
_BASS_CHORD_OFFSETS: tuple[int, ...] = (0, 2, 4)
# Consonant intervals above the bass (mod 12): octave/unison, minor/major third,
# fifth, minor/major sixth. A fourth (5), a second (1/2), the tritone (6) and a
# seventh (10/11) are dissonant against the bass and refused on strong beats.
# This IS the checker's notion of consonance (#0088, A007/L017): one canonical
# definition in common/constants.py, re-exported here under the renderer-local
# name the gait/ground bass guards read. ground_renderer imports this name.
_CONSONANT_ABOVE_BASS: frozenset[int] = PIECE_CONSONANT_SEMITONE_CLASSES


def _gait_bass_fallback(
    bass_base_pos: int, inst_low: int, mel_midi: int, pos_midi,
) -> list[tuple[int, int, int]]:
    """Last resort: the nearest consonant chord tones below the melody, ignoring
    the parallel/imperfect preferences (the checker will log the rare residue
    rather than the compose crashing). Returns (pos, midi, offset) triples."""
    legal: list[tuple[int, int, int]] = []
    for o in _BASS_CHORD_OFFSETS:
        for oc in range(-3, 3):
            pos: int = bass_base_pos + o + 7 * oc
            m: int = pos_midi(pos)
            if inst_low <= m < mel_midi and (mel_midi - m) % 12 in _CONSONANT_ABOVE_BASS:
                legal.append((pos, m, o))
    return legal


def _gait_bass_pos(
    prev_pos: int | None,
    prev_bass_midi: int | None,
    prev_mel_midi: int | None,
    mel_midi: int,
    bass_base_pos: int,
    inst_low: int,
    inst_high: int,
    seam_mel_midi: int | None,
    pos_midi,
) -> int:
    """A chord tone (root/3rd/5th, any octave) sounding below *mel_midi*,
    CONSONANT under it (no fourth/tritone/second), within the spacing window,
    forming no parallel perfect with the melody's move (D013), the root
    preferred and the line kept stepwise from the previous bass note.

    At a span seam *seam_mel_midi* names the melody pitch that SOUNDS at the seam
    against this (sustained) bass -- the span's first melody note at its open, its
    last at its close (which may be a weak note under the held last bass, not the
    note on this bass's own onset). The bass is then forced imperfect under that
    seam note (no octave/fifth), so neither span seam can complete a parallel
    perfect into the abutting cadence stamp. None off the seam. Falls back to the
    nearest consonant tone if the stepwise/parallel preferences cannot all be
    met."""
    target: int = prev_bass_midi if prev_bass_midi is not None else FIGURATION_LOWER_TARGET_MIDI
    legal: list[tuple[int, int, int]] = []  # (pos, midi, interval_class)
    for o in _BASS_CHORD_OFFSETS:
        for oc in range(-3, 3):
            pos: int = bass_base_pos + o + 7 * oc
            m: int = pos_midi(pos)
            if m < inst_low or m > inst_high or m >= mel_midi:
                continue
            iv: int = (mel_midi - m) % 12
            if iv not in _CONSONANT_ABOVE_BASS:
                continue
            if seam_mel_midi is not None:
                # Imperfect AND consonant under the pitch sounding at the seam,
                # so the seam vertical cannot be one end of a parallel perfect.
                if m >= seam_mel_midi:
                    continue
                seam_iv: int = (seam_mel_midi - m) % 12
                if seam_iv in PIECE_PERFECT_SEMITONE_CLASSES or seam_iv not in _CONSONANT_ABOVE_BASS:
                    continue
            if (
                prev_pos is not None and prev_bass_midi is not None
                and prev_mel_midi is not None
                and _walk_parallel(prev_bass_midi, prev_mel_midi, m, mel_midi)
            ):
                continue
            legal.append((pos, m, o))
    assert legal or prev_pos is not None, (
        f"no consonant bass tone fits below melody {mel_midi} in "
        f"[{inst_low}, {inst_high}]"
    )
    if not legal:
        legal = _gait_bass_fallback(
            bass_base_pos=bass_base_pos, inst_low=inst_low,
            mel_midi=mel_midi, pos_midi=pos_midi,
        )
        assert legal, f"no consonant bass tone below melody {mel_midi} at all"
    # Prefer the root, then the nearest to the previous bass (stepwise), then
    # an imperfect interval (richer than a bare octave/fifth).
    return min(
        legal,
        key=lambda t: (
            0 if t[2] == 0 else 1,
            abs(t[1] - target),
            0 if (mel_midi - t[1]) % 12 not in PIECE_PERFECT_SEMITONE_CLASSES else 1,
        ),
    )[0]


def _seam_bass_position(
    *, mel_pos: int, chord_degrees: frozenset[int],
    near: int, pl_low: int, pl_high: int,
) -> int:
    """A chord-tone bass position (in the absolute diatonic-position frame)
    below *mel_pos*, IMPERFECT under it (a third or sixth, not a fifth/octave),
    nearest *near*. The span's opening and closing verticals are pinned here so
    neither can complete a parallel perfect into the abutting cadence stamp --
    the solver cannot see the next section, so the seam is forced imperfect at
    source, exactly as the gait bass does. Falls back to the nearest in-range
    chord tone below the melody if no imperfect one fits (the checker logs the
    rare residue rather than the compose aborting)."""
    below: list[int] = [
        p for p in range(pl_low, pl_high + 1)
        if p < mel_pos and ((p % 7) + 1) in chord_degrees
    ]
    if not below:
        below = [p for p in range(pl_low, pl_high + 1) if p < mel_pos] or [pl_low]
    imperfect: list[int] = [p for p in below if (mel_pos - p) % 7 in (2, 5)]
    pool: list[int] = imperfect if imperfect else below
    return min(pool, key=lambda p: abs(p - near))
