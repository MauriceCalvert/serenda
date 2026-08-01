"""Harmonic-sequence detection for the DETECT device pass (item 3).

Reads the bar-initial harmonic root straight off the decorated `harm` labels (the "EASY" device,
grammar_yaml_schema.md) and finds maximal runs of >= SEQ_MIN_BARS consecutive bars whose diatonic
root advances by a constant step. Named by the baroque convention: descending-fifths circle
(root up a 4th, step +3), a descending step (-1) or third (-2) are `D.sequence.down`; their
inverses are `D.sequence.up`. Best-effort over scale-degree labels; the P/R gate judges it. Pure.
"""
from __future__ import annotations

from analysis.device.decorated_read import DecoratedPiece
from analysis.device.device_labels import _DEGREE

SEQ_MIN_BARS: int = 3
# The inverse of the decorator's degree table: a `harm` degree token -> its semitones above the
# tonic. PUBLIC and read back by every detector that parses a `harm` label (`detect_modulate`
# imports it), so the inversion exists once rather than once per reader (L002). It sits here
# rather than beside `_DEGREE` because `device_labels` is already over the M008 statement cap.
DEGREE_SEMI: dict[str, int] = {token: pc for pc, token in _DEGREE.items()}
# semitone-from-tonic -> diatonic scale-degree index 0..6 (accidentals fold to their diatonic step)
_DIA: dict[int, int] = {0: 0, 1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3, 7: 4, 8: 5, 9: 5, 10: 6, 11: 6}
_DOWN_STEPS: frozenset[int] = frozenset({3, -1, -2})   # descending-fifths circle / step / third


def _dia_root(piece: DecoratedPiece, bar: int) -> "int | None":
    """The diatonic index (0..6) of a bar's first-half harmonic root, or None if unknown."""
    if bar not in piece.harm:
        return None
    semi = DEGREE_SEMI.get(piece.harm[bar][0].split(":")[0])
    return _DIA[semi] if semi is not None else None


def _norm(step: int) -> int:
    """A mod-7 diatonic step folded to the short direction [-3, 3]."""
    step %= 7
    return step - 7 if step > 3 else step


def sequence_devices(piece: DecoratedPiece, body: list) -> dict:
    """{'D.sequence.down': [bars], 'D.sequence.up': [bars]} for the sequence runs in the piece."""
    runs: dict = {"D.sequence.down": [], "D.sequence.up": []}
    i = 0
    while i < len(body) - 1:
        a = body[i]
        step = _pair_step(piece, body, i)
        j = i
        while step and j + 1 < len(body) and body[j + 1] == body[j] + 1 and _pair_step(piece, body, j) == step:
            j += 1
        if step and (j - i + 1) >= SEQ_MIN_BARS:
            name = "D.sequence.down" if step in _DOWN_STEPS else "D.sequence.up"
            runs[name].extend(body[i:j + 1])
        i = j + 1 if j > i else i + 1
    return runs


def _pair_step(piece: DecoratedPiece, body: list, i: int) -> "int | None":
    """The diatonic step from body[i] to body[i+1] if both roots are known and bars adjacent."""
    if i + 1 >= len(body) or body[i + 1] != body[i] + 1:
        return None
    ra, rb = _dia_root(piece, body[i]), _dia_root(piece, body[i + 1])
    if ra is None or rb is None:
        return None
    step = _norm(rb - ra)
    return step or None
