"""Pure music-theory helpers for decoration (deterministic, no state).

Ported unchanged from the retired `analysis/decoration/music.py`: none of it touched the
corpus schema, so the piece->movement and voice->stream re-keying does not reach it.

Everything here is exact by construction (SPEC section 0): an interval *is* the interval, a
downbeat *is* a downbeat -- no confidence. Pitch is MIDI; pitch-class is ``midi % 12``.
Home-key degree uses fixed major/minor interval->degree maps (internal sharp default,
CLAUDE.md notation rule): a chromatic tone folds to its nearest diatonic degree with a
+/-1 inflection.
"""
from __future__ import annotations

# note-name (ASCII, sharp/flat) -> pitch class. Covers both spellings of each black key,
# because a catalogue key name arrives as written (`Eb major`), not normalised.
_NAME_PC: dict[str, int] = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6,
    "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11,
}
# interval-above-tonic (semitones) -> (scale degree 1-7, chromatic inflection -1/0/+1).
_MAJOR: dict[int, tuple[int, int]] = {
    0: (1, 0), 1: (1, 1), 2: (2, 0), 3: (3, -1), 4: (3, 0), 5: (4, 0), 6: (4, 1),
    7: (5, 0), 8: (5, 1), 9: (6, 0), 10: (7, -1), 11: (7, 0)}
_MINOR: dict[int, tuple[int, int]] = {
    0: (1, 0), 1: (1, 1), 2: (2, 0), 3: (3, 0), 4: (3, 1), 5: (4, 0), 6: (4, 1),
    7: (5, 0), 8: (6, 0), 9: (6, 1), 10: (7, 0), 11: (7, 1)}
# semitones mod 12 -> consonance. The perfect fourth is DISSONANT (strict-counterpoint
# convention), which is why this keys on the raw fold and not on the interval class.
_CONSONANCE: dict[int, str] = {
    0: "perfect", 7: "perfect", 5: "dissonant", 3: "imperfect", 4: "imperfect",
    8: "imperfect", 9: "imperfect", 1: "dissonant", 2: "dissonant", 6: "dissonant",
    10: "dissonant", 11: "dissonant"}


def name_to_pc(name: str) -> int:
    """Note-name (e.g. ``C#``, ``Bb``) -> pitch class 0-11."""
    assert name in _NAME_PC, f"unknown note name {name!r} (expected e.g. C, C#, Bb)"
    return _NAME_PC[name]


def interval_class(semitones: int) -> int:
    """Undirected interval class 0-6 (the fold of a semitone interval mod octave)."""
    m = abs(semitones) % 12
    return min(m, 12 - m)


def consonance(semitones: int) -> str:
    """``perfect`` | ``imperfect`` | ``dissonant`` for a vertical interval."""
    return _CONSONANCE[abs(semitones) % 12]


def degree(midi: int, tonic_pc: int, mode: str) -> tuple[int, int]:
    """(scale degree 1-7, inflection -1/0/+1) of ``midi`` in the given key."""
    assert mode in ("major", "minor"), f"mode must be major/minor, got {mode!r}"
    interval = (midi - tonic_pc) % 12
    return (_MAJOR if mode == "major" else _MINOR)[interval]


def beat_strength(pos_in_bar: float, timenum: int, timeden: int) -> float:
    """Metric weight 0.25-1.0 from position within the bar (whole notes) and meter:
    downbeat 1.0, secondary strong beat 0.75, other on-beats 0.5, off-beats 0.25."""
    assert timeden > 0 and timenum > 0, f"bad meter {timenum}/{timeden}"
    beat_len = 1.0 / timeden
    beats = pos_in_bar / beat_len
    nearest = round(beats)
    if abs(beats - nearest) > 1e-6:
        return 0.25                                  # off-beat subdivision
    if nearest == 0:
        return 1.0                                   # downbeat
    if timenum % 3 == 0 and nearest % 3 == 0:
        return 0.75                                  # compound-metre group head
    if timenum % 2 == 0 and nearest == timenum // 2:
        return 0.75                                  # simple-metre half-bar
    return 0.5
