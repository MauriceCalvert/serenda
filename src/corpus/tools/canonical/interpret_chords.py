"""Chord identification by pitch-class template matching (Tier 2, T2).

Ported unchanged from the retired `analysis/interpret/chords.py`: it is pure arithmetic over
a pitch-class set, so neither the piece->movement nor the voice->stream re-key reaches it.

A calibrated heuristic (Tier 2, carries confidence): the sounding pitch-class set of a
slice is matched against triad/seventh templates rooted at each of the 12 pitch
classes; the best Jaccard fit wins. Sparse sets (2-voice implied harmony) score low --
honestly, since the true chord is under-determined and the NCT/verify tail refines it.
"""
from __future__ import annotations

from functools import lru_cache

# quality -> pitch-class offsets from the root. Triads before sevenths so a bare triad
# is not over-explained as a seventh; deterministic iteration order.
_TEMPLATES: tuple[tuple[str, frozenset[int]], ...] = (
    ("major", frozenset({0, 4, 7})),
    ("minor", frozenset({0, 3, 7})),
    ("diminished", frozenset({0, 3, 6})),
    ("augmented", frozenset({0, 4, 8})),
    ("dom7", frozenset({0, 4, 7, 10})),
    ("minor7", frozenset({0, 3, 7, 10})),
    ("halfdim7", frozenset({0, 3, 6, 10})),
    ("dim7", frozenset({0, 3, 6, 9})),
    ("major7", frozenset({0, 4, 7, 11})),
)
_MIN_FIT = 0.34     # below this the slice is too ambiguous to name a chord
_BY_QUALITY: dict[str, frozenset[int]] = dict(_TEMPLATES)
# The quality vocabulary, taken FROM the template table rather than restated: the certify field
# rule for tHarmony.quality is built from this, so adding a template extends the gate instead of
# quietly falling outside it.
QUALITIES: frozenset[str] = frozenset(_BY_QUALITY)


def chord_pcs(root_pc: int, quality: str) -> frozenset[int]:
    """The pitch classes of a chord rooted at ``root_pc`` (for function/LT checks)."""
    assert quality in _BY_QUALITY, f"unknown chord quality {quality!r}"
    return frozenset((p + root_pc) % 12 for p in _BY_QUALITY[quality])


@lru_cache(maxsize=None)
def best_chord(pcs: frozenset[int]) -> tuple[int, str, float] | None:
    """Best (root_pc, quality, confidence 0..1) for a pitch-class set, or None if the
    set is empty or too ambiguous. Confidence = Jaccard fit of the winning template."""
    if not pcs:
        return None
    best: tuple[float, int, str] | None = None
    for root in range(12):
        for quality, template in _TEMPLATES:
            shifted = frozenset((p + root) % 12 for p in template)
            fit = len(pcs & shifted) / len(pcs | shifted)
            cand = (fit, -root, quality)     # -root: lower root wins ties
            if best is None or cand > best:
                best = cand
    assert best is not None
    fit, neg_root, quality = best
    if fit < _MIN_FIT:
        return None
    return -neg_root, quality, round(fit, 3)
