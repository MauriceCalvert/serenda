"""Krumhansl-Schmuckler key-finding by pitch-class-profile correlation (Tier 2, T1).

Ported unchanged from the retired `analysis/interpret/keyprofiles.py` apart from its import
of the decoration music helpers: nothing here touches the schema, so the piece->movement and
voice->stream re-keying does not reach it.

A calibrated heuristic (Tier 2): the observed pitch-class weight vector (duration-weighted) is
correlated against the 24 rotated Krumhansl-Kessler key profiles; the best-correlating key
wins, and the margin over the runner-up is the confidence. Pure and deterministic given a
window, but the LABEL is inference (carries confidence), never exact truth --
passing-tonicisation-vs-modulation is the eye's call.
"""
from __future__ import annotations

from corpus.tools.canonical.decorate_music import name_to_pc

# Krumhansl-Kessler tonal-hierarchy profiles (major, minor), tonic-relative.
_MAJOR = (6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88)
_MINOR = (6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17)
_MODES: tuple[tuple[str, tuple[float, ...]], ...] = (("major", _MAJOR), ("minor", _MINOR))
_PC_NAMES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")


def _corr(a: tuple[float, ...], b: list[float]) -> float:
    """Pearson correlation of two length-12 vectors (0 if either is flat)."""
    n = 12
    ma, mb = sum(a) / n, sum(b) / n
    da = [x - ma for x in a]
    db = [x - mb for x in b]
    num = sum(x * y for x, y in zip(da, db))
    den = (sum(x * x for x in da) * sum(y * y for y in db)) ** 0.5
    return num / den if den > 1e-12 else 0.0


def best_key(pc_weights: list[float]) -> tuple[int, str, float]:
    """Best (tonic_pc, mode, confidence) for a 12-slot pitch-class weight vector.
    Confidence = margin between the best and second-best correlation (0..~2)."""
    assert len(pc_weights) == 12, f"pc_weights must be length 12, got {len(pc_weights)}"
    scored: list[tuple[float, int, str]] = []
    for mode, profile in _MODES:
        for tonic in range(12):
            rotated = tuple(profile[(i - tonic) % 12] for i in range(12))
            scored.append((_corr(rotated, pc_weights), tonic, mode))
    scored.sort(reverse=True)
    best_corr, tonic, mode = scored[0]
    margin = best_corr - scored[1][0]
    return tonic, mode, round(margin, 4)


def key_name(tonic_pc: int, mode: str) -> str:
    """Human key label, e.g. ``G major`` (internal sharp spelling, CLAUDE.md notation)."""
    return f"{_PC_NAMES[tonic_pc]} {mode}"


def catalogue_key_name(tonic_pc: int, mode: str) -> str:
    """The catalogue home key as a label, for the anchored home area.

    Replaces `catalogue_tonic`, which took the two `tMeta` strings (`keypitch`/`keymode`) and
    returned the pair the caller already had to have. The catalogue key now arrives already
    parsed -- `decorate_key.home_key` returns `(tonic_pc, mode)` from `tWork.work_key` -- so
    what a caller needs from here is the LABEL, spelled the internal way, and nothing else.
    """
    return key_name(tonic_pc, mode)
