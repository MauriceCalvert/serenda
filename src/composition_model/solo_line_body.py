"""The solo line's body material: the skeleton figure.

A SOLO LINE is one sounding voice that carries its own harmony -- the texture of Bach's cello
preludes (`docs/Tier3_Design/cello_prelude.md` section 8). The model plan it follows is
`solo_line_plan`'s and its harmonic walk `solo_line_walk`'s; what lives here is the FIGURE, and it is
an S1 SKELETON ONLY: one diatonic arpeggio per bar, alternating direction, seated in the instrument's
band. It exists so the one-voice pipeline can be proven end to end; section 8.4's real line (tiles
drawn by graded distance, re-fitted, with the seam carrying the leap) lands at S4 and replaces
`bar_figure` alone.
"""
from __future__ import annotations

from fractions import Fraction

from register.skeleton import key_pos_midi

_TRIAD_STEPS = (0, 2, 4)            # diatonic positions of a triad above its root
_OCTAVE_POSITIONS = 7               # diatonic positions in an octave
_SEMITONES_PER_OCTAVE = 12


def bar_figure(
    *, degree: int, key: str, notes_per_bar: int, rising: bool, low: int, high: int,
) -> tuple[tuple[int, int], ...]:
    """S1 SKELETON: one bar as `(natural midi, diatonic degree)` pairs -- a triad arpeggio.

    Seated by octave so the whole bar sits inside [low, high]. The real line (section 8.4) draws a
    tile by graded distance and re-fits it; this stands in until S4 so the pipeline can be proven."""
    assert notes_per_bar > 0, f"a bar needs at least one note, got {notes_per_bar}"
    assert low < high, f"the instrument band is empty: [{low}, {high}]"
    to_midi = key_pos_midi(key)
    positions = [
        (degree - 1) + _TRIAD_STEPS[i % len(_TRIAD_STEPS)]
        + _OCTAVE_POSITIONS * (i // len(_TRIAD_STEPS))
        for i in range(notes_per_bar)
    ]
    midis = [to_midi(p) for p in positions]
    # Seat by whole octaves, computed rather than walked (L011: a loop would need a ceiling).
    up = max(0, -(-(low - min(midis)) // _SEMITONES_PER_OCTAVE))
    shift = up * _SEMITONES_PER_OCTAVE
    over = max(midis) + shift - high
    shift -= max(0, -(-over // _SEMITONES_PER_OCTAVE)) * _SEMITONES_PER_OCTAVE
    seated = [m + shift for m in midis]
    assert low <= min(seated) and max(seated) <= high, (
        f"a {notes_per_bar}-note arpeggio on degree {degree} of {key} does not fit "
        f"[{low}, {high}]: it spans {max(midis) - min(midis)} semitones")
    pairs = [(m, (p % _OCTAVE_POSITIONS) + 1) for m, p in zip(seated, positions)]
    return tuple(pairs if rising else list(reversed(pairs)))


def bar_onsets(*, bar: int, bar_length: Fraction, notes_per_bar: int) -> tuple[Fraction, ...]:
    """The onsets of an evenly divided bar."""
    step = bar_length / notes_per_bar  # lawcheck: L028 a bar over its notes IS their spacing
    start = (bar - 1) * bar_length
    return tuple(start + step * i for i in range(notes_per_bar))
